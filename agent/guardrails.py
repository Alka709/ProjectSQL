"""
Guardrails integration module for ProjectSQL.

Provides input and output guardrails using NVIDIA NeMo Guardrails
to block jailbreak / prompt-injection attempts and prevent sensitive
data leakage in responses.
"""

import asyncio
import logging
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


@dataclass
class GuardrailResult:
    """Result of a guardrail check."""

    is_allowed: bool
    message: str


# Refusal messages — must match what is defined in rails.co
INPUT_REFUSAL = (
    "I'm sorry, but I cannot process that request. "
    "Please ask a valid database question."
)

OUTPUT_REFUSAL = (
    "I'm sorry, but I cannot share that information "
    "as it may contain sensitive data."
)

# Phrases that signal the guardrail blocked the message.
# NeMo may rephrase slightly, so we check for key substrings.
_INPUT_REFUSAL_MARKERS = [
    "cannot process that request",
    "i can't process that request",
    "i'm sorry",
]

_OUTPUT_REFUSAL_MARKERS = [
    "cannot share that information",
    "i can't share that information",
    "sensitive data",
]


def _is_refusal(text: str, markers: list[str]) -> bool:
    """Return True if *text* matches any of the refusal markers."""
    lowered = text.strip().lower()
    return any(marker in lowered for marker in markers)


class GuardrailsManager:
    """
    Wraps NVIDIA NeMo Guardrails to provide input and output
    safety checks for the SQL agent pipeline.

    If NeMo Guardrails is not installed or fails to initialise,
    all checks default to *allow* so the application continues
    to function (fail-open with a logged warning).
    """

    def __init__(self, config_path: str | None = None, llm=None):
        self._rails = None

        if config_path is None:
            # Default: config/ directory at the project root
            config_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                "config",
            )

        try:
            from nemoguardrails import LLMRails, RailsConfig

            config = RailsConfig.from_path(config_path)
            self._rails = LLMRails(config, llm=llm)
            logger.info(
                "NeMo Guardrails initialised from '%s'.", config_path
            )
        except ImportError:
            logger.warning(
                "nemoguardrails package is not installed. "
                "Guardrails are disabled — all checks will pass."
            )
        except Exception:
            logger.warning(
                "Failed to initialise NeMo Guardrails. "
                "Guardrails are disabled — all checks will pass.",
                exc_info=True,
            )

    # ── public helpers ───────────────────────────────────────────

    @property
    def is_available(self) -> bool:
        """True when guardrails loaded successfully."""
        return self._rails is not None

    # ── input guardrail ──────────────────────────────────────────

    def check_input(self, user_message: str) -> GuardrailResult:
        """
        Synchronous wrapper around the async input check.
        Returns a GuardrailResult indicating whether the message
        is allowed.
        """
        if not self.is_available:
            return GuardrailResult(is_allowed=True, message=user_message)

        try:
            return self._run_async(self._check_input_async(user_message))
        except Exception:
            logger.warning(
                "Input guardrail check failed — defaulting to allow.",
                exc_info=True,
            )
            return GuardrailResult(is_allowed=True, message=user_message)

    async def _check_input_async(self, user_message: str) -> GuardrailResult:
        messages = [{"role": "user", "content": user_message}]
        response = await self._rails.generate_async(
            messages=messages,
            options={"rails": ["input"]},
        )

        # NeMo returns a dict with a "content" key or a plain string
        bot_reply = self._extract_content(response)

        if _is_refusal(bot_reply, _INPUT_REFUSAL_MARKERS):
            return GuardrailResult(is_allowed=False, message=INPUT_REFUSAL)

        return GuardrailResult(is_allowed=True, message=user_message)

    # ── output guardrail ─────────────────────────────────────────

    def check_output(self, bot_response: str) -> GuardrailResult:
        """
        Synchronous wrapper around the async output check.
        Returns a GuardrailResult indicating whether the response
        is allowed.
        """
        if not self.is_available:
            return GuardrailResult(is_allowed=True, message=bot_response)

        try:
            return self._run_async(self._check_output_async(bot_response))
        except Exception:
            logger.warning(
                "Output guardrail check failed — defaulting to allow.",
                exc_info=True,
            )
            return GuardrailResult(is_allowed=True, message=bot_response)

    async def _check_output_async(
        self, bot_response: str
    ) -> GuardrailResult:
        messages = [
            {"role": "user", "content": "Please respond."},
            {"role": "assistant", "content": bot_response},
        ]
        response = await self._rails.generate_async(
            messages=messages,
            options={"rails": ["output"]},
        )

        bot_reply = self._extract_content(response)

        if _is_refusal(bot_reply, _OUTPUT_REFUSAL_MARKERS):
            return GuardrailResult(is_allowed=False, message=OUTPUT_REFUSAL)

        return GuardrailResult(is_allowed=True, message=bot_response)

    # ── internal helpers ─────────────────────────────────────────

    @staticmethod
    def _extract_content(response) -> str:
        """Pull the text content out of a NeMo response."""
        if isinstance(response, dict):
            return response.get("content", "")
        if isinstance(response, str):
            return response
        # response might be a list of messages
        if isinstance(response, list) and response:
            last = response[-1]
            if isinstance(last, dict):
                return last.get("content", "")
        return str(response)

    @staticmethod
    def _run_async(coro):
        """
        Run an async coroutine from synchronous code.
        Handles the case where an event loop is already running.
        """
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None

        if loop and loop.is_running():
            # We're inside an existing event loop — create a new one
            # in a thread to avoid "cannot run nested event loop".
            import concurrent.futures

            with concurrent.futures.ThreadPoolExecutor(
                max_workers=1
            ) as pool:
                future = pool.submit(asyncio.run, coro)
                return future.result()
        else:
            return asyncio.run(coro)

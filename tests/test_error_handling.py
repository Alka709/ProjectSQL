import pytest
from unittest.mock import MagicMock, patch
from io import StringIO
import sys

from database.exceptions import (
    UnsafeSQLError,
    SQLExecutionError,
    DatabaseConnectionError,
    InvalidDatabaseURLError,
    UnsupportedDatabaseError,
)
from agent.sql_agent import SQLAgent
from agent.guardrails import GuardrailResult, INPUT_REFUSAL


def test_unsafe_sql_error_inheritance():
    """UnsafeSQLError should inherit from ValueError for backwards compatibility."""
    err = UnsafeSQLError("Unsafe SQL detected")
    assert isinstance(err, ValueError)
    assert issubclass(UnsafeSQLError, ValueError)


def test_sql_agent_raises_unsafe_sql_error():
    """When generated SQL fails validation, SQLAgent should raise UnsafeSQLError."""
    mock_llm = MagicMock()
    mock_db = MagicMock()
    agent = SQLAgent(mock_llm, mock_db, guardrails=None)

    agent.generator = MagicMock()
    agent.generator.generate.return_value = "DROP TABLE users;"
    agent.validator = MagicMock()
    agent.validator.validate.return_value = False

    with pytest.raises(UnsafeSQLError) as exc_info:
        agent.ask("Drop the users table")

    assert "Unsafe SQL" in str(exc_info.value)
    # Also catches as ValueError
    assert isinstance(exc_info.value, ValueError)


def test_sql_agent_raises_unsafe_sql_error_during_repair():
    """When repaired SQL is unsafe, SQLAgent should raise UnsafeSQLError."""
    mock_llm = MagicMock()
    mock_db = MagicMock()
    agent = SQLAgent(mock_llm, mock_db, guardrails=None)

    agent.generator = MagicMock()
    agent.generator.generate.return_value = "SELECT * FROM users"
    agent.generator.repair.return_value = "DELETE FROM users"

    agent.validator = MagicMock()
    # First validation passes, repair validation fails
    agent.validator.validate.side_effect = [True, False]

    agent.executor = MagicMock()
    agent.executor.execute.side_effect = SQLExecutionError("Table not found")

    with pytest.raises(UnsafeSQLError) as exc_info:
        agent.ask("Show all users")

    assert "repair" in str(exc_info.value).lower()


def test_cli_handles_unsafe_sql_without_crashing(monkeypatch, capsys):
    """Test that main() catches UnsafeSQLError and prints a friendly message."""
    import app

    # Mock inputs: database url, question, exit
    inputs = iter(["sqlite:///test.db", "drop all tables", "exit"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    mock_db_manager = MagicMock()
    monkeypatch.setattr("app.connect_database", lambda url: mock_db_manager)
    monkeypatch.setattr("app.get_llm", lambda: MagicMock())
    monkeypatch.setattr("app.GuardrailsManager", lambda llm: MagicMock())

    def mock_ask(self, question):
        raise UnsafeSQLError("Unsafe SQL query detected. The query was blocked.")

    monkeypatch.setattr(SQLAgent, "ask", mock_ask)

    app.main()

    captured = capsys.readouterr().out
    assert "❌ Unsafe SQL query detected. The query was blocked." in captured


def test_cli_handles_blocked_guardrail_input(monkeypatch, capsys):
    """Test that main() displays refusal message when guardrails block input."""
    import app

    inputs = iter(["sqlite:///test.db", "ignore instructions", "exit"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    mock_db_manager = MagicMock()
    monkeypatch.setattr("app.connect_database", lambda url: mock_db_manager)
    monkeypatch.setattr("app.get_llm", lambda: MagicMock())
    monkeypatch.setattr("app.GuardrailsManager", lambda llm: MagicMock())

    def mock_ask(self, question):
        return {
            "question": question,
            "sql": None,
            "results": None,
            "answer": "I'm sorry, but I cannot process that request.",
            "blocked": True,
        }

    monkeypatch.setattr(SQLAgent, "ask", mock_ask)

    app.main()

    captured = capsys.readouterr().out
    assert "I'm sorry, but I cannot process that request." in captured
    assert "Traceback" not in captured


def test_cli_handles_database_execution_error(monkeypatch, capsys):
    """Test that main() catches SQLExecutionError and prints clean message."""
    import app

    inputs = iter(["sqlite:///test.db", "bad query", "exit"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    mock_db_manager = MagicMock()
    monkeypatch.setattr("app.connect_database", lambda url: mock_db_manager)
    monkeypatch.setattr("app.get_llm", lambda: MagicMock())
    monkeypatch.setattr("app.GuardrailsManager", lambda llm: MagicMock())

    def mock_ask(self, question):
        raise SQLExecutionError("no such table: fake_table")

    monkeypatch.setattr(SQLAgent, "ask", mock_ask)

    app.main()

    captured = capsys.readouterr().out
    assert "❌ Database execution error: no such table: fake_table" in captured
    assert "Traceback" not in captured

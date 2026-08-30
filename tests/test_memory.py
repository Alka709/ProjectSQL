from agent.memory import ConversationMemory


def test_memory_stores_interaction():
    memory = ConversationMemory()

    memory.add(
        question="How many CFOs are there?",
        sql="SELECT COUNT(*) FROM users WHERE role = 'CFO'",
        answer="There is 1 CFO.",
    )

    history = memory.get_history()

    assert len(history) == 1
    assert history[0]["question"] == "How many CFOs are there?"
    assert history[0]["sql"] == "SELECT COUNT(*) FROM users WHERE role = 'CFO'"
    assert history[0]["answer"] == "There is 1 CFO."


def test_memory_formats_history():
    memory = ConversationMemory()

    memory.add(
        question="How many CFOs are there?",
        sql="SELECT COUNT(*) FROM users WHERE role = 'CFO'",
        answer="There is 1 CFO.",
    )

    history = memory.format_history()

    assert "How many CFOs are there?" in history
    assert "SELECT COUNT(*) FROM users" in history
    assert "There is 1 CFO." in history


def test_empty_memory():
    memory = ConversationMemory()

    assert memory.is_empty() is True
    assert memory.format_history() == "No previous conversation."


def test_memory_clear():
    memory = ConversationMemory()

    memory.add(
        question="How many users?",
        sql="SELECT COUNT(*) FROM users",
        answer="There are 10 users.",
    )

    memory.clear()

    assert memory.is_empty() is True
    assert memory.get_history() == []


def test_memory_keeps_only_recent_interactions():
    memory = ConversationMemory(max_history=2)

    memory.add(
        question="Question 1",
        sql="SELECT 1",
        answer="Answer 1",
    )

    memory.add(
        question="Question 2",
        sql="SELECT 2",
        answer="Answer 2",
    )

    memory.add(
        question="Question 3",
        sql="SELECT 3",
        answer="Answer 3",
    )

    history = memory.get_history()

    assert len(history) == 2
    assert history[0]["question"] == "Question 2"
    assert history[1]["question"] == "Question 3"
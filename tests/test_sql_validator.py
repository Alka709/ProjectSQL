from agent.sql_validator import SQLValidator

def test_select_is_allowed():
    validator=SQLValidator()

    assert validator.validate(
        "SELECT * FROM CUTOMERS"
    ) is True

def test_delete_is_blocked():
    validator=SQLValidator()

    assert validator.validate(
        "DELETE FROM CUSTOMERS"
    )is False

def test_update_is_blocked():
    validator=SQLValidator()

    assert validator.validate(
        "UPDATE CUSTOMERS SET NAME='John'"
    )is False

def test_insert_is_blocked():
    validator=SQLValidator()

    assert validator.validate(
        "INSERT INTO CUSTOMERS (NAME) VALUES ('John')"
    )is False

def test_multiple_statements_are_blocked():
    validator = SQLValidator()

    assert validator.validate(
        "SELECT * FROM customers; DROP TABLE customers;"
    ) is False


def test_delete_word_inside_string_is_allowed():
    validator = SQLValidator()

    assert validator.validate(
        "SELECT 'delete' AS message"
    ) is True
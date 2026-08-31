class DatabaseConnectionError(Exception):
    """Raised when a connection to the database cannot be established."""
    pass


class InvalidDatabaseURLError(Exception):
    """Raised when the supplied database URL is invalid."""
    pass


class UnsupportedDatabaseError(Exception):
    """Raised when the database dialect is not supported."""
    pass

class SQLExecutionError(Exception):
    """Raised when executing a SQL query on the database fails."""
    pass


class UnsafeSQLError(ValueError):
    """Raised when the generated SQL query fails safety validation."""
    pass
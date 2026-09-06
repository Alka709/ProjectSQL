from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from database.exceptions import DatabaseConnectionError


def _enforce_readonly(dbapi_connection, connection_record, dialect: str):
    """
    Enforce database-level read-only access on newly established DBAPI connections.
    Fails closed if the dialect is unsupported or if read-only setup fails.
    """
    cursor = dbapi_connection.cursor()
    try:
        if dialect == "sqlite":
            cursor.execute("PRAGMA query_only = ON;")
        elif dialect in ("postgresql", "postgres"):
            cursor.execute("SET SESSION CHARACTERISTICS AS TRANSACTION READ ONLY;")
            cursor.execute("SET default_transaction_read_only = ON;")
        elif dialect in ("mysql", "mariadb"):
            cursor.execute("SET SESSION TRANSACTION READ ONLY;")
        else:
            raise DatabaseConnectionError(
                f"Cannot enforce read-only access for unsupported dialect '{dialect}'. "
                "Failing closed to prevent writable connections."
            )
    except DatabaseConnectionError:
        raise
    except Exception as e:
        raise DatabaseConnectionError(
            f"Failed to enforce database-level read-only mode for '{dialect}': {e}"
        ) from e
    finally:
        try:
            cursor.close()
        except Exception:
            pass


def create_database_engine(database_url: str) -> Engine:
    engine = create_engine(
        database_url,
        future=True,
        pool_pre_ping=True,
    )

    dialect = engine.dialect.name.lower()

    # Attach read-only enforcement hook to fail-closed
    event.listen(
        engine,
        "connect",
        lambda dbapi_conn, conn_rec: _enforce_readonly(dbapi_conn, conn_rec, dialect),
    )

    return engine


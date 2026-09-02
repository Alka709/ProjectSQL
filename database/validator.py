from sqlalchemy import make_url
from sqlalchemy.exc import ArgumentError

from .exceptions import(
    InvalidDatabaseURLError,
    UnsupportedDatabaseError,
)

SUPPORTED_DATABASES={
    "postgresql",
    "mysql",
    "sqlite",
}

def validate_database_url(database_url:str):
    """
    Validate the SQLAlchemy database URL.
    Returns:
        sqlalchemy.engine.URL
    """

    try:
        parsed_url=make_url(database_url)

    except ArgumentError as e:
        raise InvalidDatabaseURLError(str(e))
    
    dialect=parsed_url.drivername.split("+")[0]
    if dialect == "postgres":
        dialect = "postgresql"

    if dialect not in SUPPORTED_DATABASES:
        raise UnsupportedDatabaseError(
            f"{dialect} is not supported"
        )

    return parsed_url
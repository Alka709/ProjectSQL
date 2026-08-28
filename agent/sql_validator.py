import sqlglot
from sqlglot import exp


class SQLValidator:

    BLOCKED_EXPRESSIONS = (
        exp.Insert,
        exp.Update,
        exp.Delete,
        exp.Drop,
        exp.Create,
        exp.Alter,
        exp.Merge,
        exp.Command,
    )

    def validate(self, sql: str, dialect: str | None = None) -> bool:
        try:
            # Parse all statements
            statements = sqlglot.parse(
                sql,
                read=dialect,
            )

            # Allow exactly one statement
            if len(statements) != 1:
                return False

            statement = statements[0]

            # Root must be a read-only query
            if not isinstance(
                statement,
                (
                    exp.Select,
                    exp.Union,
                    exp.Intersect,
                    exp.Except,
                ),
            ):
                return False

            # Reject dangerous operations anywhere in the AST
            for node in statement.walk():
                if isinstance(node, self.BLOCKED_EXPRESSIONS):
                    return False

            return True

        except Exception:
            return False
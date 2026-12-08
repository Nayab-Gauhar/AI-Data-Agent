
import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError


class SQLValidationError(ValueError):
    pass


def validate_sql(query: str) -> str:

    if not query.strip():
        raise SQLValidationError("SQL query cannot be empty.")

    # 1. Parse the SQL query
    try:
        statements = sqlglot.parse(query, read="postgres")
    except SqlglotError as e:
        raise SQLValidationError(f"Invalid SQL: {e}") from e

    # 2. Allow only a single statement
    if len(statements) != 1 or statements[0] is None:
        raise SQLValidationError(
            "Only one SQL statement is allowed."
        )

    statement = statements[0]

    # 3. Allow only SELECT queries
    if not isinstance(statement, exp.Select):
        raise SQLValidationError(
            "Only SELECT queries are allowed."
        )

    # 4. Check for prohibited operations
    forbidden_operations = (
        exp.Insert,
        exp.Update,
        exp.Delete,
        exp.Drop,
        exp.Create,
        exp.Alter,
        exp.TruncateTable,
        exp.Into,
        exp.Lock,
        exp.Command,
    )

    for node in statement.walk():
        if isinstance(node, forbidden_operations):
            raise SQLValidationError(
                f"Forbidden operation: {type(node).__name__}"
            )

    # 5. Enforce a maximum result size
    max_rows = 1000
    limit = statement.args.get("limit")

    if limit is None:
        statement = statement.limit(max_rows)
    else:
        value = limit.expression

        if not isinstance(value, exp.Literal) or not value.is_int:
            raise SQLValidationError("Invalid LIMIT value.")

        if int(value.this) > max_rows:
            statement = statement.limit(max_rows)

    return statement.sql(dialect="postgres")

import sqlglot
from sqlglot import exp

def validate_sql(query: str) -> str:

    statements = sqlglot.parse(query, read="postgres")

    if(len(statements) !=1):
        raise ValueError("Only one SQL statement is allowed.")

    statement = statements[0]

    if not isinstance(statement, exp.Select):
        raise ValueError("Only SELECT queries are allowed.")
    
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
            raise ValueError(f"Forbidden operation: {type(node).__name__}")

    limit = statement.args.get("limit")

    if limit is None:
        statement = statement.limit(10)
    
    else:
        if not isinstance(limit, exp.Limit) or limit.args.get("limit_options"):
            raise ValueError("Unsupported LIMIT syntax")
        
        value = limit.expression

        if not isinstance(value, exp.Literal) or not value.is_int:
            raise ValueError("Invalid LIMIT value.")
        
        if int(value.this) > 1000:
            raise ValueError("LIMIT value exceeds maximum allowed (1000).")

    return statement.sql(dialect="postgres")
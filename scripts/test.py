# import sqlglot
# from sqlglot import exp

# query = "SELECT name FROM customers"

# parsed = sqlglot.parse_one(query,dialect="postgres")

# print(parsed)
# print(type(parsed))
# print(isinstance(parsed, exp.Select))

# for table in parsed.find_all(exp.Table):
#     print(table.name)


from new import validate_sql, SQLValidationError

queries = [
    "SELECT * FROM customers",
    "SELECT * FROM customers LIMIT 5",
    "SELECT * FROM customers LIMIT 5000",
    "DROP TABLE customers",
    "DELETE FROM customers",
    "SELECT * FROM customers; DROP TABLE customers",
]

for query in queries:
    try:
        print("Allowed:", validate_sql(query))

    except SQLValidationError as e:
        print("Rejected:", e)
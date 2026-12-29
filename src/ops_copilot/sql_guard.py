import re

FORBIDDEN=re.compile(
    r"\b(insert|update|delete|drop|alter|create|truncate|revoke|copy|vaccum)\b",re.I
)

class UnsafeSQl(ValueError):
    pass

def clean_and_check(raw:str,max_limit:int=100)->str:
    sql=raw.strip().removeprefix("```sql").removeprefix("```").removesuffix("```").strip()
    sql=sql.rstrip(";").strip()

    if sql == "CANNOT_ANSWER":
        raise UnsafeSQl("CANNOT_ANSWER")
    if not re.match(r"^(select|with)\b",sql,re.I):
        raise UnsafeSQl("Only SELECT queries are allowed")
    if ";" in sql:
        raise UnsafeSQl("Only one statement is allowed")
    if FORBIDDEN.search(sql):
        raise UnsafeSQl("Forbidden key in sql")
    if not re.search(r"\blimit\s+\d+\s*$",sql,re.I):
        sql +=f" LIMIT {max_limit}"
    return sql

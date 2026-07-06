import re

import sqlparse


class SqlSafetyError(ValueError):
    pass


BLOCKED_KEYWORDS = {
    "ALTER",
    "CREATE",
    "DELETE",
    "DROP",
    "EXEC",
    "EXECUTE",
    "GRANT",
    "INSERT",
    "MERGE",
    "REVOKE",
    "TRUNCATE",
    "UPDATE",
}


def ensure_safe_select(sql: str, max_rows: int) -> str:
    cleaned = sql.strip().rstrip(";")
    if not cleaned:
        raise SqlSafetyError("A consulta esta vazia.")

    statements = [statement for statement in sqlparse.parse(cleaned) if str(statement).strip()]
    if len(statements) != 1:
        raise SqlSafetyError("Apenas uma consulta por vez e permitida.")

    statement = statements[0]
    statement_type = statement.get_type().upper()
    if statement_type not in {"SELECT", "UNKNOWN"}:
        raise SqlSafetyError("Somente consultas SELECT sao permitidas.")

    upper_sql = cleaned.upper()
    first_token = upper_sql.lstrip().split(maxsplit=1)[0]
    if first_token not in {"SELECT", "WITH"}:
        raise SqlSafetyError("A consulta precisa comecar com SELECT ou WITH.")

    for keyword in BLOCKED_KEYWORDS:
        if re.search(rf"\b{keyword}\b", upper_sql):
            raise SqlSafetyError(f"Comando bloqueado por seguranca: {keyword}.")

    if not re.search(r"\bLIMIT\s+\d+\b", upper_sql) and not _looks_like_single_aggregate(upper_sql):
        cleaned = f"{cleaned}\nLIMIT {max_rows}"

    return cleaned


def _looks_like_single_aggregate(upper_sql: str) -> bool:
    aggregate_functions = ("COUNT(", "SUM(", "AVG(", "MIN(", "MAX(")
    has_aggregate = any(function in upper_sql for function in aggregate_functions)
    has_group_by = "GROUP BY" in upper_sql
    return has_aggregate and not has_group_by


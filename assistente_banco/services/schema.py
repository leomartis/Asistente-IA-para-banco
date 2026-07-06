from sqlalchemy import inspect

from assistente_banco.services.database import get_engine


def load_schema_context() -> str:
    inspector = inspect(get_engine())
    lines: list[str] = []

    for table_name in inspector.get_table_names():
        lines.append(f"Tabela: {table_name}")
        for column in inspector.get_columns(table_name):
            nullable = "nullable" if column.get("nullable") else "not null"
            lines.append(f"  - {column['name']}: {column['type']} ({nullable})")

        foreign_keys = inspector.get_foreign_keys(table_name)
        for fk in foreign_keys:
            constrained = ", ".join(fk.get("constrained_columns", []))
            referred_table = fk.get("referred_table")
            referred_cols = ", ".join(fk.get("referred_columns", []))
            lines.append(f"  FK: {constrained} -> {referred_table}({referred_cols})")

        lines.append("")

    if not lines:
        return "Nenhuma tabela encontrada no banco de dados."

    return "\n".join(lines).strip()

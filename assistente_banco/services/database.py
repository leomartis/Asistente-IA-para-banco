import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from assistente_banco.config import settings


def get_engine() -> Engine:
    return create_engine(
        settings.database_url,
        pool_pre_ping=True,
        connect_args={"connect_timeout": settings.db_connect_timeout},
    )


def test_connection() -> tuple[bool, str]:
    try:
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))
        return True, "Conexao com PostgreSQL OK."
    except Exception as exc:
        return False, f"Falha na conexao: {exc}"


def query_to_dataframe(sql: str) -> pd.DataFrame:
    with get_engine().connect() as connection:
        return pd.read_sql_query(text(sql), connection)

import json
import re

import pandas as pd
from openai import OpenAI

from assistente_banco.config import settings


def _client(api_key: str | None = None) -> OpenAI:
    resolved_api_key = api_key or settings.openai_api_key
    if not resolved_api_key:
        raise RuntimeError("Token de acesso nao configurado.")
    return OpenAI(api_key=resolved_api_key)


def generate_sql(question: str, schema_context: str, max_rows: int, api_key: str | None = None) -> str:
    if not (api_key or settings.openai_api_key):
        return generate_demo_sql(question, max_rows)

    prompt = f"""
Voce e um especialista em PostgreSQL.
Gere uma unica consulta SQL SELECT para responder a pergunta do usuario.

Regras obrigatorias:
- Responda somente com JSON valido no formato {{"sql": "..."}}
- Use apenas tabelas e colunas presentes no esquema.
- Gere somente SELECT ou WITH ... SELECT.
- Nao use INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE, CREATE, GRANT ou comandos administrativos.
- Inclua LIMIT {max_rows}, exceto quando a consulta retornar uma unica agregacao.
- Quando o usuario disser "este mes", use date_trunc('month', CURRENT_DATE).
- A consulta deve ser compativel com PostgreSQL.

Esquema:
{schema_context}

Pergunta do usuario:
{question}
""".strip()

    response = _client(api_key).chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": "Voce gera SQL PostgreSQL seguro e preciso."},
            {"role": "user", "content": prompt},
        ],
        temperature=0,
        response_format={"type": "json_object"},
    )
    content = response.choices[0].message.content or "{}"
    data = json.loads(content)
    sql = data.get("sql", "").strip()
    if not sql:
        raise RuntimeError("A IA nao retornou SQL.")
    return sql


def generate_demo_sql(question: str, max_rows: int) -> str:
    normalized = _normalize(question)

    if "acima" in normalized and "cliente" in normalized:
        return f"""
SELECT
    c.nome AS cliente,
    c.email,
    SUM(ip.quantidade * ip.preco_unitario) AS total_comprado
FROM clientes c
JOIN pedidos p ON p.cliente_id = c.id
JOIN itens_pedido ip ON ip.pedido_id = p.id
WHERE p.status = 'pago'
  AND p.data_pedido >= date_trunc('month', CURRENT_DATE)
  AND p.data_pedido < date_trunc('month', CURRENT_DATE) + INTERVAL '1 month'
GROUP BY c.id, c.nome, c.email
HAVING SUM(ip.quantidade * ip.preco_unitario) > 1000
ORDER BY total_comprado DESC
LIMIT {max_rows}
""".strip()

    if "faturamento" in normalized and "categoria" in normalized:
        return f"""
SELECT
    cat.nome AS categoria,
    SUM(ip.quantidade * ip.preco_unitario) AS faturamento
FROM categorias cat
JOIN produtos pr ON pr.categoria_id = cat.id
JOIN itens_pedido ip ON ip.produto_id = pr.id
JOIN pedidos p ON p.id = ip.pedido_id
WHERE p.status = 'pago'
GROUP BY cat.nome
ORDER BY faturamento DESC
LIMIT {max_rows}
""".strip()

    if "produto" in normalized and ("venderam mais" in normalized or "mais vendidos" in normalized):
        return f"""
SELECT
    pr.nome AS produto,
    SUM(ip.quantidade) AS quantidade_vendida,
    SUM(ip.quantidade * ip.preco_unitario) AS faturamento
FROM produtos pr
JOIN itens_pedido ip ON ip.produto_id = pr.id
JOIN pedidos p ON p.id = ip.pedido_id
WHERE p.status = 'pago'
  AND p.data_pedido >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY pr.nome
ORDER BY quantidade_vendida DESC, faturamento DESC
LIMIT {max_rows}
""".strip()

    if "cliente" in normalized and ("mais receita" in normalized or "maior receita" in normalized):
        return f"""
SELECT
    c.nome AS cliente,
    SUM(ip.quantidade * ip.preco_unitario) AS receita
FROM clientes c
JOIN pedidos p ON p.cliente_id = c.id
JOIN itens_pedido ip ON ip.pedido_id = p.id
WHERE p.status = 'pago'
  AND p.data_pedido >= date_trunc('year', CURRENT_DATE)
  AND p.data_pedido < date_trunc('year', CURRENT_DATE) + INTERVAL '1 year'
GROUP BY c.nome
ORDER BY receita DESC
LIMIT {max_rows}
""".strip()

    return f"""
SELECT
    c.nome AS cliente,
    p.data_pedido,
    p.status,
    SUM(ip.quantidade * ip.preco_unitario) AS total_pedido
FROM clientes c
JOIN pedidos p ON p.cliente_id = c.id
JOIN itens_pedido ip ON ip.pedido_id = p.id
GROUP BY c.nome, p.data_pedido, p.status
ORDER BY p.data_pedido DESC
LIMIT {max_rows}
""".strip()


def _normalize(text: str) -> str:
    text = text.lower()
    replacements = {
        "á": "a",
        "à": "a",
        "ã": "a",
        "â": "a",
        "é": "e",
        "ê": "e",
        "í": "i",
        "ó": "o",
        "ô": "o",
        "õ": "o",
        "ú": "u",
        "ç": "c",
    }
    for source, target in replacements.items():
        text = text.replace(source, target)
    return re.sub(r"\s+", " ", text).strip()


def explain_result(question: str, sql: str, df: pd.DataFrame, api_key: str | None = None) -> str:
    if not (api_key or settings.openai_api_key):
        return explain_demo_result(df)

    preview = df.head(30).to_dict(orient="records")
    prompt = f"""
Explique em portugues, de forma objetiva, o resultado da consulta.

Pergunta original:
{question}

SQL executado:
{sql}

Total de linhas retornadas: {len(df)}
Amostra dos dados:
{json.dumps(preview, ensure_ascii=False, default=str)}

Inclua:
- resposta direta;
- principais numeros ou categorias;
- observacoes importantes se houver poucos dados ou resultado vazio.
""".strip()

    response = _client(api_key).chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": "Voce explica resultados de banco de dados para usuarios de negocio."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
    )
    return (response.choices[0].message.content or "").strip()


def explain_demo_result(df: pd.DataFrame) -> str:
    if df.empty:
        return "A consulta foi executada, mas nao encontrou registros para essa pergunta."

    lines = [f"A consulta retornou {len(df)} linha(s)."]
    numeric_columns = list(df.select_dtypes(include="number").columns)

    if numeric_columns:
        main_number = numeric_columns[-1]
        top_row = df.iloc[0].to_dict()
        lines.append(f"O maior valor em `{main_number}` aparece na primeira linha: {top_row}.")
    else:
        lines.append("Veja a tabela acima para analisar os registros retornados.")

    lines.append("Resumo gerado localmente com base nos dados retornados.")
    return " ".join(lines)

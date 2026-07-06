import streamlit as st

from assistente_banco.config import settings
from assistente_banco.services.ai import explain_result, generate_sql
from assistente_banco.services.database import query_to_dataframe, test_connection
from assistente_banco.services.schema import load_schema_context
from assistente_banco.services.visualization import build_chart
from assistente_banco.utils.sql_safety import SqlSafetyError, ensure_safe_select


st.set_page_config(
    page_title="Assistente de Banco de Dados",
    page_icon=":bar_chart:",
    layout="wide",
)


def initialize_state() -> None:
    st.session_state.setdefault("question", "")
    st.session_state.setdefault("sql", "")
    st.session_state.setdefault("df", None)
    st.session_state.setdefault("explanation", "")
    st.session_state.setdefault("schema_context", "")
    st.session_state.setdefault("openai_api_key", settings.openai_api_key)


initialize_state()

st.title("Assistente de Banco de Dados")
st.caption("Faca perguntas em portugues, consulte o PostgreSQL, visualize graficos e entenda os resultados.")

with st.sidebar:
    st.header("Configuracao")
    st.write(f"Limite de linhas: `{settings.max_rows}`")

    openai_api_key = st.text_input(
        "Token de acesso",
        value=st.session_state.openai_api_key,
        type="password",
        placeholder="Token de acesso",
        label_visibility="collapsed",
    ).strip()
    st.session_state.openai_api_key = openai_api_key

    if openai_api_key:
        st.success("Conectado")

    if st.button("Testar conexao", use_container_width=True):
        ok, message = test_connection()
        if ok:
            st.success(message)
        else:
            st.error(message)

    with st.expander("Estrutura do banco", expanded=False):
        if st.button("Carregar estrutura", use_container_width=True):
            try:
                st.session_state.schema_context = load_schema_context()
            except Exception as exc:
                st.session_state.schema_context = ""
                st.error(f"Nao foi possivel carregar a estrutura: {exc}")

        if st.session_state.schema_context:
            st.code(st.session_state.schema_context, language="text")
        else:
            st.caption("Carregue as tabelas quando o PostgreSQL estiver rodando.")


examples = [
    "Quais clientes compraram acima de R$1000 este mes?",
    "Qual foi o faturamento por categoria?",
    "Quais produtos venderam mais nos ultimos 30 dias?",
    "Qual cliente gerou mais receita neste ano?",
]

selected_example = st.selectbox("Exemplos", [""] + examples)
question = st.text_area(
    "Pergunta",
    value=selected_example or st.session_state.question,
    placeholder="Ex.: Quais clientes compraram acima de R$1000 este mes?",
    height=100,
)

col_generate, col_run = st.columns([1, 1])

with col_generate:
    generate_clicked = st.button("Preparar consulta", type="primary", use_container_width=True)

with col_run:
    run_clicked = st.button("Executar SQL", use_container_width=True, disabled=not st.session_state.sql)

if generate_clicked:
    if not question.strip():
        st.warning("Digite uma pergunta antes de preparar a consulta.")
    else:
        st.session_state.question = question.strip()
        with st.spinner("Preparando consulta..."):
            try:
                schema_context = load_schema_context()
                sql = generate_sql(
                    st.session_state.question,
                    schema_context,
                    settings.max_rows,
                    st.session_state.openai_api_key,
                )
                st.session_state.sql = ensure_safe_select(sql, settings.max_rows)
                st.session_state.df = None
                st.session_state.explanation = ""
            except Exception as exc:
                st.error(f"Nao foi possivel preparar a consulta: {exc}")

sql_editor_value = st.text_area(
    "Consulta preparada",
    value=st.session_state.sql,
    height=180,
    placeholder="A consulta aparecera aqui.",
)

if sql_editor_value != st.session_state.sql:
    st.session_state.sql = sql_editor_value

if run_clicked or (generate_clicked and st.session_state.sql):
    with st.spinner("Executando consulta..."):
        try:
            safe_sql = ensure_safe_select(st.session_state.sql, settings.max_rows)
            st.session_state.sql = safe_sql
            st.session_state.df = query_to_dataframe(safe_sql)
        except SqlSafetyError as exc:
            st.error(str(exc))
        except Exception as exc:
            st.error(f"Erro ao executar a consulta: {exc}")

if st.session_state.df is not None:
    df = st.session_state.df
    st.subheader("Resultado")
    st.dataframe(df, use_container_width=True, hide_index=True)

    chart = build_chart(df)
    if chart is not None:
        st.subheader("Grafico")
        st.plotly_chart(chart, use_container_width=True)

    with st.spinner("Gerando resumo..."):
        try:
            st.session_state.explanation = explain_result(
                st.session_state.question,
                st.session_state.sql,
                df,
                st.session_state.openai_api_key,
            )
        except Exception as exc:
            st.session_state.explanation = f"Consulta executada, mas nao foi possivel gerar o resumo: {exc}"

    st.subheader("Resumo")
    st.write(st.session_state.explanation)

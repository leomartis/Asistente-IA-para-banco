import streamlit as st

from src.ai import explain_result, generate_sql
from src.config import settings
from src.database import query_to_dataframe, test_connection
from src.schema import load_schema_context
from src.sql_safety import SqlSafetyError, ensure_safe_select
from src.visualization import build_chart


st.set_page_config(
    page_title="Assistente de Banco de Dados com IA",
    page_icon=":bar_chart:",
    layout="wide",
)


def initialize_state() -> None:
    st.session_state.setdefault("question", "")
    st.session_state.setdefault("sql", "")
    st.session_state.setdefault("df", None)
    st.session_state.setdefault("explanation", "")


initialize_state()

st.title("Assistente de Banco de Dados com IA")
st.caption("Pergunte em portugues. O assistente gera SQL, consulta o PostgreSQL, cria graficos e explica o resultado.")

with st.sidebar:
    st.header("Configuracao")
    st.write(f"Modelo: `{settings.openai_model}`")
    st.write(f"Limite de linhas: `{settings.max_rows}`")

    if st.button("Testar conexao", use_container_width=True):
        ok, message = test_connection()
        if ok:
            st.success(message)
        else:
            st.error(message)

    with st.expander("Esquema detectado", expanded=False):
        try:
            st.code(load_schema_context(), language="text")
        except Exception as exc:
            st.error(f"Nao foi possivel carregar o esquema: {exc}")
    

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
    generate_clicked = st.button("Gerar SQL", type="primary", use_container_width=True)

with col_run:
    run_clicked = st.button("Executar SQL", use_container_width=True, disabled=not st.session_state.sql)

if generate_clicked:
    if not question.strip():
        st.warning("Digite uma pergunta antes de gerar SQL.")
    else:
        st.session_state.question = question.strip()
        with st.spinner("Lendo esquema e gerando SQL..."):
            try:
                schema_context = load_schema_context()
                sql = generate_sql(st.session_state.question, schema_context, settings.max_rows)
                st.session_state.sql = ensure_safe_select(sql, settings.max_rows)
                st.session_state.df = None
                st.session_state.explanation = ""
            except Exception as exc:
                st.error(f"Nao consegui gerar uma consulta segura: {exc}")

sql_editor_value = st.text_area(
    "SQL gerado",
    value=st.session_state.sql,
    height=180,
    placeholder="A consulta SQL aparecera aqui.",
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

    with st.spinner("Gerando explicacao..."):
        try:
            st.session_state.explanation = explain_result(
                st.session_state.question,
                st.session_state.sql,
                df,
            )
        except Exception as exc:
            st.session_state.explanation = f"Consulta executada, mas nao foi possivel gerar a explicacao: {exc}"

    st.subheader("Explicacao")
    st.write(st.session_state.explanation)


# Assistente de Banco de Dados

Aplicacao em Python para consultar um banco PostgreSQL a partir de perguntas em portugues, executar consultas, exibir resultados e gerar graficos.

## Estrutura

```text
assistente_banco/
  config.py
  services/
  utils/
database/
  sample_data.sql
pages/
  dashboard.py
docker-compose.yml
requirements.txt
```

## Como rodar

Suba o PostgreSQL:

```powershell
& "C:\Program Files\Docker\Docker\resources\bin\docker.exe" compose up -d
```

Abra a aplicacao:

```powershell
.\.venv\Scripts\streamlit.exe run pages\dashboard.py
```

## Configuracao

O arquivo `.env` guarda a conexao com o banco e configuracoes gerais.

Tambem e possivel informar o token de acesso diretamente pela barra lateral da aplicacao.

## Exemplos de perguntas

- Quais clientes compraram acima de R$1000 este mes?
- Qual foi o faturamento por categoria?
- Quais produtos venderam mais nos ultimos 30 dias?
- Qual cliente gerou mais receita neste ano?

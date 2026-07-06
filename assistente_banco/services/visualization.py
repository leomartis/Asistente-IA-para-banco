import pandas as pd
import plotly.express as px
from plotly.graph_objects import Figure


def build_chart(df: pd.DataFrame) -> Figure | None:
    if df.empty or len(df.columns) < 2:
        return None

    numeric_columns = list(df.select_dtypes(include="number").columns)
    datetime_columns = list(df.select_dtypes(include=["datetime64[ns]", "datetimetz"]).columns)
    categorical_columns = [column for column in df.columns if column not in numeric_columns]

    if datetime_columns and numeric_columns:
        x = datetime_columns[0]
        y = numeric_columns[0]
        return px.line(df, x=x, y=y, markers=True)

    if categorical_columns and numeric_columns:
        x = categorical_columns[0]
        y = numeric_columns[0]
        chart_df = df.sort_values(y, ascending=False).head(20)
        return px.bar(chart_df, x=x, y=y, text_auto=True)

    if len(numeric_columns) >= 2:
        return px.scatter(df, x=numeric_columns[0], y=numeric_columns[1])

    return None


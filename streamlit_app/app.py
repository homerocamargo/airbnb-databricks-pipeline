
import os
import pandas as pd
import streamlit as st
from databricks import sql
from databricks.sdk.core import Config

st.set_page_config(
    page_title="Airbnb Superhost Analytics",
    layout="wide"
)

st.title("Airbnb Superhost Analytics")
st.caption("Dados processados com Databricks, PySpark e Delta Lake")


def formatar_brl(valor):
    numero = f"{float(valor):,.2f}"
    numero = numero.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {numero}"


# Conectar ao SQL Warehouse
def consultar(query):
    cfg = Config()

    hostname = cfg.host.replace("https://", "").replace("http://", "").rstrip("/")
    warehouse_id = os.environ["DATABRICKS_WAREHOUSE_ID"]

    with sql.connect(
        server_hostname=hostname,
        http_path=f"/sql/1.0/warehouses/{warehouse_id}",
        credentials_provider=lambda: cfg.authenticate,
        _use_arrow_native_complex_types=False
    ) as conn:
        with conn.cursor() as cursor:
            cursor.execute(query)
            colunas = [col[0] for col in cursor.description]
            registros = cursor.fetchall()

    return pd.DataFrame(registros, columns=colunas)


try:
    # Consultar tabelas Gold
    tabela_indicadores = os.environ["GOLD_INDICADORES_TABLE"]
    tabela_mensal = os.environ["GOLD_RECEITA_MENSAL_TABLE"]

    indicadores = consultar(
        f"SELECT * FROM {tabela_indicadores}"
    ).iloc[0]

    mensal = consultar(
        f"SELECT * FROM {tabela_mensal} ORDER BY mes"
    )

    # Indicadores gerais
    st.subheader("Indicadores gerais")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total de reservas",
        int(indicadores["total_reservas"])
    )

    col2.metric(
        "Noites reservadas",
        int(indicadores["total_noites"])
    )

    col3.metric(
        "Total recebido",
        formatar_brl(indicadores["total_recebido_brl"])
    )

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Receita bruta",
        formatar_brl(indicadores["receita_bruta_total_brl"])
    )

    col5.metric(
        "Taxas do Airbnb",
        formatar_brl(indicadores["taxas_airbnb_total_brl"])
    )

    col6.metric(
        "Recebido por noite",
        formatar_brl(indicadores["recebido_medio_por_noite_brl"])
    )

    # Gráfico mensal
    st.subheader("Receita líquida mensal")

    mensal["receita_liquida_brl"] = pd.to_numeric(
        mensal["receita_liquida_brl"]
    )

    st.bar_chart(
        mensal.set_index("mes")["receita_liquida_brl"],
        x_label="Mês",
        y_label="Receita líquida (R$)"
    )

    # Tabela mensal
    st.subheader("Dados mensais")
    st.dataframe(mensal, use_container_width=True, hide_index=True)

except Exception as e:
    st.error("Não foi possível carregar os dados do Databricks.")
    st.exception(e)

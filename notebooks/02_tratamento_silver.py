# Databricks notebook source

from pyspark.sql import functions as F

# Ler os dados da camada Bronze
df = spark.table("workspace.default.bronze_reservas")

# Verificar a qualidade dos dados
total = df.count()

ids_vazios = df.filter(
    F.col("id_reserva").isNull() |
    (F.trim(F.col("id_reserva")) == "")
).count()

duplicados = (
    df.groupBy("id_reserva")
    .count()
    .filter(F.col("count") > 1)
    .count()
)

datas_invalidas = df.filter(
    F.col("checkin").isNull() |
    F.col("checkout").isNull() |
    (F.col("checkout") <= F.col("checkin"))
).count()

noites_inconsistentes = df.filter(
    F.col("noites").isNull() |
    (F.col("noites") != F.datediff("checkout", "checkin"))
).count()

print("Total de registros:", total)
print("IDs vazios:", ids_vazios)
print("IDs duplicados:", duplicados)
print("Datas inválidas:", datas_invalidas)
print("Noites inconsistentes:", noites_inconsistentes)


# COMMAND ----------


# Interromper o pipeline se houver problemas

erros = {
    "IDs vazios": ids_vazios,
    "IDs duplicados": duplicados,
    "Datas inválidas": datas_invalidas,
    "Noites inconsistentes": noites_inconsistentes
}

problemas_encontrados = {
    nome: quantidade
    for nome, quantidade in erros.items()
    if quantidade > 0
}

if problemas_encontrados:
    raise ValueError(
        f"Falha na qualidade dos dados: {problemas_encontrados}"
    )

print("Validação concluída. Dados aprovados!")


# COMMAND ----------


from pyspark.sql import functions as F

# Converter valores financeiros para decimal
df_silver = (
    df
    .withColumn(
        "receita_bruta_brl",
        F.col("receita_bruta_brl").cast("decimal(14,2)")
    )
    .withColumn(
        "taxa_airbnb_brl",
        F.col("taxa_airbnb_brl").cast("decimal(14,2)")
    )
    .withColumn(
        "recebido_apos_taxa_brl",
        F.col("recebido_apos_taxa_brl").cast("decimal(14,2)")
    )
)

# Verificar possíveis inconsistências financeiras
problemas = df_silver.filter(
    F.col("receita_bruta_brl").isNull() |
    F.col("taxa_airbnb_brl").isNull() |
    F.col("recebido_apos_taxa_brl").isNull() |
    (F.col("receita_bruta_brl") < 0) |
    (F.col("taxa_airbnb_brl") < 0) |
    (
        F.abs(
            F.col("receita_bruta_brl")
            - F.col("taxa_airbnb_brl")
            - F.col("recebido_apos_taxa_brl")
        ) > 0.02
    )
)

total_problemas = problemas.count()

print("Inconsistências financeiras:", total_problemas)

# Salvar somente se os dados passarem na validação
if total_problemas == 0:
    (
        df_silver.write
        .format("delta")
        .mode("overwrite")
        .saveAsTable("workspace.default.silver_reservas")
    )

    print("Tabela Silver criada com sucesso!")
    print("Registros:", df_silver.count())

else:
    display(problemas)

    raise ValueError(
        f"Falha na validação financeira: "
        f"{total_problemas} registros inconsistentes."
    )


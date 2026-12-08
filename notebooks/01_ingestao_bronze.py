# Databricks notebook source

# Caminho do arquivo no Databricks
caminho = "/Volumes/workspace/default/airbnb_raw/reservas_anonimizadas.csv"

# Ler o CSV com PySpark
df_reservas = (
    spark.read
    .option("header", "true")
    .option("inferSchema", "true")
    .csv(caminho)
)

# Visualizar os dados
display(df_reservas)


# COMMAND ----------


# Verificar a estrutura das colunas
df_reservas.printSchema()

# Contar quantos registros temos
print("Total de registros:", df_reservas.count())


# COMMAND ----------


# Nome da tabela Bronze
tabela_bronze = "workspace.default.bronze_reservas"

# Salvar o DataFrame como tabela Delta Lake
(
    df_reservas.write
    .format("delta")
    .mode("overwrite")
    .saveAsTable(tabela_bronze)
)

print("Tabela Bronze criada com sucesso!")


# COMMAND ----------

# MAGIC
# MAGIC %sql
# MAGIC
# MAGIC SELECT *
# MAGIC FROM workspace.default.bronze_reservas
# MAGIC ORDER BY checkin;
# MAGIC

# COMMAND ----------


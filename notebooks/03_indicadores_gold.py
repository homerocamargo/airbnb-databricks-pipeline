# Databricks notebook source
# MAGIC
# MAGIC %sql
# MAGIC
# MAGIC CREATE OR REPLACE TABLE workspace.default.gold_indicadores_reservas
# MAGIC USING DELTA
# MAGIC AS
# MAGIC SELECT
# MAGIC     COUNT(*) AS total_reservas,
# MAGIC     SUM(noites) AS total_noites,
# MAGIC     ROUND(SUM(receita_bruta_brl), 2) AS receita_bruta_total_brl,
# MAGIC     ROUND(SUM(taxa_airbnb_brl), 2) AS taxas_airbnb_total_brl,
# MAGIC     ROUND(SUM(recebido_apos_taxa_brl), 2) AS total_recebido_brl,
# MAGIC     ROUND(
# MAGIC         SUM(recebido_apos_taxa_brl) / NULLIF(SUM(noites), 0),
# MAGIC         2
# MAGIC     ) AS recebido_medio_por_noite_brl
# MAGIC FROM workspace.default.silver_reservas;
# MAGIC

# COMMAND ----------

# MAGIC
# MAGIC %sql
# MAGIC
# MAGIC SELECT *
# MAGIC FROM workspace.default.gold_indicadores_reservas;
# MAGIC

# COMMAND ----------

# MAGIC
# MAGIC %sql
# MAGIC
# MAGIC SELECT
# MAGIC     id_reserva,
# MAGIC     receita_bruta_brl,
# MAGIC     taxa_airbnb_brl,
# MAGIC     recebido_apos_taxa_brl,
# MAGIC     ROUND(
# MAGIC         receita_bruta_brl
# MAGIC         - taxa_airbnb_brl
# MAGIC         - recebido_apos_taxa_brl,
# MAGIC         2
# MAGIC     ) AS diferenca_brl
# MAGIC FROM workspace.default.silver_reservas
# MAGIC WHERE ABS(
# MAGIC     receita_bruta_brl
# MAGIC     - taxa_airbnb_brl
# MAGIC     - recebido_apos_taxa_brl
# MAGIC ) > 0
# MAGIC ORDER BY id_reserva;
# MAGIC

# COMMAND ----------

# MAGIC
# MAGIC %sql
# MAGIC
# MAGIC SELECT 'Bronze' AS camada, COUNT(*) AS registros
# MAGIC FROM workspace.default.bronze_reservas
# MAGIC
# MAGIC UNION ALL
# MAGIC
# MAGIC SELECT 'Silver', COUNT(*)
# MAGIC FROM workspace.default.silver_reservas
# MAGIC
# MAGIC UNION ALL
# MAGIC
# MAGIC SELECT 'Gold', COUNT(*)
# MAGIC FROM workspace.default.gold_indicadores_reservas;
# MAGIC

# COMMAND ----------

# MAGIC
# MAGIC %sql
# MAGIC
# MAGIC DESCRIBE HISTORY workspace.default.bronze_reservas;
# MAGIC

# COMMAND ----------

# MAGIC
# MAGIC %sql
# MAGIC
# MAGIC CREATE OR REPLACE TABLE workspace.default.gold_receita_mensal
# MAGIC USING DELTA
# MAGIC AS
# MAGIC SELECT
# MAGIC     DATE_FORMAT(checkin, 'yyyy-MM') AS mes,
# MAGIC     COUNT(*) AS total_reservas,
# MAGIC     SUM(noites) AS noites_reservadas,
# MAGIC     ROUND(SUM(receita_bruta_brl), 2) AS receita_bruta_brl,
# MAGIC     ROUND(SUM(taxa_airbnb_brl), 2) AS taxas_brl,
# MAGIC     ROUND(SUM(recebido_apos_taxa_brl), 2) AS receita_liquida_brl
# MAGIC FROM workspace.default.silver_reservas
# MAGIC GROUP BY DATE_FORMAT(checkin, 'yyyy-MM');
# MAGIC

# COMMAND ----------

# MAGIC
# MAGIC %sql
# MAGIC
# MAGIC SELECT mes, receita_liquida_brl
# MAGIC FROM workspace.default.gold_receita_mensal
# MAGIC ORDER BY mes;
# MAGIC
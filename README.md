# Airbnb Analytics - Data Engineering Pipeline

Projeto de Engenharia de Dados desenvolvido com **Databricks, PySpark, SQL e Delta Lake**, utilizando dados reais e anonimizados de reservas do Airbnb.

O objetivo é construir um pipeline de ingestão, tratamento, validação e transformação dos dados, disponibilizando indicadores financeiros em uma aplicação Streamlit conectada ao Databricks.

## Preview

### Dashboard

![Dashboard do projeto](images/dashboard.png)

### Pipeline no Databricks

![Pipeline Bronze-Silver-Gold com status Succeeded](images/pipeline.png)

## Arquitetura

O projeto utiliza a arquitetura Medallion, organizada em três camadas:

**Bronze - Ingestão**

- Leitura dos arquivos CSV com PySpark.
- Armazenamento dos dados em tabelas Delta Lake.
- Preservação dos arquivos originais em um Unity Catalog Volume.

**Silver - Tratamento e qualidade**

- Verificação de identificadores vazios e duplicados.
- Validação de datas de check-in e check-out.
- Conferência da quantidade de noites.
- Conversão de valores financeiros para Decimal.
- Verificação de inconsistências financeiras.
- Interrupção do processamento quando as regras de qualidade falham.

**Gold - Indicadores analíticos**

- Total de reservas e noites.
- Receita bruta e taxas do Airbnb.
- Receita após taxas.
- Receita média por noite.
- Agregação mensal das receitas.

## Orquestração

As etapas são executadas pelo Databricks Lakeflow Jobs, respeitando as dependências:

Bronze -> Silver -> Gold

A execução do pipeline foi concluída com sucesso, com duração registrada de 1 minuto e 12 segundos.

O Job pode ser executado manualmente. Não foi configurado um agendamento periódico.

## Resultados

| Indicador | Resultado |
|---|---:|
| Reservas processadas | 17 |
| Noites reservadas | 18 |
| Receita bruta | R$ 4.842,03 |
| Taxas do Airbnb | R$ 220,46 |
| Total recebido | R$ 4.621,58 |
| Média recebida por noite | R$ 256,75 |

Foi identificada e documentada uma diferença financeira de R$ 0,01 em uma reserva, preservando os valores originais.

## Visualização

Os resultados da camada Gold são consultados por uma aplicação Streamlit publicada no Databricks Apps, utilizando um SQL Warehouse.

**[Acessar o dashboard](https://airbnb-analytics-databricks-7474656137442003.aws.databricksapps.com)**

> Observação: o dashboard utiliza o Databricks Free Edition e pode ficar temporariamente indisponível quando o aplicativo estiver parado. A reativação depende do responsável pelo projeto.

## Tecnologias

- Python e PySpark
- Databricks Free Edition
- Databricks Lakeflow Jobs
- SQL
- Delta Lake
- Unity Catalog
- Streamlit
- Pandas
- Git e GitHub

## Estrutura do projeto

- `notebooks/01_ingestao_bronze.py` - Ingestão dos dados.
- `notebooks/02_tratamento_silver.py` - Tratamento e validações.
- `notebooks/03_indicadores_gold.py` - Indicadores analíticos.
- `streamlit_app/app.py` - Dashboard Streamlit.
- `streamlit_app/app.yaml` - Configuração do aplicativo.
- `streamlit_app/requirements.txt` - Dependências Python.


## Como reproduzir o projeto

### 1. Preparar o ambiente

- Criar uma conta no Databricks Free Edition.
- Criar um Volume gerenciado no Unity Catalog:
  `workspace.default.airbnb_raw`
- Importar o arquivo anonimizado `reservas_anonimizadas.csv` para o Volume.

O arquivo CSV utilizado contém as colunas:
`id_reserva`, `checkin`, `checkout`, `noites`,
`receita_bruta_brl`, `taxa_airbnb_brl` e
`recebido_apos_taxa_brl`.

### 2. Executar os notebooks

Importar os arquivos da pasta `notebooks/` para o
workspace Databricks e executá-los nesta ordem:

1. `01_ingestao_bronze.py` - Ingestão dos dados.
2. `02_tratamento_silver.py` - Validação e tratamento.
3. `03_indicadores_gold.py` - Cálculo dos indicadores.

Os notebooks utilizam o catálogo `workspace` e o
schema `default`. Caso sejam utilizados outros nomes,
os caminhos das tabelas devem ser ajustados.

### 3. Configurar a orquestração

No Databricks Lakeflow Jobs, criar um Job com três tarefas:

- `bronze` - Sem dependências.
- `silver` - Depende de `bronze`.
- `gold` - Depende de `silver`.

Configurar cada tarefa para executar seu respectivo
notebook usando Serverless.

### 4. Configurar o Streamlit

Criar um aplicativo no Databricks Apps utilizando
os arquivos da pasta `streamlit_app/`.

Adicionar os seguintes recursos:

- SQL Warehouse com permissão `Can use`.
- Tabela `workspace.default.gold_indicadores_reservas`
  com permissão `Can select`.
- Tabela `workspace.default.gold_receita_mensal`
  com permissão `Can select`.

As chaves dos recursos devem corresponder às
configurações definidas no arquivo `app.yaml`.

### 5. Publicar a aplicação

Realizar o Deploy do aplicativo no Databricks Apps.

O Streamlit consultará as tabelas Gold por meio do
SQL Warehouse, exibindo os indicadores e o gráfico mensal.

O processamento é executado manualmente pelo Job.
Não há agendamento periódico configurado.


## Origem dos dados

Os dados utilizados são provenientes do projeto pessoal [Airbnb Superhost Analytics](https://github.com/homerocamargo/airbnb-superhost-analytics), desenvolvido com informações reais e anonimizadas de uma propriedade administrada pelo autor.

## Objetivo de aprendizagem

O projeto foi desenvolvido para adquirir experiência prática com ferramentas e conceitos de Engenharia de Dados, especialmente pipelines, processamento com PySpark, validação de dados, armazenamento Delta Lake e orquestração de tarefas.

O conjunto de dados é pequeno e não representa um teste de desempenho de processamento distribuído em larga escala.
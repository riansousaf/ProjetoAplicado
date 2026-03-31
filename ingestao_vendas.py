import pandas as pd
from sqlalchemy import create_engine

# Configuração da Conexão
engine = create_engine('mssql+pyodbc://@DESKTOP-ORG2AEE/AdventureWorks2022?driver=ODBC Driver 17 for SQL Server&trusted_connection=yes')

def ingerir_vendas():
    # 1. Leitura do arquivo plano com delimitador específico
    caminho_csv = 'landing_zone/vendas_csv/vendas_diarias.csv'
    df_vendas = pd.read_csv(caminho_csv, sep=';', encoding='utf-8')

    # 2. Carga direta para o banco de dados
    df_vendas.to_sql('vendas_diarias', schema='bronze', con=engine, if_exists='replace', index=False)
    print("✅ Bronze: Vendas diárias ingeridas com sucesso!")

ingerir_vendas()
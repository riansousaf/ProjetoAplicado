import pandas as pd
import json
import os
from sqlalchemy import create_engine

# 1. Configuração da Conexão com o SQL Server
server = 'DESKTOP-ORG2AEE'
database = 'AdventureWorks2022'
conn_str = f'mssql+pyodbc://@{server}/{database}?driver=ODBC Driver 17 for SQL Server&trusted_connection=yes'
engine = create_engine(conn_str)

def ingerir_clientes():
    path = 'landing_zone/clientes_json'
    lista_df = []

    # 2. Varredura da pasta e achatamento (Flattening) do JSON
    for arquivo in os.listdir(path):
        if arquivo.endswith('.json'):
            with open(os.path.join(path, arquivo), 'r', encoding='utf-8') as f:
                d = json.load(f)
                # Extraindo dados aninhados para colunas simples
                lista_df.append({
                    "id_cliente": d["id_cliente"],
                    "nome": d["cadastro"]["nome"],
                    "cpf": d["cadastro"]["cpf"],
                    "cidade": d["localidade"]["cidade"],
                    "uf": d["localidade"]["uf"]
                })

    # 3. Persistência na Camada Bronze
    df = pd.DataFrame(lista_df)
    df.to_sql('clientes_app', schema='bronze', con=engine, if_exists='replace', index=False)
    print("✅ Bronze: Clientes ingeridos com sucesso!")

ingerir_clientes()
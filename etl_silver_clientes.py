import pandas as pd
import re
from sqlalchemy import create_engine, text

# Configuração de Conexão
conn_str = 'mssql+pyodbc://@DESKTOP-ORG2AEE/AdventureWorks2022?driver=ODBC Driver 17 for SQL Server&trusted_connection=yes'
engine = create_engine(conn_str)

# Mapeamento para garantir integridade Cidade/UF
MAPA_CIDADES = {
    "SÃO PAULO": "SP",
    "RIO DE JANEIRO": "RJ",
    "BELO HORIZONTE": "MG",
    "CURITIBA": "PR",
    "PORTO ALEGRE": "RS",
    "SALVADOR": "BA"
}

def clean_cpf(cpf):
    return re.sub(r'\D', '', str(cpf))

def clean_nome(nome):
    prefixos = r'^(Srta\.|Sra\.|Sr\.|Dr\.|Dra\.|Srt\.)\s*'
    nome_limpo = re.sub(prefixos, '', str(nome), flags=re.IGNORECASE)
    return nome_limpo.strip().upper()

def executar_etl_clientes():
    print("🚀 Refinando ETL: silver.ent_clientes...")
    
    try:
        # Extração
        df = pd.read_sql("SELECT id_cliente, nome, cpf, cidade, uf FROM bronze.clientes_app", engine)
        
        # Transformações Ajustadas
        df['id_cliente'] = df['id_cliente'].str.upper() # Padronização ID
        df['cpf'] = df['cpf'].apply(clean_cpf)
        df['nome'] = df['nome'].apply(clean_nome)
        
        # Tratamento de Cidade e Correção de UF
        df['cidade'] = df['cidade'].str.upper().fillna('NAO INFORMADO')
        # Aplica a UF correta baseada no nome da cidade
        df['uf'] = df['cidade'].map(MAPA_CIDADES).fillna(df['uf'].str.upper())
        
        # Deduplicação
        df = df.drop_duplicates(subset=['cpf'], keep='first')
        
        # Carga
        with engine.begin() as conn:
            conn.execute(text("TRUNCATE TABLE silver.ent_clientes"))
            
        df.to_sql('ent_clientes', schema='silver', con=engine, if_exists='append', index=False)
        
        print(f"PROCESSO DE ETL EXECUTADO COM SUCESSO")
        
    except Exception as e:
        print(f"ERRO: {e}")

if __name__ == "__main__":
    executar_etl_clientes()
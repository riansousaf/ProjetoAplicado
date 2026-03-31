import pandas as pd
from sqlalchemy import create_engine, text

# Configuração de Conexão
conn_str = 'mssql+pyodbc://@DESKTOP-ORG2AEE/AdventureWorks2022?driver=ODBC Driver 17 for SQL Server&trusted_connection=yes'
engine = create_engine(conn_str)

def corrigir_encoding_pagamento(texto):
    """Corrige problemas comuns de acentuação vindos do CSV (ex: CartÃ£o)"""
    if pd.isna(texto): return 'NAO INFORMADO'
    correcoes = {
        'CartÃ£o de CrÃ©dito': 'CARTAO DE CREDITO',
        'Cartão de Crédito': 'CARTAO DE CREDITO',
        'Pix': 'PIX',
        'Boleto': 'BOLETO'
    }
    return correcoes.get(texto, str(texto).upper())

def executar_etl_vendas():
    print("🚀 Iniciando ETL: silver.ent_vendas...")
    
    try:
        # 1. Extração
        df = pd.read_sql("SELECT * FROM bronze.vendas_diarias", engine)
        
        # 2. Transformações Elaboradas
        # Tratamento de Data: Convertendo para datetime e garantindo o padrão ISO
        df['data_venda'] = pd.to_datetime(df['data_venda']).dt.date
        
        # Tratamento de Encoding e Padronização
        df['metodo_pagamento'] = df['metodo_pagamento'].apply(corrigir_encoding_pagamento)
        
        # Garantindo Tipagem Numérica (Evita erros de arredondamento)
        df['valor_unitario'] = pd.to_numeric(df['valor_unitario']).round(2)
        df['valor_total'] = pd.to_numeric(df['valor_total']).round(2)
        
        # Normalização de IDs
        df['id_cliente'] = df['id_cliente'].str.upper()
        df['id_transacao'] = df['id_transacao'].str.upper()
        
        # 3. Carga
        with engine.begin() as conn:
            conn.execute(text("TRUNCATE TABLE silver.ent_vendas"))
            
        df.to_sql('ent_vendas', schema='silver', con=engine, if_exists='append', index=False)
        
        print(f"✅ SUCESSO: {len(df)} transações de vendas processadas na Silver!")
        
    except Exception as e:
        print(f"❌ ERRO: {e}")

if __name__ == "__main__":
    executar_etl_vendas()
import pandas as pd
from sqlalchemy import create_engine, text

# Configuração de Conexão
conn_str = 'mssql+pyodbc://@DESKTOP-ORG2AEE/AdventureWorks2022?driver=ODBC Driver 17 for SQL Server&trusted_connection=yes'
engine = create_engine(conn_str)

# Dicionários de Tradução
TRADUCAO_CORES = {
    'Black': 'PRETO', 'Blue': 'AZUL', 'Grey': 'CINZA', 'Multi': 'COLORIDO',
    'Red': 'VERMELHO', 'Silver': 'PRATA', 'Silver/Black': 'PRATA/PRETO',
    'White': 'BRANCO', 'Yellow': 'AMARELO'
}
TRADUCAO_ESTILO = {'W': 'FEMININO', 'M': 'MASCULINO', 'U': 'UNISSEX'}

def executar_etl_produtos():
    print("🚀 Refinando ETL: silver.ent_produtos...")
    
    try:
        # 1. Extração
        df_origem = pd.read_sql("SELECT * FROM bronze.produtos_erp", engine)
        
        # 2. Mapeamento e Seleção Estrita de Colunas
        mapeamento = {
            'ProductID': 'id_produto', 'Name': 'nome_produto', 
            'ProductNumber': 'codigo_sku', 'Color': 'cor',
            'StandardCost': 'custo_padrao', 'ListPrice': 'preco_lista',
            'Size': 'tamanho', 'Weight': 'peso', 'ProductLine': 'linha_produto',
            'Style': 'estilo', 'SellStartDate': 'data_inicio_venda', 
            'SellEndDate': 'data_fim_venda'
        }
        
        # Criamos o novo DF apenas com as colunas do mapeamento (descarta as demais)
        df = df_origem[list(mapeamento.keys())].rename(columns=mapeamento)

        # 3. Tratamento de Datas (Regra: 1900-01-01 para vazios)
        cols_data = ['data_inicio_venda', 'data_fim_venda']
        for col in cols_data:
            df[col] = pd.to_datetime(df[col]).fillna(pd.Timestamp('1900-01-01'))

        # 4. Traduções de Negócio
        df['cor'] = df['cor'].map(TRADUCAO_CORES)
        df['estilo'] = df['estilo'].map(TRADUCAO_ESTILO)

        # 5. Tratamento de Texto (Upper Case e "NI" para Nulos)
        cols_texto = ['nome_produto', 'codigo_sku', 'cor', 'tamanho', 'linha_produto', 'estilo']
        for col in cols_texto:
            df[col] = df[col].fillna('NI').astype(str).str.upper().replace(['NONE', 'NAN', ''], 'NI')

        # 6. Carga na Silver
        with engine.begin() as conn:
            conn.execute(text("TRUNCATE TABLE silver.ent_produtos"))
            
        df.to_sql('ent_produtos', schema='silver', con=engine, if_exists='append', index=False)
        
        print(f"✅ SUCESSO!")
        
    except Exception as e:
        print(f"❌ ERRO: {e}")

if __name__ == "__main__":
    executar_etl_produtos()
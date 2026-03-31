import pandas as pd
from sqlalchemy import create_engine, text

# Configuração de Conexão
conn_str = 'mssql+pyodbc://@DESKTOP-ORG2AEE/AdventureWorks2022?driver=ODBC Driver 17 for SQL Server&trusted_connection=yes'
engine = create_engine(conn_str)

def executar_etl_gold_produtos():
    print("🚀 Gerando Datamart: gold.dm_produtos_vendas...")
    
    try:
        # 1. Extração dos dados tratados da Silver
        query_vendas = "SELECT id_produto, quantidade, valor_total FROM silver.ent_vendas"
        query_prod = "SELECT id_produto, nome_produto, codigo_sku, cor, tamanho, estilo, custo_padrao FROM silver.ent_produtos"
        
        df_vendas = pd.read_sql(query_vendas, engine)
        df_prod = pd.read_sql(query_prod, engine)
        
        # 2. Agregação de Vendas por id_produto
        df_agg = df_vendas.groupby('id_produto').agg(
            quantidade_total_vendida=('quantidade', 'sum'),
            faturamento_bruto_total=('valor_total', 'sum')
        ).reset_index()
        
        # 3. Cruzamento com Cadastro de Produtos (Enriquecimento)
        df_gold = pd.merge(df_agg, df_prod, on='id_produto', how='inner')
        
        # 4. Cálculo de Métricas Financeiras
        # Custo Total Acumulado (Qtd total vendida * Custo unitário padronizado)
        df_gold['custo_total_acumulado'] = (df_gold['quantidade_total_vendida'] * df_gold['custo_padrao']).round(2)
        
        # Margem de Lucro Total
        df_gold['margem_lucro_total'] = (df_gold['faturamento_bruto_total'] - df_gold['custo_total_acumulado']).round(2)
        
        # Ticket Médio por Produto
        df_gold['ticket_medio_produto'] = (df_gold['faturamento_bruto_total'] / df_gold['quantidade_total_vendida']).round(2)
        
        # Seleção Final de Colunas conforme DDL
        df_final = df_gold[[
            'id_produto', 'nome_produto', 'codigo_sku', 'cor', 'tamanho', 
            'estilo', 'quantidade_total_vendida', 'faturamento_bruto_total', 
            'custo_total_acumulado', 'margem_lucro_total', 'ticket_medio_produto'
        ]]
        
        # 5. Carga
        with engine.begin() as conn:
            conn.execute(text("TRUNCATE TABLE gold.dm_produtos_vendas"))
            
        df_final.to_sql('dm_produtos_vendas', schema='gold', con=engine, if_exists='append', index=False)
        
        print(f"✅ SUCESSO")
        
    except Exception as e:
        print(f"❌ ERRO: {e}")

if __name__ == "__main__":
    executar_etl_gold_produtos()
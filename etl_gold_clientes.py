import pandas as pd
from sqlalchemy import create_engine, text
from datetime import datetime

# Configuração de Conexão
conn_str = 'mssql+pyodbc://@DESKTOP-ORG2AEE/AdventureWorks2022?driver=ODBC Driver 17 for SQL Server&trusted_connection=yes'
engine = create_engine(conn_str)

def executar_etl_gold_clientes():
    print("🚀 Gerando Datamart: gold.dm_clientes_vendas...")
    
    try:
        # 1. Extração dos dados tratados da Silver
        query_vendas = "SELECT id_cliente, data_venda, valor_total FROM silver.ent_vendas"
        query_clientes = "SELECT id_cliente, nome, cidade, uf FROM silver.ent_clientes"
        
        df_vendas = pd.read_sql(query_vendas, engine)
        df_clientes = pd.read_sql(query_clientes, engine)
        
        # 2. Agregação de Métricas por Cliente
        # Agrupamos as vendas para obter faturamento total, contagem e última data
        df_agg = df_vendas.groupby('id_cliente').agg(
            total_faturado_bruto=('valor_total', 'sum'),
            quantidade_pedidos=('id_cliente', 'count'),
            data_ultima_compra=('data_venda', 'max')
        ).reset_index()
        
        # 3. Cruzamento com os dados cadastrais (Enriquecimento)
        df_gold = pd.merge(df_agg, df_clientes, on='id_cliente', how='inner')
        
        # 4. Cálculo de Métricas de Negócio
        # Ticket Médio
        df_gold['ticket_medio_cliente'] = (df_gold['total_faturado_bruto'] / df_gold['quantidade_pedidos']).round(2)
        
        # Flag Recorrente (Mais de 1 pedido)
        df_gold['flag_recorrente'] = df_gold['quantidade_pedidos'].apply(lambda x: 'SIM' if x > 1 else 'NAO')
        
        # Status de Atividade (Regra: Ativo se comprou nos últimos 90 dias a partir da data atual do sistema)
        hoje = pd.to_datetime('2026-03-25') # Data fixa baseada no contexto do projeto
        df_gold['data_ultima_compra'] = pd.to_datetime(df_gold['data_ultima_compra'])
        df_gold['status_atividade'] = df_gold['data_ultima_compra'].apply(
            lambda x: 'ATIVO' if (hoje - x).days <= 90 else 'INATIVO'
        )
        
        # Seleção Final de Colunas (Organização conforme DDL)
        df_final = df_gold[[
            'id_cliente', 'nome', 'cidade', 'uf', 'total_faturado_bruto', 
            'quantidade_pedidos', 'ticket_medio_cliente', 'data_ultima_compra', 
            'status_atividade', 'flag_recorrente'
        ]].rename(columns={'nome': 'nome_cliente'})
        
        # 5. Carga
        with engine.begin() as conn:
            conn.execute(text("TRUNCATE TABLE gold.dm_clientes_vendas"))
            
        df_final.to_sql('dm_clientes_vendas', schema='gold', con=engine, if_exists='append', index=False)
        
        print(f"✅ SUCESSO!")
        
    except Exception as e:
        print(f"❌ ERRO: {e}")

if __name__ == "__main__":
    executar_etl_gold_clientes()
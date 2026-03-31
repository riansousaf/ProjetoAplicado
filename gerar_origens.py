import pandas as pd
import json
import os
from faker import Faker
import uuid
import random

fake = Faker('pt_BR')

# Configuração de pastas (Landing Zone)
base_path = 'landing_zone'
os.makedirs(f'{base_path}/clientes_json', exist_ok=True)
os.makedirs(f'{base_path}/vendas_csv', exist_ok=True)

def gerar_dados_landing_zone(n_clientes=250, n_vendas=5000):
    # 1. Gerar Clientes (JSON)
    clientes_list = []
    cidades_reais = ["São Paulo", "Rio de Janeiro", "Belo Horizonte", "Curitiba", "Porto Alegre", "Salvador"]
    for _ in range(n_clientes):
        c_id = str(uuid.uuid4())
        cliente = {
            "id_cliente": c_id,
            "cadastro": {
                "nome": fake.name(),
                "cpf": fake.cpf(),
                "dt_nascimento": fake.date_of_birth(minimum_age=18, maximum_age=70).isoformat()
            },
            "contato": {"email": fake.email(), "tel": fake.phone_number()},
            "localidade": {
                "cidade": random.choice(cidades_reais), # Corrigido aqui
                "uf": random.choice(["SP", "RJ", "MG", "PR", "RS", "BA"])
            }
        }
        clientes_list.append(c_id)
        
        # Salva cada cliente em um arquivo individual (simulando eventos de API)
        with open(f'{base_path}/clientes_json/cli_{c_id[:8]}.json', 'w', encoding='utf-8') as f:
            json.dump(cliente, f, ensure_ascii=False, indent=4)

    # 2. Gerar Vendas (CSV)
    vendas = []
    produtos_exemplo = [1,2,3,4,316,317,318,319,320,321,322,323,324,325,326,327,328,329,330,331,332,341,342,343,344,345,346,347,348,349,350,351,352,355,356,357,358,359,360,361,362,363,364,365,366,367,368,369,370,371,372,373,374,375,376,377,378,379,380,381,382,383,384,385,386,387,388,389,390,391,392,393,394,395,396,397,398,399,400,401,402,403,404,405,406,407,408,409,410,411,412,413,414,415,416,417,418,419,420,421,422,423,424,425,426,427,428,429,430,431,432,433,434,435,436,437,438,439,440,441,442,443,444,445,446,447,448,449,450,451,452,453,454,455,456,457,458,459,460,461,462,463,464,465,466,467,468,469,470,471,472,473,474,475,476,477,478,479,480,481,482,483,484,485,486,487,488,489,490,491,492,493,494,495,496,497,504,505,506,507,508,509,510,511,512,513,514,515,516,517,518,519,520,521,522,523,524,525,526,527,528,529,530,531,532,533,534,535,679,680,706,707,708,709,710,711,712,713,714,715,716,717,718,719,720,721,722,723,724,725,726,727,728,729,730,731,732,733,734,735,736,737,738,739,740,741,742,743,744,745,746,747,748,749,750,751,752,753,754,755,756,757,758,759,760,761,762,763,764,765,766,767,768,769,770,771,772,773,774,775,776,777,778,779,780,781,782,783,784,785,786,787,788,789,790,791,792,793,794,795,796,797,798,799,800,801,802,803,804,805,806,807,808,809,810,811,812,813,814,815,816,817,818,819,820,821,822,823,824,825,826,827,828,829,830,831,832,833,834,835,836,837,838,839,840,841,842,843,844,845,846,847,848,849,850,851,852,853,854,855,856,857,858,859,860,861,862,863,864,865,866,867,868,869,870,871,872,873,874,875,876,877,878,879,880,881,882,883,884,885,886,887,888,889,890,891,892,893,894,895,896,897,898,899,900,901,902,903,904,905,906,907,908,909,910,911,912,913,914,915,916,917,918,919,920,921,922,923,924,925,926,927,928,929,930,931,932,933,934,935,936,937,938,939,940,941,942,943,944,945,946,947,948,949,950,951,952,953,954,955,956,957,958,959,960,961,962,963,964,965,966,967,968,969,970,971,972,973,974,975,976,977,978,979,980,981,982,983,984,985,986,987,988,989,990,991,992,993,994,995,996,997,998,999]
    
    for _ in range(n_vendas):

        qtd = random.randint(1, 5)
        preco = round(random.uniform(50.0, 2000.0), 2)

        vendas.append({
            "id_transacao": str(uuid.uuid4())[:12],
            "data_venda": fake.date_between(start_date='-60d', end_date='today'),
            "id_cliente": random.choice(clientes_list),
            "id_produto": random.choice(produtos_exemplo),
            "quantidade": qtd,
            "valor_unitario": preco,
            "valor_total": round(qtd * preco, 2),
            "metodo_pagamento": random.choice(['Cartão de Crédito', 'Pix', 'Boleto'])
        })
    
    df_vendas = pd.DataFrame(vendas)
    df_vendas.to_csv(f'{base_path}/vendas_csv/vendas_diarias.csv', index=False, sep=';', encoding='utf-8')

    print(f"Sucesso! Gerados {n_clientes} JSONs e 1 CSV com {n_vendas} vendas.")

if __name__ == "__main__":
    print(f"Diretório atual de execução: {os.getcwd()}")
    gerar_dados_landing_zone()
    
    # Validação extra no terminal
    if os.path.exists('landing_zone/vendas_csv/vendas_diarias.csv'):
        print("\n✅ SUCESSO: Arquivos criados na pasta landing_zone!")
    else:
        print("\n❌ ERRO: Os arquivos não foram encontrados no diretório esperado.")
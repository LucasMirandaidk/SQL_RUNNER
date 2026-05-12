import pyodbc
import pandas as pd
import schedule, json
import time
import os
import logging

from datetime import datetime

logging.basicConfig(
    filename='agendador.log',  # Log para um arquivo
    level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    encoding='utf-8'
)
logging.info("Iniciando o agendador de consultas SQL")

# Verifica se o horário está entre dois horários definidos
def horario_janela(i, f):
    now = datetime.now().time()
    return datetime.strptime(i, "%H:%M").time() <= now <= datetime.strptime(f, "%H:%M").time()

# Função responsável pela lógica de fazer a query
def executar_query(query, nome_arquivo, caminho_pasta, conexao_str):
    try:
        conn = pyodbc.connect(conexao_str, timeout=60) # 300 segundos = 5min
        cursor = conn.cursor()
        cursor.execute(query)
        logging.info(f"Conectado ao banco de dados para a consulta '{nome_arquivo}'")

        if cursor.description is None:
            logging.warning(f"Query '{nome_arquivo}' não retornou resultados.")
            return None


        dados = cursor.fetchall()
        df = pd.DataFrame.from_records(dados, columns=[desc[0] for desc in cursor.description])

        os.makedirs(caminho_pasta, exist_ok=True)
        timestamp = datetime.now().strftime("-%d-%m-%Y-%H-%M-%S")
        caminho_completo = os.path.join(caminho_pasta, f"{nome_arquivo}_{timestamp}.csv")

        df.to_csv(caminho_completo, index=False, encoding='utf-8-sig')
        print(f"[{datetime.now()}] Exportado: {caminho_completo}")
        logging.info(f"Consulta '{nome_arquivo}' executada e exportada para {caminho_completo}")

        conn.close()
        return df

    except Exception as e:
        logging.warning(f"Erro na execução de '{nome_arquivo}': {e}", exc_info=True)
        print(f"Erro: {e} Para mais informações verifique o agendador.log")
        return None

# Queries =
with open("queries.json", encoding="utf-8") as f:
    queries = json.load(f)


CONEXAO_AO_BANCO = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=;"
    "DATABASE=;"
    "UID=;"
    "PWD="
    #"Trusted_Connection=yes;" # Usar autenticação do Windows, remover/comnentar quando usar autenticação no SQL
)


for config in queries:
    if not config.get("ativo", False):
        continue

    if config["frequencia"] == "daily":
        schedule.every().day.at(config["horario"]).do(
            executar_query,
            query=config["query"],
            nome_arquivo=config["nome"],
            caminho_pasta="./resultados",
            conexao_str=CONEXAO_AO_BANCO
        )
        logging.info(f"Agendada: {config['nome']} as {config['horario']}")

    elif config["frequencia"] == "interval":
        schedule.every(config["intervalo"]).minutes.do(
            lambda cfg=config: horario_janela(cfg["janela_inicio"], cfg["janela_fim"])
            and executar_query(
                query=cfg["query"],
                nome_arquivo=cfg["nome"],
                caminho_pasta="./resultados",
                conexao_str=CONEXAO_AO_BANCO
            )
        )
        logging.info(f"Agendada: {config['nome']} para entre {config['janela_inicio']} e {config['janela_fim']} com intervalo de {config['intervalo']} minutos.")

# Loop principal
print(r"""
 ______  ______  __           ______  __  __  __   __  __   __  ______  ______    
/\  ___\/\  __ \/\ \         /\  == \/\ \/\ \/\ "-.\ \/\ "-.\ \/\  ___\/\  == \   
\ \___  \ \ \/\_\ \ \____    \ \  __<\ \ \_\ \ \ \-.  \ \ \-.  \ \  __\\ \  __<   
 \/\_____\ \___\_\ \_____\    \ \_\ \_\ \_____\ \_\\"\_\ \_\\"\_\ \_____\ \_\ \_\ 
  \/_____/\/___/_/\/_____/     \/_/ /_/\/_____/\/_/ \/_/\/_/ \/_/\/_____/\/_/ /_/ 
                                                                                 
""")
print(f"<-------------------------- Aplicação Iniciada ----------------------------->")
while True:
    schedule.run_pending()
    time.sleep(30)

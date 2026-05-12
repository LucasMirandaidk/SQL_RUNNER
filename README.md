# SQL Runner - Agendador de Consultas SQL

Este projeto é um agendador automático para executar consultas SQL em um banco de dados SQL Server e exportar os resultados para arquivos CSV. Ele utiliza agendamento para rodar tarefas diárias ou em intervalos específicos dentro de uma janela de horário.

## Funcionalidades

- Execução de queries SQL configuráveis via arquivo JSON.
- Agendamento diário ou em intervalos com janela de horário.
- Exportação automática dos resultados para CSV.
- Logging de operações para monitoramento.

## Pré-requisitos

- Python 3.x
- Driver ODBC para SQL Server (ex.: ODBC Driver 17 for SQL Server) - baixe do site da Microsoft se necessário.
- Acesso a um banco de dados SQL Server.

## Instalação

1. Clone ou baixe o repositório.
2. Instale as dependências:
   ```
   pip install -r requirements.txt
   ```

## Configuração

1. Edite `queries.json` para adicionar suas consultas SQL. Cada entrada deve ter:
   - `nome`: Nome da consulta.
   - `query`: A query SQL a ser executada.
   - `horario`: Horário para execução (formato HH:MM) se frequência for "daily".
   - `frequencia`: "daily" ou "interval".
   - `intervalo`: Minutos entre execuções (se "interval").
   - `janela_inicio` e `janela_fim`: Janela de horário (formato HH:MM) para intervalos.
   - `ativo`: true para ativar.

2. Em `main.py`, preencha a string de conexão `CONEXAO_AO_BANCO` com os detalhes do seu banco:
   - SERVER
   - DATABASE
   - UID
   - PWD

   Exemplo:
   ```
   CONEXAO_AO_BANCO = (
       "DRIVER={ODBC Driver 17 for SQL Server};"
       "SERVER=seu_servidor;"
       "DATABASE=sua_base;"
       "UID=seu_usuario;"
       "PWD=sua_senha"
   )
   ```

## Execução

Execute o script principal:
```
python main.py
```

O programa ficará rodando em loop, verificando agendamentos a cada 30 segundos. Os CSVs serão salvos na pasta `./resultados`.

## Logs

Os logs são salvos em `agendador.log` para monitoramento de execuções e erros.

## Licença

Este projeto é de uso pessoal. Ajuste conforme necessário.
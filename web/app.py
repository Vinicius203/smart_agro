import csv
import json
import os
import sqlite3
from io import StringIO

import paho.mqtt.publish as mqtt_publish
from flask import Flask, jsonify, make_response, render_template, request

from iot.config import BROKER_PORT, BROKER_URL

# ==============================================================================
# CONFIGURAÇÕES E CAMINHOS DA APLICAÇÃO WEB
# ==============================================================================
PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(PASTA_ATUAL, "..", "database", "agro_data.db")

app = Flask(__name__)


def consultar_banco(query: str, args: tuple = ()) -> list[sqlite3.Row]:
    """Abre conexão, executa a query, busca os resultados e fecha o banco com segurança."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(query, args)
        linhas = cursor.fetchall()
    return linhas


# ==============================================================================
# ROTAS FRONTEND
# ==============================================================================
@app.route("/")
def index():
    """Renderiza a página principal do Gêmeo Digital."""
    return render_template("index.html")


# ==============================================================================
# ROTAS DA API DE DADOS E TELEMETRIA
# ==============================================================================
@app.route("/api/estufas")
def api_estufas():
    """Retorna um dicionário com todas as estufas e suas respectivas caixas ativas."""
    query = """
        SELECT DISTINCT id_estufa, id_caixa, cultura 
        FROM telemetria 
        ORDER BY id_estufa, id_caixa
    """
    linhas = consultar_banco(query)
    estufas = {}

    for linha in linhas:
        e = linha["id_estufa"]
        if e not in estufas:
            estufas[e] = []
        estufas[e].append({"id_caixa": linha["id_caixa"], "cultura": linha["cultura"]})

    return jsonify(estufas)


@app.route("/api/dados/<id_estufa>/<id_caixa>")
def api_dados(id_estufa: str, id_caixa: str):
    """Busca os últimos 15 registros de telemetria de uma caixa específica para o gráfico."""
    query = """
        SELECT timestamp, temperatura, umidade, gotejamento, clima 
        FROM telemetria 
        WHERE id_estufa = ? AND id_caixa = ? 
        ORDER BY id DESC LIMIT 15
    """
    linhas = consultar_banco(query, (id_estufa, id_caixa))
    dados = [dict(linha) for linha in reversed(linhas)]

    return jsonify(dados)


@app.route("/api/status")
def api_status():
    """Retorna o último registro (status atual) de cada caixa registrada no banco."""
    query = """
        SELECT id_estufa, id_caixa, cultura, temperatura, umidade 
        FROM telemetria 
        WHERE id IN (
            SELECT MAX(id) 
            FROM telemetria 
            GROUP BY id_estufa, id_caixa
        )
    """
    linhas = consultar_banco(query)
    return jsonify([dict(linha) for linha in linhas])


@app.route("/api/consumo/<id_estufa>/<id_caixa>")
def api_consumo(id_estufa: str, id_caixa: str):
    """Calcula os ciclos totais e da última hora do gotejamento para relatórios de ESG."""
    query_total = """
        SELECT COUNT(id) as ciclos 
        FROM telemetria 
        WHERE id_estufa = ? AND id_caixa = ? AND gotejamento = 'ON'
    """
    query_hora = """
        SELECT COUNT(id) as ciclos 
        FROM telemetria 
        WHERE id_estufa = ? AND id_caixa = ? AND gotejamento = 'ON'
        AND timestamp >= datetime('now', '-1 hour')
    """
    linhas_total = consultar_banco(query_total, (id_estufa, id_caixa))
    linhas_hora = consultar_banco(query_hora, (id_estufa, id_caixa))

    return jsonify(
        {
            "ciclos_total": linhas_total[0]["ciclos"],
            "ciclos_ultima_hora": linhas_hora[0]["ciclos"],
        }
    )


# ==============================================================================
# ROTA DE EXPORTAÇÃO (EXCEL/CSV)
# ==============================================================================
@app.route("/api/exportar/<id_estufa>/<id_caixa>")
def api_exportar(id_estufa: str, id_caixa: str):
    """Gera e retorna um arquivo CSV formatado com todo o histórico da caixa (UTC-3)."""
    query = """
        SELECT datetime(timestamp, '-3 hours') as data_hora_local, 
               temperatura, umidade, gotejamento, clima 
        FROM telemetria 
        WHERE id_estufa = ? AND id_caixa = ? 
        ORDER BY id ASC
    """
    linhas = consultar_banco(query, (id_estufa, id_caixa))

    si = StringIO()
    escritor = csv.writer(si, delimiter=";")
    escritor.writerow(
        [
            "Data/Hora (UTC-3)",
            "Temperatura (C)",
            "Umidade do Solo (%)",
            "Gotejamento",
            "Climatizacao",
        ]
    )

    for linha in linhas:
        escritor.writerow(
            [
                linha["data_hora_local"],
                str(linha["temperatura"]).replace(".", ","),
                str(linha["umidade"]).replace(".", ","),
                linha["gotejamento"],
                linha["clima"],
            ]
        )

    resposta = make_response(si.getvalue())
    resposta.headers["Content-Disposition"] = (
        f"attachment; filename=historico_estufa_{id_estufa}_caixa_{id_caixa}.csv"
    )
    resposta.headers["Content-Type"] = "text/csv; charset=utf-8"
    return resposta


# ==============================================================================
# ROTA DE CONTROLE BIDIRECIONAL (OVERRIDE)
# ==============================================================================
@app.route("/api/comando", methods=["POST"])
def api_comando():
    """Recebe a ordem manual via POST e publica no broker MQTT para o Simulador processar."""
    dados = request.get_json()

    id_estufa = dados.get("estufa")
    id_caixa = dados.get("caixa")
    atuador = dados.get("atuador")
    estado = dados.get("estado")

    topico = f"smartagro/comandos/{id_estufa}/{id_caixa}"
    payload = json.dumps({"atuador": atuador, "estado": estado})

    try:
        mqtt_publish.single(
            topico, payload=payload, hostname=BROKER_URL, port=BROKER_PORT
        )
        return jsonify(
            {
                "status": "sucesso",
                "mensagem": f"Comando {estado} enviado para {atuador}.",
            }
        )
    except Exception as e:
        print(f"Erro ao enviar comando MQTT: {e}")
        return jsonify({"status": "erro", "mensagem": str(e)}), 500


if __name__ == "__main__":
    print("=" * 60)
    print(" SERVIDOR WEB INICIADO - API PRONTA ")
    print(" Acesse no navegador: http://127.0.0.1:5000")
    print("=" * 60)
    app.run(debug=True, port=5000)

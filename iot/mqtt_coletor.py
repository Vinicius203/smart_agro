import json
import logging
import os
import sqlite3

import paho.mqtt.client as mqtt

from iot.config import BROKER_PORT, BROKER_URL, TOPICO_BASE

PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(PASTA_ATUAL, "..", "database", "agro_data.db")
TOPICO_ASSINATURA = f"{TOPICO_BASE}/#"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()],
)


def inicializar_banco() -> None:
    """Cria a pasta, o banco de dados e a tabela de telemetria, se não existirem."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS telemetria (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                id_estufa TEXT,
                id_caixa TEXT,
                cultura TEXT,
                temperatura REAL,
                umidade REAL,
                gotejamento TEXT,
                clima TEXT
            )
        """)
    logging.info("Banco de dados inicializado e pronto para gravação!")


def on_connect(
    client: mqtt.Client, _userdata, _flags, reason_code, _properties
) -> None:
    """Callback acionado ao conectar com o broker MQTT."""
    if reason_code == 0:
        logging.info(f"Conectado ao broker! Ouvindo o tópico: {TOPICO_ASSINATURA}")
        client.subscribe(TOPICO_ASSINATURA)
    else:
        logging.error(f"Falha ao conectar. Código: {reason_code}")


def on_message(client: mqtt.Client, _userdata, msg: mqtt.MQTTMessage) -> None:
    """Callback acionado sempre que uma nova telemetria é recebida."""
    try:
        payload = json.loads(msg.payload.decode("utf-8"))

        partes_topico = msg.topic.split("/")
        id_estufa = partes_topico[-2]
        id_caixa = partes_topico[-1]

        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO telemetria (id_estufa, id_caixa, cultura, temperatura, umidade, gotejamento, clima)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    id_estufa,
                    id_caixa,
                    payload.get("cultura", "Desconhecida"),
                    payload.get("temperatura", 0.0),
                    payload.get("umidade_solo", 0.0),
                    payload.get("estado_gotejamento", "OFF"),
                    payload.get("estado_clima", "OFF"),
                ),
            )

        logging.info(
            f"Salvo no BD -> Estufa {id_estufa} | Caixa {id_caixa} | Temp: {payload.get('temperatura')}°C"
        )

    except json.JSONDecodeError:
        logging.error(f"Erro ao decodificar JSON recebido no tópico {msg.topic}.")
    except Exception as e:
        logging.error(f"Erro ao processar e salvar a mensagem: {e}")


def iniciar_coletor() -> None:
    """Configura e inicia o cliente MQTT para coleta contínua."""
    inicializar_banco()

    cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    cliente.on_connect = on_connect
    cliente.on_message = on_message

    try:
        logging.info(f"Conectando ao broker MQTT em {BROKER_URL}:{BROKER_PORT}...")
        cliente.connect(BROKER_URL, BROKER_PORT, 60)
        cliente.loop_forever()
    except KeyboardInterrupt:
        logging.info("\nComando de parada recebido. Coletor encerrado com segurança.")
    finally:
        cliente.disconnect()


if __name__ == "__main__":
    iniciar_coletor()

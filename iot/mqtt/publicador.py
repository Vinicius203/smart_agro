import json
import logging

import paho.mqtt.client as mqtt

from iot.config import BROKER_PORT, BROKER_URL, TOPICO_BASE


class PublicadorMQTT:
    """Gerencia a comunicação bidirecional com o Broker MQTT (Telemetria e Comandos)."""

    def __init__(self, estufas_referencia: dict = None) -> None:
        self.estufas_ativas = (
            estufas_referencia if estufas_referencia is not None else {}
        )

        self.cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self.cliente.on_connect = self._on_connect
        self.cliente.on_message = self._on_message

        logging.info(f"Conectando ao broker MQTT em {BROKER_URL}:{BROKER_PORT}...")
        try:
            self.cliente.connect(BROKER_URL, BROKER_PORT, 60)
            self.cliente.loop_start()
        except Exception as e:
            logging.error(f"Falha ao conectar no broker MQTT: {e}")

    def _on_connect(self, _client, _userdata, _flags, reason_code, _properties) -> None:
        """Callback acionado ao estabelecer conexão com sucesso."""
        if reason_code == 0:
            logging.info("Conexão bem-sucedida ao Broker MQTT Principal!")

            topico_comandos = "smartagro/comandos/#"
            self.cliente.subscribe(topico_comandos)
            logging.info(
                f"Inscrito com sucesso no tópico de comandos: {topico_comandos}"
            )
        else:
            logging.error(f"Falha na conexão. Código de erro: {reason_code}")

    def _on_message(self, _client, _userdata, msg: mqtt.MQTTMessage) -> None:
        """Intercepta comandos de Override enviados pela Web e aplica na simulação."""
        try:
            partes = msg.topic.split("/")
            id_estufa = partes[-2]
            id_caixa = partes[-1]

            comando = json.loads(msg.payload.decode("utf-8"))
            atuador = comando.get("atuador")
            estado = comando.get("estado")

            if id_estufa in self.estufas_ativas:
                estufa = self.estufas_ativas[id_estufa]
                for caixa in estufa.caixas:
                    if caixa.id_caixa == id_caixa:
                        if atuador == "gotejamento":
                            caixa.override_gotejamento = estado
                        elif atuador == "clima":
                            caixa.override_clima = estado

                        logging.info(
                            f"⚡ [OVERRIDE] Ordem Executada: Estufa {id_estufa} | Caixa {id_caixa} -> {atuador} = {estado}"
                        )
                        return
        except json.JSONDecodeError:
            logging.error("Erro ao decodificar comando JSON.")
        except Exception as e:
            logging.error(f"Erro ao processar comando MQTT: {e}")

    def publicar_telemetria(self, id_estufa: str, id_caixa: str, dados: dict) -> None:
        """Publica os dados biológicos e de estado da caixa no broker."""
        try:
            topico = f"{TOPICO_BASE}/{id_estufa}/{id_caixa}"
            payload = json.dumps(dados)

            resultado = self.cliente.publish(topico, payload)

            if resultado.rc == mqtt.MQTT_ERR_SUCCESS:
                logging.info(
                    f"Publicado: Estufa {id_estufa} | Caixa {id_caixa} -> Temp: {dados['temperatura']}°C"
                )
            else:
                logging.warning(
                    f"Falha ao tentar publicar na Estufa {id_estufa} | Caixa {id_caixa}"
                )

        except Exception as e:
            logging.error(f"Erro inesperado ao publicar telemetria: {e}")

    def desconectar(self) -> None:
        """Encerra as threads e desconecta do broker com segurança."""
        self.cliente.loop_stop()
        self.cliente.disconnect()
        logging.info("Desconectado do Broker MQTT com segurança.")

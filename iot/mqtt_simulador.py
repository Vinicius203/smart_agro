import logging
import time

from iot.models.estufa import Estufa
from iot.mqtt.publicador import PublicadorMQTT

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()],
)


def inicializar_estufas() -> dict[str, Estufa]:
    """Cria e retorna o dicionário de estufas com suas respectivas caixas e culturas."""
    logging.info("Cadastrando Estufas e Caixas ...")

    estufa1 = Estufa(id_estufa="01")
    estufa1.adicionar_caixa(id_caixa="A", tipo_cultura="alface")
    estufa1.adicionar_caixa(id_caixa="B", tipo_cultura="tomate")
    estufa1.adicionar_caixa(id_caixa="C", tipo_cultura="pepino")

    estufa2 = Estufa(id_estufa="02")
    estufa2.adicionar_caixa(id_caixa="A", tipo_cultura="morango")
    estufa2.adicionar_caixa(id_caixa="B", tipo_cultura="cafe_viveiro")

    estufa3 = Estufa(id_estufa="03")
    estufa3.adicionar_caixa(id_caixa="A", tipo_cultura="orquidea")
    estufa3.adicionar_caixa(id_caixa="B", tipo_cultura="suculenta")

    return {
        "01": estufa1,
        "02": estufa2,
        "03": estufa3,
    }


def main() -> None:
    """Função principal que gerencia o loop de simulação e publicação MQTT."""
    logging.info("=" * 60)
    logging.info(" INICIANDO SIMULADOR - SMARTAGRO")
    logging.info("=" * 60)

    estufas_ativas = inicializar_estufas()
    publicador = PublicadorMQTT(estufas_referencia=estufas_ativas)

    logging.info("Cadastro concluído! Iniciando simulação temporal ...\n")

    try:
        while True:
            for estufa in estufas_ativas.values():
                estufa.atualizar_todas_as_caixas()

                dados_estufa = estufa.coletar_dados_estufa()

                for dados_caixa in dados_estufa:
                    id_caixa_limpo = dados_caixa["caixa_id"].split("_")[1]

                    publicador.publicar_telemetria(
                        estufa.id_estufa, id_caixa_limpo, dados_caixa
                    )

            logging.info("-" * 60)
            time.sleep(10)

    except KeyboardInterrupt:
        logging.info("\nComando de parada (Ctrl+C) recebido. Encerrando simulação ...")
    finally:
        publicador.desconectar()
        logging.info("Sistema SmartAgro desligado com segurança.")


if __name__ == "__main__":
    main()

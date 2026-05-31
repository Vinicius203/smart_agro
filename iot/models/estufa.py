from iot.models.caixa import Caixa


class Estufa:
    """Representa uma estufa física que gerencia múltiplas caixas de cultivo."""

    def __init__(self, id_estufa: str):
        self.id_estufa = id_estufa
        self.caixas: list[Caixa] = []

    def adicionar_caixa(self, id_caixa: str, tipo_cultura: str) -> None:
        """Instancia e adiciona uma nova caixa de cultivo à estufa."""
        nova_caixa = Caixa(id_caixa, tipo_cultura)
        self.caixas.append(nova_caixa)

    def atualizar_todas_as_caixas(self) -> None:
        """Aciona o motor de simulação temporal para todas as caixas internas."""
        for caixa in self.caixas:
            caixa.atualizar_estado()

    def coletar_dados_estufa(self) -> list[dict]:
        """Coleta o pacote de telemetria atual de todas as caixas."""
        return [caixa.obter_telemetria() for caixa in self.caixas]

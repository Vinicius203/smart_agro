import random
from iot.config import PERFIS_CULTURAS


class Caixa:
    """Representa uma caixa de cultivo com simulação de biologia e atuadores."""

    def __init__(self, id_caixa: str, tipo_cultura: str):
        self.id_caixa = id_caixa
        self.tipo_cultura = tipo_cultura
        self.perfil = PERFIS_CULTURAS.get(tipo_cultura, PERFIS_CULTURAS["tomate"])

        # Estado inicial baseado no perfil
        self.temp_media = (
            self.perfil["temp_minima_ideal"] + self.perfil["temp_maxima_ideal"]
        ) / 2.0
        self.temperatura = round(random.gauss(self.temp_media, 2.0), 2)

        self.umidade_solo = round(
            random.uniform(
                self.perfil["umidade_minima_ideal"], self.perfil["umidade_maxima_ideal"]
            ),
            2,
        )

        # Atuadores (físicos)
        self.gotejamento_ligado = False
        self.controle_clima_ligado = False

        # Controle de Operação (Manual/Override)
        self.override_gotejamento = "AUTO"
        self.override_clima = "AUTO"

    def atualizar_estado(self):
        """Atualiza os dados biológicos da planta e toma decisão sobre os atuadores."""

        # --- 1. Simulação Física e Biológica ---
        variacao_temp = random.gauss(0.1, 0.3)
        if self.controle_clima_ligado:
            variacao_temp -= 0.6

        self.temperatura += variacao_temp

        if self.gotejamento_ligado:
            self.umidade_solo += self.perfil["taxa_gotejamento"]
        else:
            fator_vento = 1.5 if self.controle_clima_ligado else 1.0
            proporcao_agua = self.umidade_solo / 100.0
            evaporacao_real = (
                self.perfil["taxa_evaporacao_base"] * proporcao_agua * fator_vento
            )

            self.umidade_solo -= max(0.05, evaporacao_real)

        # Trava de segurança (0 a 100%)
        self.umidade_solo = max(0.0, min(100.0, self.umidade_solo))

        # --- 2. Lógica de Controle: Climatização ---
        if self.override_clima == "AUTO":
            if self.temperatura >= self.perfil["temp_maxima_ideal"]:
                self.controle_clima_ligado = True
            elif self.temperatura <= self.perfil["temp_minima_ideal"]:
                self.controle_clima_ligado = False
        else:
            self.controle_clima_ligado = self.override_clima == "ON"

        # --- 3. Lógica de Controle: Gotejamento ---
        if self.override_gotejamento == "AUTO":
            if self.umidade_solo <= self.perfil["umidade_minima_ideal"]:
                self.gotejamento_ligado = True
            elif self.umidade_solo >= self.perfil["umidade_maxima_ideal"]:
                self.gotejamento_ligado = False
        else:
            self.gotejamento_ligado = self.override_gotejamento == "ON"

        # Arredondamento final
        self.temperatura = round(self.temperatura, 2)
        self.umidade_solo = round(self.umidade_solo, 2)

    def obter_telemetria(self) -> dict:
        """Retorna o pacote de dados atual da caixa."""
        return {
            "caixa_id": f"caixa_{self.id_caixa}",
            "cultura": self.tipo_cultura,
            "temperatura": self.temperatura,
            "umidade_solo": self.umidade_solo,
            "estado_gotejamento": "ON" if self.gotejamento_ligado else "OFF",
            "estado_clima": "ON" if self.controle_clima_ligado else "OFF",
        }

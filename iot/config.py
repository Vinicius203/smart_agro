BROKER_URL = "broker.hivemq.com"
BROKER_PORT = 1883
TOPICO_BASE = "iot/projeto_final/smartagro/fazenda"

# ==========================================
# Perfis Botânicos das Culturas
# ==========================================
PERFIS_CULTURAS = {
    "alface": {
        "temp_minima_ideal": 15.0,
        "temp_maxima_ideal": 24.0,
        "umidade_minima_ideal": 65.0,
        "umidade_maxima_ideal": 85.0,
        "taxa_evaporacao_base": 0.5,
        "taxa_gotejamento": 2.0,
    },
    "tomate": {
        "temp_minima_ideal": 18.0,
        "temp_maxima_ideal": 28.0,
        "umidade_minima_ideal": 50.0,
        "umidade_maxima_ideal": 70.0,
        "taxa_evaporacao_base": 0.6,
        "taxa_gotejamento": 2.5,
    },
    "pepino": {
        "temp_minima_ideal": 20.0,
        "temp_maxima_ideal": 30.0,
        "umidade_minima_ideal": 60.0,
        "umidade_maxima_ideal": 80.0,
        "taxa_evaporacao_base": 0.7,
        "taxa_gotejamento": 2.2,
    },
    "morango": {
        "temp_minima_ideal": 13.0,
        "temp_maxima_ideal": 26.0,
        "umidade_minima_ideal": 55.0,
        "umidade_maxima_ideal": 75.0,
        "taxa_evaporacao_base": 0.4,
        "taxa_gotejamento": 1.5,
    },
    "cafe_viveiro": {
        "temp_minima_ideal": 22.0,
        "temp_maxima_ideal": 32.0,
        "umidade_minima_ideal": 50.0,
        "umidade_maxima_ideal": 65.0,
        "taxa_evaporacao_base": 0.8,
        "taxa_gotejamento": 3.0,
    },
    "orquidea": {
        "temp_minima_ideal": 18.0,
        "temp_maxima_ideal": 25.0,
        "umidade_minima_ideal": 40.0,
        "umidade_maxima_ideal": 60.0,
        "taxa_evaporacao_base": 0.3,
        "taxa_gotejamento": 1.0,
    },
    "suculenta": {
        "temp_minima_ideal": 10.0,
        "temp_maxima_ideal": 35.0,
        "umidade_minima_ideal": 15.0,
        "umidade_maxima_ideal": 30.0,
        "taxa_evaporacao_base": 0.2,
        "taxa_gotejamento": 0.5,
    },
}

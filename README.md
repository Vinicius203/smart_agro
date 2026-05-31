# 🌱 SmartAgro - Aplicação de Monitoramente Agrícola

![Status](https://img.shields.io/badge/Status-Concluído-success)
![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Flask](https://img.shields.io/badge/Flask-Backend-lightgrey)
![MQTT](https://img.shields.io/badge/MQTT-HiveMQ-orange)

O **SmartAgro** é um projeto completo de engenharia de software focado em Internet das Coisas (IoT). Ele simula o comportamento biológico de diferentes culturas agrícolas e aplica o conceito de **Gêmeo Digital (Digital Twin)** combinado com um painel **SCADA** de controle bidirecional em tempo real.

---

## 🚀 Principais Funcionalidades

- 📊 **Telemetria em Tempo Real:** Leitura contínua de temperatura e umidade do solo com gráficos dinâmicos (Chart.js) atualizados automaticamente (Malha Aberta).
- 🎛️ **Controle SCADA (Override):** Operação manual de atuadores (Bomba de Gotejamento e Climatização) disparando comandos do navegador direto para as estufas virtuais via protocolo MQTT.
- 🚨 **Radar Global de Anomalias:** Sistema de background que varre toda a fazenda a cada 60 segundos. Se qualquer planta ficar fora dos limites ideais por mais de 1 minuto, emite alertas visuais globais (Toasts e Banners).
- 💧 **Métricas de Sustentabilidade (ESG):** Cálculo ao vivo do volume de água consumido pelas bombas (Total e na Última Hora).
- 📥 **Data Engineering (Exportação):** Extração de relatórios CSV do histórico completo de cada caixa, com tratamento automático de fuso horário (UTC-3).

---

## 🛠️ Arquitetura e Tecnologias

O projeto é dividido em um motor de simulação IoT e um Servidor Web, interligados pelo protocolo MQTT e banco de dados relacional.

- **Backend / IoT Engine:** Python 3 (Orientação a Objetos)
- **Mensageria:** Protocolo MQTT (Biblioteca `paho-mqtt` via HiveMQ Público)
- **Banco de Dados:** SQLite3 (Persistência temporal da telemetria)
- **Servidor Web:** Flask API (Python)
- **Frontend:** HTML5, CSS3 (Custom Properties, Flexbox, Grid), Vanilla JS e Chart.js

---

## 📂 Estrutura do Projeto

```text
smartagro/
│
├── database/               # Armazena o banco SQLite (criado automaticamente)
│   └── agro_data.db
│
├── iot/                    # Motor de Simulação e IoT
│   ├── models/             # Classes de Domínio
│   │   ├── caixa.py        # Matemática biológica das plantas e atuadores
│   │   └── estufa.py       # Agrupador de caixas
│   ├── mqtt/               # Camada de Comunicação
│   │   └── publicador.py   # Publica telemetria e escuta comandos web (bidirecional)
│   ├── config.py           # Dicionários de botânica e credenciais MQTT
│   ├── coletor.py          # Assina os tópicos e grava no SQLite
│   └── mqtt_simulador.py   # Main: Loop infinito que dá vida à fazenda
│
├── web/                    # Interface e Backend API
│   ├── static/
│   │   ├── css/style.css   # Estilização profissional e animações
│   │   └── js/main.js      # Lógica SPA, Chart.js e Radar de Alertas
│   ├── templates/
│   │   └── index.html      # Estrutura HTML5 Semântica
│   └── app.py              # Servidor Flask (Rotas Web e APIs de Dados)
│
└── README.md
```

---

## ⚙️ Como Executar (Ambiente de Desenvolvimento)

Para rodar este Gêmeo Digital na sua máquina, siga os passos abaixo. Você precisará de 3 terminais abertos simultaneamente.

**1. Instale as dependências:**

```bash
pip install -r requirements.txt
```

**2. Inicie o Coletor de Dados (Terminal 1):**
_Ele criará o banco de dados e ficará escutando o broker._

```bash
python -m iot.coletor
```

**3. Ligue os Motores da Fazenda Virtual (Terminal 2):**
_O simulador começará a injetar telemetria e aplicar a matemática das plantas._

```bash
python -m iot.mqtt_simulador
```

**4. Suba o Servidor Web Dashboard (Terminal 3):**
_A ponte final entre o banco de dados, o operador e as estufas._

```bash
python web/app.py
```

Acesse **`http://127.0.0.1:5000`** no seu navegador para operar o sistema.

---

_Projeto desenvolvido para fins acadêmicos e demonstração de arquitetura de software IoT._

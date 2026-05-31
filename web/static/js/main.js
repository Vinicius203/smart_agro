let dadosGlobais = {}; 
let estufaAtual = null;
let caixaAtual = null;
let culturaAtual = null; 
let graficoTemp = null;
let graficoUmid = null;
let graficoGot = null;   
let graficoClima = null; 
let loopAtualizacao = null;
let tempoEmPerigo = {};
let estadoBotoesManual = {}

const PERFIS_CULTURAS = {
    "alface": { nome: "Alface", imagem: "https://images.unsplash.com/photo-1591193144634-a2bf060fdb36?w=500&q=80", min_temp: 15.0, max_temp: 24.0, min_umid: 65.0, max_umid: 85.0, taxa_got: 2.0 },
    "tomate": { nome: "Tomate", imagem: "https://images.unsplash.com/photo-1592924357228-91a4daadcfea?w=500&q=80", min_temp: 18.0, max_temp: 28.0, min_umid: 50.0, max_umid: 70.0, taxa_got: 2.5 },
    "pepino": { nome: "Pepino", imagem: "https://images.unsplash.com/photo-1568584711271-6c929fb49b60?w=500&q=80", min_temp: 20.0, max_temp: 30.0, min_umid: 60.0, max_umid: 80.0, taxa_got: 2.2 },
    "morango": { nome: "Morango", imagem: "https://images.unsplash.com/photo-1566804770468-867f6158bda5?w=500&q=80&", min_temp: 13.0, max_temp: 26.0, min_umid: 55.0, max_umid: 75.0, taxa_got: 1.5 },
    "cafe_viveiro": { nome: "Café (Viveiro)", imagem: "https://plus.unsplash.com/premium_photo-1666976509887-e33fa169533f?w=500&q=80", min_temp: 22.0, max_temp: 32.0, min_umid: 50.0, max_umid: 65.0, taxa_got: 3.0 },
    "orquidea": { nome: "Orquídea", imagem: "https://images.unsplash.com/photo-1605996370592-b6f7a81e382e?w=500&q=80", min_temp: 18.0, max_temp: 25.0, min_umid: 40.0, max_umid: 60.0, taxa_got: 1.0 },
    "suculenta": { nome: "Suculenta", imagem: "https://images.unsplash.com/photo-1520302630591-fd1c66edc19d?w=500&q=80&", min_temp: 10.0, max_temp: 35.0, min_umid: 15.0, max_umid: 30.0, taxa_got: 0.5 },
};

// ==============================================================================
// 1. INICIALIZAÇÃO DA APLICAÇÃO
// ==============================================================================
document.addEventListener("DOMContentLoaded", () => {
    buscarEstufas();
    verificarAlertasGlobais();
    setInterval(verificarAlertasGlobais, 60000);
});

function buscarEstufas() {
    fetch('/api/estufas')
        .then(response => response.json())
        .then(dados => {
            dadosGlobais = dados;
            calcularPainelGeral();
            renderizarEstufas();
        })
        .catch(erro => console.error("Erro ao buscar estufas:", erro));
}

function calcularPainelGeral() {
    let totalEstufas = Object.keys(dadosGlobais).length;
    let totalCaixas = 0;
    let somaTempIdeal = 0;
    let somaUmidIdeal = 0;

    for (const estufa in dadosGlobais) {
        dadosGlobais[estufa].forEach(caixa => {
            totalCaixas++;
            const perfil = PERFIS_CULTURAS[caixa.cultura] || PERFIS_CULTURAS["tomate"];
            somaTempIdeal += (perfil.min_temp + perfil.max_temp) / 2;
            somaUmidIdeal += (perfil.min_umid + perfil.max_umid) / 2;
        });
    }

    document.getElementById('kpi-estufas').innerText = String(totalEstufas).padStart(2, '0');
    document.getElementById('kpi-caixas').innerText = String(totalCaixas).padStart(2, '0');
    document.getElementById('kpi-temp').innerText = totalCaixas > 0 ? `${(somaTempIdeal / totalCaixas).toFixed(1)} °C` : '-';
    document.getElementById('kpi-umid').innerText = totalCaixas > 0 ? `${(somaUmidIdeal / totalCaixas).toFixed(1)} %` : '-';
}

function renderizarEstufas() {
    const container = document.getElementById('estufas-container');
    container.innerHTML = ''; 

    for (const idEstufa in dadosGlobais) {
        const div = document.createElement('div');
        div.className = 'card';
        div.innerHTML = `<h3>Estufa ${idEstufa}</h3>`;
        div.onclick = () => abrirEstufa(idEstufa);
        container.appendChild(div);
    }
}

// ==============================================================================
// 2. NAVEGAÇÃO DE FLUXO (SPA)
// ==============================================================================
function abrirEstufa(idEstufa) {
    estufaAtual = idEstufa;
    
    document.getElementById('painel-geral-section').classList.add('hidden');
    document.getElementById('estufas-section').classList.add('hidden');
    document.getElementById('caixas-section').classList.remove('hidden');
    document.getElementById('btn-voltar').classList.remove('hidden');
    document.getElementById('titulo-caixas').innerText = `Caixas da Estufa ${idEstufa}`;
    
    const container = document.getElementById('caixas-container');
    container.innerHTML = ''; 
    
    const caixas = dadosGlobais[idEstufa];
    caixas.forEach(caixa => {
        const div = document.createElement('div');
        div.className = 'card';
        const perfil = PERFIS_CULTURAS[caixa.cultura] || PERFIS_CULTURAS["tomate"];
        
        div.innerHTML = `
            <img src="${perfil.imagem}" alt="${perfil.nome}" class="cultura-img">
            <h3>Caixa ${caixa.id_caixa}</h3>
            <p>Cultura: <strong>${perfil.nome}</strong></p>
            <div class="resumo-botanico">
                <span>🌡️ <strong>Temp. Ideal:</strong> ${perfil.min_temp}°C a ${perfil.max_temp}°C</span>
                <span>💧 <strong>Umid. Ideal:</strong> ${perfil.min_umid}% a ${perfil.max_umid}%</span>
            </div>
        `;
        div.onclick = () => abrirGraficos(idEstufa, caixa.id_caixa, perfil.nome, caixa.cultura);
        container.appendChild(div);
    });
}

function abrirGraficos(idEstufa, idCaixa, culturaNome, idCultura) {
    estufaAtual = idEstufa;
    caixaAtual = idCaixa;
    culturaAtual = idCultura; 

    restauraBotoesOverride();
    
    document.getElementById('caixas-section').classList.add('hidden');
    document.getElementById('graficos-section').classList.remove('hidden');
    document.getElementById('titulo-graficos').innerText = `Monitoramento: Estufa ${idEstufa} | Caixa ${idCaixa} (${culturaNome})`;
    
    carregarDadosGraficos();
    clearInterval(loopAtualizacao); 
    loopAtualizacao = setInterval(carregarDadosGraficos, 10000);
}

function voltarParaEstufas() {
    if (caixaAtual) {
        caixaAtual = null; culturaAtual = null;
        clearInterval(loopAtualizacao); 
        document.getElementById('graficos-section').classList.add('hidden');
        document.getElementById('caixas-section').classList.remove('hidden');
    } else if (estufaAtual) {
        estufaAtual = null;
        document.getElementById('caixas-section').classList.add('hidden');
        document.getElementById('btn-voltar').classList.add('hidden');
        document.getElementById('painel-geral-section').classList.remove('hidden');
        document.getElementById('estufas-section').classList.remove('hidden');
    }
}

// ==============================================================================
// 3. MOTOR DE GRÁFICOS E MÉTRICAS (SCADA)
// ==============================================================================
function carregarDadosGraficos() {
    fetch(`/api/dados/${estufaAtual}/${caixaAtual}`)
        .then(response => response.json())
        .then(dados => {
            if (dados.length === 0) return;

            const labelsTime = dados.map(d => new Date(d.timestamp.replace(' ', 'T') + 'Z').toLocaleTimeString('pt-BR'));
            const dadosTemp = dados.map(d => d.temperatura);
            const dadosUmid = dados.map(d => d.umidade);
            const dadosGot = dados.map(d => d.gotejamento === "ON" ? 1 : 0);
            const dadosClima = dados.map(d => d.clima === "ON" ? 1 : 0);

            const limites = PERFIS_CULTURAS[culturaAtual] || PERFIS_CULTURAS["tomate"];

            const chaveAtual = `${estufaAtual}-${caixaAtual}`;
            const banner = document.getElementById('banner-alerta');
            
            if (banner) {
                if (tempoEmPerigo[chaveAtual] && (Date.now() - tempoEmPerigo[chaveAtual] >= 60000)) {
                    banner.classList.remove('hidden');
                } else {
                    banner.classList.add('hidden');
                }
            }

            desenharGraficoAnalise('chart-temperatura', 'Temperatura (°C)', labelsTime, dadosTemp, 'rgba(231, 76, 60, 1)', limites.min_temp, limites.max_temp, graficoTemp, (novo) => graficoTemp = novo);
            desenharGraficoAnalise('chart-umidade', 'Umidade do Solo (%)', labelsTime, dadosUmid, 'rgba(52, 152, 219, 1)', limites.min_umid, limites.max_umid, graficoUmid, (novo) => graficoUmid = novo);
            desenharGraficoEstado('chart-gotejamento', 'Gotejamento (Atuador)', labelsTime, dadosGot, 'rgba(46, 204, 113, 1)', graficoGot, (novo) => graficoGot = novo);
            desenharGraficoEstado('chart-clima', 'Climatização (Atuador)', labelsTime, dadosClima, 'rgba(155, 89, 182, 1)', graficoClima, (novo) => graficoClima = novo);

            fetch(`/api/consumo/${estufaAtual}/${caixaAtual}`)
                .then(res => res.json())
                .then(dadosConsumo => {
                    const consumoTotal = dadosConsumo.ciclos_total * limites.taxa_got;
                    const consumoHora = dadosConsumo.ciclos_ultima_hora * limites.taxa_got;
                    document.getElementById('indicador-agua-total').innerText = `${consumoTotal.toFixed(1)} Litros`;
                    document.getElementById('indicador-agua-hora').innerText = `${consumoHora.toFixed(1)} Litros`;
                })
                .catch(err => console.error("Erro ao buscar consumo:", err));
        })
        .catch(erro => console.error("Erro ao carregar gráficos:", erro));
}

function desenharGraficoAnalise(canvasId, titulo, labels, dados, corLinha, limiteMin, limiteMax, variavelGrafico, callbackSalvar) {
    if (variavelGrafico) variavelGrafico.destroy();
    const ctx = document.getElementById(canvasId).getContext('2d');
    
    const corMin = 'rgba(52, 152, 219, 0.8)';
    const corMax = 'rgba(231, 76, 60, 0.8)';

    const novoGrafico = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                { label: titulo, data: dados, borderColor: corLinha, backgroundColor: corLinha.replace('1)', '0.1)'), borderWidth: 3, tension: 0.3, fill: true, order: 1 },
                { label: 'Min Ideal', data: Array(labels.length).fill(limiteMin), borderColor: corMin, borderWidth: 2, borderDash: [5, 5], pointRadius: 0, fill: false, order: 2 },
                { label: 'Max Ideal', data: Array(labels.length).fill(limiteMax), borderColor: corMax, borderWidth: 2, borderDash: [5, 5], pointRadius: 0, fill: false, order: 3 }
            ]
        },
        options: { responsive: true, maintainAspectRatio: false, animation: false, scales: { y: { suggestedMin: limiteMin - 5, suggestedMax: limiteMax + 5 } } }
    });
    callbackSalvar(novoGrafico);
}

function desenharGraficoEstado(canvasId, titulo, labels, dados, corLinha, variavelGrafico, callbackSalvar) {
    if (variavelGrafico) variavelGrafico.destroy();
    const ctx = document.getElementById(canvasId).getContext('2d');
    const novoGrafico = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{ label: titulo, data: dados, borderColor: corLinha, backgroundColor: corLinha.replace('1)', '0.2)'), borderWidth: 2, stepped: true, fill: true }]
        },
        options: {
            responsive: true, maintainAspectRatio: false, animation: false,
            scales: { y: { min: -0.2, max: 1.2, ticks: { callback: function(value) { if (value === 1) return 'ON'; if (value === 0) return 'OFF'; return null; } } } }
        }
    });
    callbackSalvar(novoGrafico);
}

// ==============================================================================
// 4. RADAR GLOBAL DE ALERTAS
// ==============================================================================
function verificarAlertasGlobais() {
    fetch('/api/status')
        .then(response => response.json())
        .then(dados => {
            const toastContainer = document.getElementById('toast-container');
            if (!toastContainer) return;
            
            toastContainer.innerHTML = ''; 
            
            dados.forEach(caixa => {
                const chave = `${caixa.id_estufa}-${caixa.id_caixa}`;
                const perfil = PERFIS_CULTURAS[caixa.cultura] || PERFIS_CULTURAS["tomate"];
                
                const foraDoLimite = (
                    caixa.temperatura < perfil.min_temp || 
                    caixa.temperatura > perfil.max_temp ||
                    caixa.umidade < perfil.min_umid || 
                    caixa.umidade > perfil.max_umid
                );
                
                if (foraDoLimite) {
                    if (!tempoEmPerigo[chave]) {
                        tempoEmPerigo[chave] = Date.now();
                    }
                    
                    const tempoPassado = Date.now() - tempoEmPerigo[chave];

                    if (tempoPassado >= 60000) {
                        const toast = document.createElement('div');
                        toast.className = 'toast-alerta';
                        toast.innerHTML = `
                            <strong>⚠️ ALERTA: Estufa ${caixa.id_estufa} | Caixa ${caixa.id_caixa}</strong><br>
                            ${perfil.nome} fora dos limites há mais de 1 minuto!<br>
                            <small><em>Clique para acessar o painel de operação</em></small>
                        `;
                        
                        toast.onclick = () => {
                            abrirEstufa(caixa.id_estufa); 
                            abrirGraficos(caixa.id_estufa, caixa.id_caixa, perfil.nome, caixa.cultura);
                        };
                        
                        toastContainer.appendChild(toast);
                    }
                } else {
                    delete tempoEmPerigo[chave];
                }
            });
        })
        .catch(erro => console.error("Erro no radar de alertas:", erro));
}

// ==============================================================================
// 5. CONTROLES E EXPORTAÇÃO (OVERRIDE SCADA)
// ==============================================================================
function exportarDadosCSV() {
    if (!estufaAtual || !caixaAtual) {
        alert("Erro: Nenhuma estufa ou caixa selecionada para exportação.");
        return;
    }
    window.location.href = `/api/exportar/${estufaAtual}/${caixaAtual}`;
}

function enviarComando(atuador, estado) {
    if (!estufaAtual || !caixaAtual) return;

    estadoBotoesManual[`${estufaAtual}-${caixaAtual}-${atuador}`] = estado;

    const grupo = document.getElementById(`grupo-${atuador}`);
    const botoes = grupo.getElementsByTagName('button');
    
    for(let btn of botoes) {
        btn.classList.remove('ativo');
        if(btn.innerText === estado) {
            btn.classList.add('ativo');
        }
    }

    fetch('/api/comando', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            estufa: estufaAtual,
            caixa: caixaAtual,
            atuador: atuador,
            estado: estado
        })
    })
    .then(res => res.json())
    .then(dados => console.log("Ordem do Operador:", dados.mensagem))
    .catch(err => console.error("Falha ao enviar ordem MQTT:", err));
}

function restauraBotoesOverride() {
    ['gotejamento', 'clima'].forEach(atuador => {
        const grupo = document.getElementById(`grupo-${atuador}`);
        if(grupo) {
            const botoes = grupo.getElementsByTagName('button');
            const estadoSalvo = estadoBotoesManual[`${estufaAtual}-${caixaAtual}-${atuador}`] || 'AUTO';
            
            botoes[0].classList.remove('ativo'); // AUTO
            botoes[1].classList.remove('ativo'); // ON
            botoes[2].classList.remove('ativo'); // OFF
            
            if (estadoSalvo === 'AUTO') botoes[0].classList.add('ativo');
            else if (estadoSalvo === 'ON') botoes[1].classList.add('ativo');
            else if (estadoSalvo === 'OFF') botoes[2].classList.add('ativo');
        }
    });
}
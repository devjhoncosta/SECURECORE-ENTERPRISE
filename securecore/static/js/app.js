// Seleção de elementos //
const selecionar = (id) => document.getElementById(id);

const mensagem = selecionar("mensagem");
const resultado = selecionar("resultado");

let ultimoRegistro = null;
let modoAtual = "cifrar";
let tempoNotificacao = null;


// Navegação entre as seções //
function abrirSecao(nome) {
    document.querySelectorAll(".secao").forEach(secao => {
        secao.hidden = secao.id !== `sec-${nome}`;
        secao.classList.toggle("ativa", !secao.hidden);
    });

    document.querySelectorAll(".menu-item").forEach(botao => {
        botao.classList.toggle(
            "ativo",
            botao.dataset.secao === nome
        );
    });

    window.scrollTo(0, 0);
}


// Eventos do menu lateral //
document.querySelectorAll(".menu-item").forEach(botao => {
    botao.addEventListener("click", () => {
        abrirSecao(botao.dataset.secao);
    });
});


// Comunicação com a API //
async function requisicao(url, metodo = "GET", dados = null) {
    const opcoes = {
        method: metodo
    };

    if (dados instanceof FormData) {
        opcoes.body = dados;

    } else if (dados !== null) {
        opcoes.headers = {
            "Content-Type": "application/json"
        };

        opcoes.body = JSON.stringify(dados);
    }

    const resposta = await fetch(url, opcoes);
    const retorno = await resposta.json();

    if (!resposta.ok) {
        throw new Error(
            retorno.erro || "Erro na comunicação com o servidor."
        );
    }

    return retorno;
}


// Notificações do sistema //
function notificar(texto, erro = false) {
    const notificacao = selecionar("notificacao");

    clearTimeout(tempoNotificacao);

    notificacao.textContent = texto;
    notificacao.classList.toggle("erro", erro);
    notificacao.hidden = false;

    tempoNotificacao = setTimeout(() => {
        notificacao.hidden = true;
    }, 4000);
}


// Contador de caracteres //
function atualizarContador() {
    const quantidade = Array.from(mensagem.value).length;

    selecionar("contador-caracteres").textContent = quantidade;

    document.querySelector(".contador").classList.toggle(
        "limite",
        quantidade > 100 && modoAtual === "cifrar"
    );
}

mensagem.addEventListener("input", atualizarContador);


// Limpeza da mensagem //
selecionar("btn-limpar").addEventListener("click", () => {
    mensagem.value = "";
    atualizarContador();
    mensagem.focus();
});


// Colar mensagem //
selecionar("btn-colar").addEventListener("click", async () => {
    try {
        mensagem.value = await navigator.clipboard.readText();
        atualizarContador();

    } catch {
        notificar("Não foi possível acessar a área de transferência.", true);
    }
});

// Processamento de mensagens
async function processarMensagem(modo) {
    modoAtual = modo;
    atualizarContador();

    const texto = mensagem.value;
    const filial = selecionar("filial").value;

    if (!texto.trim()) {
        notificar("Digite uma mensagem.", true);
        return;
    }

    if (modo === "cifrar" && Array.from(texto).length > 100) {
        notificar("A mensagem deve ter até 100 caracteres.", true);
        return;
    }

    const dados = {
        texto: texto,
        modo: modo,
        filial: filial
    };

    selecionar("btn-cifrar").disabled = true;
    selecionar("btn-decifrar").disabled = true;

    try {
        const registro = await requisicao(
            "/api/processar",
            "POST",
            dados
        );

        ultimoRegistro = registro;

        resultado.value = registro.resultado;

        selecionar("info-operacao").textContent =
            `${registro.modo === "cifrar" ? "Cifragem" : "Decifragem"} | ` +
            `${registro.filial} | ${registro.data_hora}`;

        notificar("Mensagem processada com sucesso.");

        await atualizarIndicadores();

    } catch (erro) {
        notificar(erro.message, true);

    } finally {
        selecionar("btn-cifrar").disabled = false;
        selecionar("btn-decifrar").disabled = false;
    }
}


// Eventos de criptografia //
selecionar("btn-cifrar").addEventListener("click", () => {
    processarMensagem("cifrar");
});

selecionar("btn-decifrar").addEventListener("click", () => {
    processarMensagem("decifrar");
});


// Atualização dos indicadores // 
async function atualizarIndicadores() {
    try {
        const [historico, fila, filiais] = await Promise.all([
            requisicao("/api/historico"),
            requisicao("/api/fila"),
            requisicao("/api/filiais")
        ]);

        selecionar("total-operacoes").textContent = historico.length;
        selecionar("total-fila").textContent = fila.length;
        selecionar("total-filiais").textContent = filiais.length;

    } catch (erro) {
        notificar(erro.message, true);
    }
}


// Carregamento inicial //
atualizarIndicadores();

// Importação de arquivos //
selecionar("btn-importar").addEventListener("click", () => {
    selecionar("arquivo").click();
});

selecionar("arquivo").addEventListener("change", async () => {
    const campo = selecionar("arquivo");
    const arquivo = campo.files[0];

    if (!arquivo) return;

    const dados = new FormData();
    dados.append("arquivo", arquivo);

    try {
        const retorno = await requisicao(
            "/api/importar",
            "POST",
            dados
        );

        mensagem.value = retorno.texto;
        modoAtual = "decifrar";

        atualizarContador();

        notificar("Arquivo importado com sucesso.");

    } catch (erro) {
        notificar(erro.message, true);

    } finally {
        campo.value = "";
    }
});


// Cópia do resultado //
selecionar("btn-copiar").addEventListener("click", async () => {
    if (!resultado.value) {
        notificar("Nenhum resultado disponível.", true);
        return;
    }

    try {
        await navigator.clipboard.writeText(resultado.value);

        notificar("Resultado copiado com sucesso.");

    } catch {
        notificar("Não foi possível copiar o resultado.", true);
    }
});


// Exportação de arquivos //
function exportarResultado(formato) {
    if (!ultimoRegistro) {
        notificar("Realize uma operação primeiro.", true);
        return;
    }

    const id = ultimoRegistro.id;

    window.location.href =
        `/api/historico/${id}/exportar?formato=${formato}`;
}

selecionar("btn-exportar-txt").addEventListener("click", () => {
    exportarResultado("txt");
});

selecionar("btn-exportar-bat").addEventListener("click", () => {
    exportarResultado("bat");
});


// Compartilhamento por WhatsApp //
selecionar("btn-whatsapp").addEventListener("click", () => {
    if (!resultado.value) {
        notificar("Nenhum resultado disponível.", true);
        return;
    }

    const texto = encodeURIComponent(resultado.value);

    window.open(
        `https://wa.me/?text=${texto}`,
        "_blank",
        "noopener,noreferrer"
    );
});


// Compartilhamento por e-mail //
selecionar("btn-email").addEventListener("click", () => {
    if (!resultado.value) {
        notificar("Nenhum resultado disponível.", true);
        return;
    }

    const assunto = encodeURIComponent("SecureCore Enterprise");
    const texto = encodeURIComponent(resultado.value);

    window.location.href =
        `mailto:?subject=${assunto}&body=${texto}`;
});

// Carregamento das filiais //
async function carregarFiliais() {
    try {
        const filiais = await requisicao("/api/filiais");

        const tabela = selecionar("tabela-filiais");
        const campo = selecionar("filial");
        const filialSelecionada = campo.value;

        tabela.replaceChildren();
        campo.replaceChildren();

        filiais.forEach(filial => {
            const opcao = document.createElement("option");

            opcao.value = filial.codigo;
            opcao.textContent = filial.nome;

            campo.appendChild(opcao);

            const linha = tabela.insertRow();

            linha.insertCell().textContent = filial.codigo;
            linha.insertCell().textContent = filial.nome;
            linha.insertCell().textContent = filial.seed;

            const acoes = linha.insertCell();

            const editar = document.createElement("button");
            editar.textContent = "Editar";

            editar.addEventListener("click", () => {
                selecionar("codigo-filial").value = filial.codigo;
                selecionar("nome-filial").value = filial.nome;
                selecionar("seed-filial").value = filial.seed;

                selecionar("form-filial").scrollIntoView({
                    behavior: "smooth"
                });
            });

            acoes.appendChild(editar);

            const remover = document.createElement("button");

            remover.textContent = "Remover";
            remover.className = "btn-perigo";
            remover.disabled = filial.codigo === "MATRIZ";

            remover.addEventListener("click", () => {
                removerFilial(filial.codigo);
            });

            acoes.appendChild(remover);
        });

        if (filiais.some(f => f.codigo === filialSelecionada)) {
            campo.value = filialSelecionada;
        } else {
            campo.value = "MATRIZ";
        }

        selecionar("total-filiais").textContent = filiais.length;

        await carregarHash();

    } catch (erro) {
        notificar(erro.message, true);
    }
}


// Cadastro e atualização de filiais //
selecionar("form-filial").addEventListener("submit", async evento => {
    evento.preventDefault();

    const dados = {
        codigo: selecionar("codigo-filial").value.trim().toUpperCase(),
        nome: selecionar("nome-filial").value.trim(),
        seed: Number(selecionar("seed-filial").value)
    };

    try {
        await requisicao("/api/filiais", "POST", dados);

        evento.target.reset();

        notificar("Filial salva com sucesso.");

        await carregarFiliais();

    } catch (erro) {
        notificar(erro.message, true);
    }
});


// Remoção de filiais //
async function removerFilial(codigo) {
    if (!confirm(`Deseja remover a filial ${codigo}?`)) {
        return;
    }

    try {
        await requisicao(
            `/api/filiais/${encodeURIComponent(codigo)}`,
            "DELETE"
        );

        notificar("Filial removida com sucesso.");

        await carregarFiliais();

    } catch (erro) {
        notificar(erro.message, true);
    }
}


// Visualização da tabela hash //
async function carregarHash() {
    const dados = await requisicao("/api/filiais/hash");

    const container = selecionar("visualizacao-hash");

    container.replaceChildren();

    selecionar("info-hash").textContent =
        `Capacidade: ${dados.capacidade} | ` +
        `Ocupados: ${dados.quantidade} | ` +
        `Fator de carga: ${(dados.fator_carga * 100).toFixed(2)}%`;

    dados.posicoes.forEach(posicao => {
        const card = document.createElement("div");

        card.className = `posicao-hash ${posicao.estado}`;

        const indice = document.createElement("strong");
        indice.textContent = posicao.indice;

        const estado = document.createElement("p");
        estado.textContent = posicao.estado;

        const codigo = document.createElement("span");

        codigo.textContent = posicao.filial
            ? posicao.filial.codigo
            : "";

        card.append(indice, estado, codigo);

        container.appendChild(card);
    });
}


// Carregamento inicial das filiais //
carregarFiliais();


// Adiciona uma mensagem à fila //
selecionar("btn-adicionar-fila").addEventListener("click", async () => {
    const texto = mensagem.value;

    if (!texto.length) {
        notificar("Digite uma mensagem.", true);
        return;
    }

    const modo = confirm(
        "Deseja cifrar a mensagem?\nOK: Cifrar\nCancelar: Decifrar"
    ) ? "cifrar" : "decifrar";

    const dados = {
        texto: texto,
        modo: modo,
        filial: selecionar("filial").value,
        prioridade: Number(selecionar("prioridade").value)
    };

    try {
        await requisicao("/api/fila", "POST", dados);

        notificar("Mensagem adicionada à fila.");

        await carregarFila();
        await atualizarIndicadores();

    } catch (erro) {
        notificar(erro.message, true);
    }
});


// Carregamento da fila //
async function carregarFila() {
    try {
        const fila = await requisicao("/api/fila");

        const tabela = selecionar("tabela-fila");
        const container = selecionar("visualizacao-heap");

        tabela.replaceChildren();
        container.replaceChildren();

        if (fila.length === 0) {
            const linha = tabela.insertRow();
            const celula = linha.insertCell();

            celula.colSpan = 5;
            celula.textContent = "Nenhuma mensagem pendente.";

            container.textContent = "Heap vazio.";

            return;
        }

        fila.forEach((elemento, indice) => {
            const dados = elemento.dados;

            const linha = tabela.insertRow();

            linha.insertCell().textContent = indice;
            linha.insertCell().textContent = dados.texto;
            linha.insertCell().textContent = dados.filial;
            linha.insertCell().textContent = dados.modo;
            linha.insertCell().textContent = elemento.prioridade;

            const card = document.createElement("div");
            card.className = "posicao-heap";

            const posicao = document.createElement("span");
            posicao.textContent = `Índice ${indice}`;

            const prioridade = document.createElement("strong");
            prioridade.textContent = elemento.prioridade;

            const filial = document.createElement("p");
            filial.textContent = dados.filial;

            card.append(posicao, prioridade, filial);

            container.appendChild(card);
        });

    } catch (erro) {
        notificar(erro.message, true);
    }
}


// Processamento das mensagens da fila //
async function processarFila(todas = false) {
    selecionar("btn-processar-proxima").disabled = true;
    selecionar("btn-processar-todas").disabled = true;

    try {
        const url = todas
            ? "/api/fila/processar?todos=1"
            : "/api/fila/processar";

        await requisicao(url, "POST");

        notificar("Processamento da fila concluído.");

        await carregarFila();
        await atualizarIndicadores();

    } catch (erro) {
        notificar(erro.message, true);

    } finally {
        selecionar("btn-processar-proxima").disabled = false;
        selecionar("btn-processar-todas").disabled = false;
    }
}


// Eventos de processamento //
selecionar("btn-processar-proxima").addEventListener("click", () => {
    processarFila();
});

selecionar("btn-processar-todas").addEventListener("click", () => {
    processarFila(true);
});


// Carregamento inicial da fila //
carregarFila();

// Carregamento do histórico //
async function carregarHistorico(filtrar = false) {
    try {
        let url = "/api/historico";

        if (filtrar) {
            const inicio = selecionar("historico-inicio").value;
            const fim = selecionar("historico-fim").value;

            const parametros = new URLSearchParams();

            if (inicio) parametros.set("de", inicio);
            if (fim) parametros.set("ate", fim);

            url += `?${parametros.toString()}`;
        }

        const historico = await requisicao(url);
        const tabela = selecionar("tabela-historico");

        tabela.replaceChildren();

        if (historico.length === 0) {
            const linha = tabela.insertRow();
            const celula = linha.insertCell();

            celula.colSpan = 7;
            celula.textContent = "Nenhum registro encontrado.";

            return;
        }

        historico.forEach(registro => {
            const linha = tabela.insertRow();

            linha.insertCell().textContent = registro.id;
            linha.insertCell().textContent = registro.data_hora;
            linha.insertCell().textContent = registro.filial;
            linha.insertCell().textContent = registro.modo;
            linha.insertCell().textContent = registro.texto;
            linha.insertCell().textContent = registro.resultado;

            const acoes = linha.insertCell();

            const visualizar = document.createElement("button");
            visualizar.textContent = "Visualizar";

            visualizar.addEventListener("click", () => {
                visualizarRegistro(registro.id);
            });

            acoes.appendChild(visualizar);

            ["txt", "bat"].forEach(formato => {
                const botao = document.createElement("button");

                botao.textContent = formato.toUpperCase();

                botao.addEventListener("click", () => {
                    window.location.href =
                        `/api/historico/${registro.id}/exportar?formato=${formato}`;
                });

                acoes.appendChild(botao);
            });
        });

    } catch (erro) {
        notificar(erro.message, true);
    }
}


// Visualização de um registro //
async function visualizarRegistro(id) {
    try {
        const registro = await requisicao(`/api/historico/${id}`);

        ultimoRegistro = registro;
        modoAtual = registro.modo;

        mensagem.value = registro.texto;
        resultado.value = registro.resultado;

        selecionar("info-operacao").textContent =
            `${registro.modo === "cifrar" ? "Cifragem" : "Decifragem"} | ` +
            `${registro.filial} | ${registro.data_hora}`;

        atualizarContador();

        abrirSecao("criptografia");

        notificar(`Registro ${id} carregado com sucesso.`);

    } catch (erro) {
        notificar(erro.message, true);
    }
}


// Filtro do histórico //
selecionar("btn-filtrar-historico").addEventListener("click", () => {
    carregarHistorico(true);
});


// Limpeza do filtro //
selecionar("btn-limpar-filtro").addEventListener("click", () => {
    selecionar("historico-inicio").value = "";
    selecionar("historico-fim").value = "";

    carregarHistorico();
});


// Atualização ao acessar o histórico //
document.querySelectorAll(".menu-item").forEach(botao => {
    if (botao.dataset.secao === "historico") {
        botao.addEventListener("click", () => {
            carregarHistorico();
        });
    }
});


// Carregamento inicial do histórico //
carregarHistorico();

// Estado da simulação //
let simulacao = null;
let etapaAtual = 0;
let intervaloSimulacao = null;


// Inicia uma simulação //
selecionar("btn-simular").addEventListener("click", async () => {
    const texto = mensagem.value;

    if (!texto.length) {
        notificar("Digite uma mensagem.", true);
        return;
    }

    const modo = confirm(
        "Deseja simular a cifragem?\nOK: Cifrar\nCancelar: Decifrar"
    ) ? "cifrar" : "decifrar";

    const dados = {
        texto: texto,
        modo: modo,
        filial: selecionar("filial").value
    };

    pausarSimulacao();

    try {
        simulacao = await requisicao(
            "/api/simular",
            "POST",
            dados
        );

        etapaAtual = 0;

        abrirSecao("simulacao");

        renderizarEtapa();

        notificar("Simulação iniciada.");

    } catch (erro) {
        notificar(erro.message, true);
    }
});


// Renderização da etapa atual //
function renderizarEtapa() {
    if (!simulacao) return;

    const etapas = simulacao.etapas;
    const etapa = etapas[etapaAtual];

    selecionar("contador-etapas").textContent =
        `Etapa ${etapaAtual + 1} de ${etapas.length}`;

    renderizarCaracteres();
    renderizarDetalhes(etapa);
    renderizarPercursos(etapa);
    renderizarRotacoes(etapa);
    renderizarArvore(etapa);

    selecionar("btn-anterior").disabled =
        etapaAtual === 0;

    selecionar("btn-proximo").disabled =
        etapaAtual === etapas.length - 1;
}


// Caracteres da mensagem //
function renderizarCaracteres() {
    const container = selecionar("caracteres-simulacao");

    container.replaceChildren();

    simulacao.etapas.forEach((etapa, indice) => {
        const elemento = document.createElement("span");

        elemento.className = "caractere";

        elemento.textContent = etapa.caractere === " "
            ? "␣"
            : etapa.caractere;

        if (indice < etapaAtual) {
            elemento.classList.add("processado");
        }

        if (indice === etapaAtual) {
            elemento.classList.add("atual");
        }

        container.appendChild(elemento);
    });
}


// Detalhes matemáticos //
function renderizarDetalhes(etapa) {
    const container = selecionar("detalhes-simulacao");

    container.replaceChildren();

    const detalhes = [
        ["Operação", simulacao.modo],
        ["Seed", simulacao.seed],
        ["Caractere", etapa.caractere],
        ["Chave inserida", etapa.chave],
        ["Código original", etapa.codigo_original],
        ["K_pre", etapa.k_pre],
        ["K_pos", etapa.k_pos],
        ["Deslocamento", etapa.deslocamento],
        ["Código resultante", etapa.codigo_resultante],
        ["Caractere resultante", etapa.caractere_resultante],
        ["Altura da AVL", etapa.altura]
    ];

    detalhes.forEach(([nome, valor]) => {
        const linha = document.createElement("p");

        const titulo = document.createElement("strong");
        titulo.textContent = `${nome}: `;

        linha.append(titulo, String(valor));

        container.appendChild(linha);
    });

    const calculo = document.createElement("p");

    calculo.textContent =
        `(${etapa.k_pre} + ${etapa.k_pos}) % 256 = ` +
        etapa.deslocamento;

    container.appendChild(calculo);
}


// Percursos da AVL //
function renderizarPercursos(etapa) {
    selecionar("percurso-em-ordem").textContent =
        etapa.em_ordem.join(" → ");

    selecionar("percurso-pre-ordem").textContent =
        etapa.pre_ordem.join(" → ");

    selecionar("percurso-pos-ordem").textContent =
        etapa.pos_ordem.join(" → ");
}


// Rotações da AVL //
function renderizarRotacoes(etapa) {
    const container = selecionar("rotacoes-avl");

    container.replaceChildren();

    if (etapa.rotacoes.length === 0) {
        container.textContent = "Nenhuma rotação nesta etapa.";
        return;
    }

    etapa.rotacoes.forEach(rotacao => {
        const linha = document.createElement("p");

        linha.textContent =
            `${rotacao.tipo} | Nó: ${rotacao.no} | ` +
            `Nova raiz: ${rotacao.nova_raiz}`;

        container.appendChild(linha);
    });
}


// Avança uma etapa //
function avancarEtapa() {
    if (!simulacao) return;

    if (etapaAtual < simulacao.etapas.length - 1) {
        etapaAtual++;
        renderizarEtapa();
    }

    if (etapaAtual === simulacao.etapas.length - 1) {
        pausarSimulacao();
    }
}


// Retorna uma etapa //
function voltarEtapa() {
    if (!simulacao) return;

    pausarSimulacao();

    if (etapaAtual > 0) {
        etapaAtual--;
        renderizarEtapa();
    }
}


// Reprodução automática //
function iniciarAutomatico() {
    if (!simulacao) return;

    pausarSimulacao();

    if (etapaAtual === simulacao.etapas.length - 1) {
        etapaAtual = 0;
        renderizarEtapa();
    }

    intervaloSimulacao = setInterval(
        avancarEtapa,
        700
    );
}


// Pausa a reprodução //
function pausarSimulacao() {
    clearInterval(intervaloSimulacao);
    intervaloSimulacao = null;
}


// Reinicia a simulação //
function reiniciarSimulacao() {
    if (!simulacao) return;

    pausarSimulacao();

    etapaAtual = 0;

    renderizarEtapa();
}


// Eventos dos controles //
selecionar("btn-proximo").addEventListener(
    "click", avancarEtapa
);

selecionar("btn-anterior").addEventListener(
    "click", voltarEtapa
);

selecionar("btn-automatico").addEventListener(
    "click", iniciarAutomatico
);

selecionar("btn-pausar").addEventListener(
    "click", pausarSimulacao
);

selecionar("btn-reiniciar").addEventListener(
    "click", reiniciarSimulacao
);

// Criação de elementos SVG //
function criarElementoSVG(tipo, atributos = {}) {
    const elemento = document.createElementNS(
        "http://www.w3.org/2000/svg",
        tipo
    );

    Object.entries(atributos).forEach(([nome, valor]) => {
        elemento.setAttribute(nome, valor);
    });

    return elemento;
}


// Desenho da árvore AVL //
function renderizarArvore(etapa) {
    const container = selecionar("container-arvore");

    container.replaceChildren();

    if (!etapa.arvore) return;

    const nos = [];
    const conexoes = [];

    let indice = 0;

    // Calcula as posições dos nós //
    function posicionar(no, nivel = 0) {
        if (!no) return null;

        const esquerda = posicionar(
            no.esquerda,
            nivel + 1
        );

        const atual = {
            chave: no.chave,
            altura: no.altura,
            x: 50 + indice * 85,
            y: 50 + nivel * 95
        };

        indice++;

        nos.push(atual);

        const direita = posicionar(
            no.direita,
            nivel + 1
        );

        if (esquerda) {
            conexoes.push({
                origem: atual,
                destino: esquerda
            });
        }

        if (direita) {
            conexoes.push({
                origem: atual,
                destino: direita
            });
        }

        return atual;
    }

    posicionar(etapa.arvore);

    const largura = Math.max(400, indice * 85 + 30);

    const altura = Math.max(
        300,
        ...nos.map(no => no.y + 60)
    );

    const svg = criarElementoSVG("svg", {
        id: "svg-avl",
        viewBox: `0 0 ${largura} ${altura}`,
        width: "100%",
        height: "100%",
        preserveAspectRatio: "xMidYMid meet"
    });

    const grupo = criarElementoSVG("g", {
        id: "grupo-avl"
    });

    // Desenha as conexões //
    conexoes.forEach(conexao => {
        const linha = criarElementoSVG("line", {
            x1: conexao.origem.x,
            y1: conexao.origem.y,
            x2: conexao.destino.x,
            y2: conexao.destino.y,
            class: "conexao-avl"
        });

        grupo.appendChild(linha);
    });

    // Desenha os nós //
    nos.forEach(no => {
        const atual = no.chave === etapa.chave;
        const raiz = no.chave === etapa.arvore.chave;

        const dados = simulacao.etapas.find(
            item => item.chave === no.chave
        );

        const circulo = criarElementoSVG("circle", {
            cx: no.x,
            cy: no.y,
            r: 30,
            class: atual
                ? "no-avl no-atual"
                : "no-avl no-processado"
        });

        if (raiz) {
            circulo.classList.add("no-raiz");
        }

        const caractere = criarElementoSVG("text", {
            x: no.x,
            y: no.y - 3,
            class: atual
                ? "texto-no texto-no-atual"
                : "texto-no"
        });

        caractere.textContent = dados
            ? dados.caractere === " "
                ? "␣"
                : dados.caractere
            : "";

        const chave = criarElementoSVG("text", {
            x: no.x,
            y: no.y + 15,
            class: atual
                ? "chave-no texto-no-atual"
                : "chave-no"
        });

        chave.textContent = no.chave;

        grupo.append(circulo, caractere, chave);
    });

    svg.appendChild(grupo);
    container.appendChild(svg);
    atualizarVisualizacaoAVL();
}

// Controle da visualização da AVL //
let zoomAVL = 1;
let deslocamentoX = 0;
let deslocamentoY = 0;

// Atualiza a posição e o zoom //
function atualizarVisualizacaoAVL() {
    const grupo = selecionar("grupo-avl");

    if (!grupo) return;

    grupo.setAttribute(
        "transform",
        `translate(${deslocamentoX}, ${deslocamentoY}) scale(${zoomAVL})`
    );
}

// Aumenta o zoom //
selecionar("btn-zoom-mais").addEventListener("click", () => {
    zoomAVL = Math.min(zoomAVL + 0.2, 3);
    atualizarVisualizacaoAVL();
});

// Diminui o zoom //
selecionar("btn-zoom-menos").addEventListener("click", () => {
    zoomAVL = Math.max(zoomAVL - 0.2, 0.4);
    atualizarVisualizacaoAVL();
});

// Centraliza a árvore //
selecionar("btn-centralizar").addEventListener("click", () => {
    zoomAVL = 1;
    deslocamentoX = 0;
    deslocamentoY = 0;

    atualizarVisualizacaoAVL();
});

// Movimentação da árvore com o mouse //
const containerAVL = selecionar("container-arvore");

let arrastandoAVL = false;
let inicioX = 0;
let inicioY = 0;

containerAVL.addEventListener("pointerdown", evento => {
    if (evento.button !== 0) return;

    const svg = selecionar("svg-avl");

    if (!svg) return;

    arrastandoAVL = true;

    inicioX = evento.clientX;
    inicioY = evento.clientY;

    containerAVL.setPointerCapture(evento.pointerId);
    containerAVL.classList.add("arrastando");
});

containerAVL.addEventListener("pointermove", evento => {
    if (!arrastandoAVL) return;

    const svg = selecionar("svg-avl");

    if (!svg) return;

    const matriz = svg.getScreenCTM();

    if (!matriz) return;

    deslocamentoX += (evento.clientX - inicioX) / matriz.a;
    deslocamentoY += (evento.clientY - inicioY) / matriz.d;

    inicioX = evento.clientX;
    inicioY = evento.clientY;

    atualizarVisualizacaoAVL();
});

function pararArrasteAVL() {
    arrastandoAVL = false;
    containerAVL.classList.remove("arrastando");
}

containerAVL.addEventListener("pointerup", pararArrasteAVL);
containerAVL.addEventListener("pointercancel", pararArrasteAVL);
containerAVL.addEventListener("lostpointercapture", pararArrasteAVL);
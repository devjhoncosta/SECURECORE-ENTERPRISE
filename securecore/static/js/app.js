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
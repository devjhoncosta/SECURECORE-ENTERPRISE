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
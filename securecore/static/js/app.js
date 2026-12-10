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
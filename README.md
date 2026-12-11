# SecureCore Enterprise

O SecureCore Enterprise é um sistema web que criei para cifrar e decifrar mensagens trocadas entre as filiais de uma empresa. Cada filial tem uma seed própria, e é ela que define as chaves de criptografia. O ponto central do trabalho é que essas chaves saem de uma Árvore AVL, e o sistema mostra isso passo a passo: dá para acompanhar cada inserção, cada rotação e cada cálculo na tela.

Todas as estruturas de dados foram implementadas por mim em Python, sem usar bibliotecas prontas de árvores ou heaps.

## Informações acadêmicas

- Aluno: Jhonata Costa Ramos
- Curso: Engenharia de Software
- Disciplina: Estrutura de Dados Avançados
- Professor: Márcio Alexandre Dias Garrido
- Instituição: Universidade de Vassouras, campus Maricá

## Tecnologias

Python 3.11 e Flask 3 no servidor. HTML, CSS e JavaScript puro na interface, com SVG para desenhar a árvore. Pytest para os testes e Git com GitHub para o controle de versão.

## O que o sistema faz

- Cifra e decifra mensagens usando a seed da filial escolhida.
- Simula a criptografia passo a passo, mostrando a construção da AVL, as rotações e os cálculos. A simulação pode rodar sozinha, e a árvore aceita zoom e movimentação.
- Cadastra, consulta, atualiza e remove filiais.
- Mantém uma fila de mensagens com prioridade de 1 a 5.
- Guarda um histórico de operações, com filtro por ID ou por intervalo.
- Importa e exporta arquivos TXT e BAT.
- Compartilha o resultado por WhatsApp e por e-mail.

## Como executar

Clone o repositório e entre na pasta:

```bash
git clone https://github.com/devjhoncosta/SECURECORE-ENTERPRISE.git
cd SECURECORE-ENTERPRISE
```

Crie e ative o ambiente virtual. No Windows, pelo CMD:

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

Instale as dependências e inicie o servidor:

```bash
pip install -r requirements.txt
python run.py
```

Depois é só abrir http://127.0.0.1:5000 no navegador.

## Organização do projeto

```text
SECURECORE-ENTERPRISE/
├── securecore/
│   ├── estruturas/
│   │   ├── __init__.py
│   │   ├── avl.py
│   │   ├── rubro_negra.py
│   │   ├── heap.py
│   │   └── hash_aberto.py
│   ├── static/
│   │   ├── css/style.css
│   │   └── js/app.js
│   ├── templates/
│   │   ├── base.html
│   │   └── index.html
│   ├── __init__.py
│   ├── crypto.py
│   ├── files.py
│   ├── routes.py
│   └── services.py
├── tests/
├── .gitignore
├── requirements.txt
├── README.md
└── run.py
```

As estruturas ficam isoladas na pasta `estruturas`, a criptografia em `crypto.py`, as regras de negócio em `services.py` e as rotas em `routes.py`. Assim, mexer em uma parte quase nunca obriga a mexer nas outras.

## Estruturas de dados

Usei quatro estruturas, cada uma para o problema em que ela se encaixa melhor.

### Árvore AVL

Gera as chaves da cifragem. Escolhi a AVL porque o resultado dos percursos depende do formato da árvore, e a AVL mantém esse formato previsível, com altura sempre logarítmica. As rotações LL, RR, LR e RL cuidam do equilíbrio a cada inserção. Também implementei busca, os três percursos (em ordem, pré-ordem e pós-ordem), consulta de altura e uma validação do balanceamento.

| Operação | Complexidade |
|---|---|
| Inserção | O(log n) |
| Busca | O(log n) |
| Rotação | O(1) |
| Consulta de altura | O(1) |
| Percursos | O(n) |
| Validação | O(n) |

### Árvore Rubro-Negra

Guarda o histórico de operações, usando o ID de cada registro como chave. Preferi uma árvore balanceada ao invés de uma lista porque o histórico só cresce, e assim a busca por ID e a consulta por intervalo continuam rápidas. O balanceamento vem de rotações e da recoloração dos nós. Na tabela, k é a quantidade de registros devolvidos pelo intervalo.

| Operação | Complexidade |
|---|---|
| Inserção | O(log n) |
| Busca por ID | O(log n) |
| Listagem em ordem | O(n) |
| Consulta por intervalo | O(log n + k) |
| Validação das propriedades | O(n) |

### Heap binário mínimo

Organiza a fila de mensagens. A prioridade 1 é a mais urgente e a 5 é a menos urgente. Quando duas mensagens têm a mesma prioridade, sai primeiro a que chegou antes (FIFO). Com o heap, olhar a próxima mensagem custa O(1) e retirá-la custa O(log n).

| Operação | Complexidade |
|---|---|
| Inserção | O(log n) |
| Consulta do topo | O(1) |
| Remoção do topo | O(log n) |
| Heapify | O(n) |
| Validação | O(n) |

### Tabela hash

Guarda as filiais e as respectivas seeds. Usa endereçamento aberto com sondagem linear, uma função de dispersão própria e marcadores de remoção (tombstones), para que apagar uma filial não quebre a busca das que vieram depois dela. Quando o fator de carga passa de 0,7 em uma nova inserção, a tabela é redimensionada.

| Operação | Caso médio | Pior caso |
|---|---|---|
| Inserção | O(1) amortizado | O(n) |
| Busca | O(1) | O(n) |
| Remoção | O(1) | O(n) |
| Redimensionamento | O(n) esperado | O(n²) |

Essas complexidades valem para códigos de filial curtos e chaves bem distribuídas. No pior caso, a sondagem pode percorrer a tabela inteira.

## Como a criptografia funciona

Para cada posição `i` da mensagem (começando em 0), gero uma chave a partir da seed da filial:

    chave = (i * 31 + seed) % 10007

Essas chaves entram na AVL. Depois da construção, percorro a árvore em pré-ordem e em pós-ordem, o que me dá duas listas, `K_pre` e `K_pos`. O deslocamento de cada caractere é a soma dos dois valores da mesma posição:

    deslocamento = (K_pre[i] + K_pos[i]) % 256

Na cifragem, cada caractere é deslocado para frente:

    codigo = (ord(caractere) + deslocamento) % 1114112

Na decifragem, o deslocamento é desfeito:

    codigo = (ord(caractere) - deslocamento) % 1114112

O texto resultante é convertido para UTF-8 e codificado em Base64, para poder ser copiado, salvo e enviado sem perder caracteres. Como a AVL é reconstruída a cada operação, a cifragem e a decifragem custam O(n log n).

### Exemplo

Executei o cálculo para conferir os valores abaixo.

| Informação | Valor |
|---|---|
| Filial | MATRIZ |
| Seed | 2026 |
| Mensagem original | AVL! |
| Mensagem cifrada | xLTCh8KccQ== |
| Mensagem decifrada | AVL! |

## Rotas da API

| Método | Rota | O que faz |
|---|---|---|
| GET | `/` | Página principal |
| POST | `/api/processar` | Cifra ou decifra uma mensagem |
| POST | `/api/simular` | Gera as etapas da simulação |
| GET | `/api/filiais` | Lista as filiais |
| POST | `/api/filiais` | Cadastra ou atualiza uma filial |
| GET | `/api/filiais/<codigo>` | Consulta uma filial |
| DELETE | `/api/filiais/<codigo>` | Remove uma filial |
| GET | `/api/fila` | Mostra a fila de mensagens |
| POST | `/api/fila` | Coloca uma mensagem na fila |
| POST | `/api/fila/processar` | Processa a próxima mensagem |
| POST | `/api/fila/processar?todos=1` | Processa a fila inteira |
| GET | `/api/historico` | Lista o histórico |
| GET | `/api/historico?de=1&ate=10` | Filtra o histórico por intervalo de ID |
| GET | `/api/historico/<id>` | Consulta um registro |
| GET | `/api/historico/<id>/exportar?formato=txt` | Exporta em TXT |
| GET | `/api/historico/<id>/exportar?formato=bat` | Exporta em BAT |
| POST | `/api/importar` | Importa um arquivo |

Exemplo de requisição para `POST /api/processar`:

```json
{
    "texto": "AVL!",
    "modo": "cifrar",
    "filial": "MATRIZ"
}
```

## Regras e validações

As mensagens originais aceitam de 1 a 100 caracteres. Mensagens a decifrar precisam ser Base64 válido. As seeds ficam entre 1 e 10006, porque o módulo da chave é 10007, e as prioridades da fila entre 1 e 5. A API confere se a filial e o modo de operação existem, valida os arquivos importados e responde os erros em JSON. A filial MATRIZ não pode ser removida, já que ela é a referência do sistema.

## Dificuldades
A minha maior dificuldade durante o desenvolvimento do projeto foi implementar as estruturas de dados e fazer a integração delas com a interface do sistema, principalmente a Árvore AVL. Entender como funcionavam as rotações, o balanceamento e a geração das chaves de criptografia foi bastante desafiador. Também tive dificuldades na comunicação entre o Python e o JavaScript para exibir a árvore de forma dinâmica. Porém, com os testes e as correções realizadas ao longo do desenvolvimento, consegui compreender melhor esses conceitos e colocar o sistema em funcionamento.

## Testes

Os testes usam Pytest e cobrem as estruturas de dados, a API, a criptografia e o tratamento de arquivos.

```bash
python -m pytest -v   
python -m pytest -q    
```

## Limitações

Os dados ficam só em memória, então somem quando o servidor é encerrado. Além disso, o algoritmo de criptografia foi criado para fins acadêmicos e não serve para proteger informação confidencial de verdade.

## Referências

- Enunciado do trabalho de Estrutura de Dados Avançados
- Documentação do Python: https://docs.python.org/3/
- Documentação do Flask: https://flask.palletsprojects.com/
- Documentação do Pytest: https://docs.pytest.org/


## Autor

Jhonata Costa Ramos
GitHub: https://github.com/devjhoncosta

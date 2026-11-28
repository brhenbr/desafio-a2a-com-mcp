# A Ponte: um agente A2A com MCP por dentro

Entrega do desafio do módulo de desenvolvimento de agentes. A Central de Salas da Hill Valley Tech são dois processos:

```mermaid
flowchart LR
    C["Cliente A2A"] -- "A2A :7300" --> A["agente/<br/>servidor A2A + host MCP"]
    A -- "MCP :7301" --> S["servidor-mcp/<br/>servidor MCP"]
```

- **`servidor-mcp/`**: servidor MCP em Streamable HTTP, com as regras das salas, três tools, o resource `politica://uso` e o ciclo de MRTR.
- **`agente/`**: servidor A2A por fora e host MCP por dentro. Sem LLM e sem regra de sala.

Stack: Python, `mcp` 2.3.0 e `a2a-sdk` 1.3.1, com versões travadas em cada `pyproject.toml` e `uv.lock`.

| Documentação | Conteúdo |
|---|---|
| [Manual do produto](docs/manual.md) | Como usar, integrar e manter no ar; limites |
| [Diário do aluno](docs/diario/README.md) | Conceitos e lições do projeto, em linguagem simples |
| [Desenhos](docs/diagramas/README.md) | C4, estados e sequência |
| [Decisões (ADRs)](docs/adr/README.md) | O que foi decidido e por quê |
| [Testes de aceitação](docs/uat/README.md) | Cenários e registro de execução |
| [Critérios de aceite](docs/projeto/aceite.md) | Prova de cada critério |

## Como rodar

**Pré-requisitos:** Git, Python 3.10 ou superior e [uv](https://docs.astral.sh/uv/getting-started/installation/).
As portas 7300 e 7301 precisam estar livres. Nos comandos, use `python` no lugar de `python3` se for o nome na sua máquina (comum no Windows).

```bash
git clone https://github.com/brhenbr/desafio-a2a-com-mcp.git
cd desafio-a2a-com-mcp
```

Use três terminais, todos começando na raiz do clone.

### Terminal 1: servidor MCP

A chave que protege o `requestState` vem de `REQUEST_STATE_SECRET`, com no mínimo 32 bytes aleatórios.
Gere a sua e exporte no mesmo terminal. **Não grave o valor em arquivo do repositório.**

Linux, macOS ou Git Bash:

```bash
cd servidor-mcp
uv sync --frozen
export REQUEST_STATE_SECRET=$(python3 -c "import secrets; print(secrets.token_hex(32))")
uv run --frozen python -m central_salas
```

PowerShell:

```powershell
cd servidor-mcp
uv sync --frozen
$env:REQUEST_STATE_SECRET = python -c "import secrets; print(secrets.token_hex(32))"
uv run --frozen python -m central_salas
```

O stderr deste terminal mostra método, id e `traceparent` de cada request.

> Para o `requestState` continuar válido após um reinício, suba de novo **no mesmo terminal**, que mantém a mesma chave.

### Terminal 2: agente

```bash
cd agente
uv sync --frozen
uv run --frozen python -m agente_salas
```

### Terminal 3: validador

Com os dois processos **recém-iniciados** (reinicie-os antes de uma nova execução):

```bash
python3 validador/validar.py --agente http://localhost:7300 --mcp http://localhost:7301
```

### Testes do projeto (opcional)
Depois do `uv sync` nas duas pastas:

```bash
cd testes
python3 -m unittest test_especialista test_agente   # usam portas livres quaisquer
python3 roteiro_avaliador.py                        # exige 7300 e 7301 livres
```

## Onde a ponte acontece

A ponte está em [`agente/agente_salas/ponte.py`](agente/agente_salas/ponte.py), nos dois pontos marcados com `>>>`.
**Na ida**, em [`_aplicar`](agente/agente_salas/ponte.py#L121-L130), quando o desfecho da chamada MCP é uma `Pergunta`
(o `input_required` cru, interpretado em [`_interpretar`](agente/agente_salas/especialista.py#L186-L190) porque o agente chama a tool com
`allow_input_required=True` e não registra callback de elicitation), o agente grava chave, opções e `requestState` na área privada
daquela Task e só então publica `TASK_STATE_INPUT_REQUIRED` com a linha `alternativas: ...`.
**Na volta**, em [`_continuar`](agente/agente_salas/ponte.py#L85-L119), o agente lê o registro da Task indicada pelo `taskId` e chama
[`Especialista.responder`](agente/agente_salas/especialista.py#L161-L184), que repete o `tools/call` original com um id novo,
os mesmos argumentos, `inputResponses` na mesma chave e o `requestState` **sem modificação** (linha 173).

```mermaid
sequenceDiagram
    participant C as Cliente A2A
    participant A as Agente
    participant S as Servidor MCP
    C->>A: SendMessage (sala ocupada)
    A->>S: tools/call
    S-->>A: input_required + requestState
    Note over A: guarda o requestState na Task
    A-->>C: Task INPUT_REQUIRED
    C->>A: SendMessage (taskId, escolha=...)
    A->>S: tools/call (id novo, inputResponses, requestState)
    S-->>A: complete
    A-->>C: Task COMPLETED + artifact
```

## Decisões técnicas

### Proteção do `requestState`
- Usa o `RequestStateSecurity` do SDK: **AES-256-GCM** (cifra autenticada, AEAD), com a chave derivada por HKDF de `REQUEST_STATE_SECRET`.
- **Vale 10 minutos.** O envelope também fica preso ao método, à tool, aos argumentos e ao nome do servidor.
- Adulterado, vencido ou apresentado com outros argumentos: `-32602`.
- O servidor não guarda nada entre o `input_required` e o retry. Com a mesma chave, o retry funciona após reinício.
- O agente apenas guarda e ecoa o valor. Ele é apagado quando a Task termina e não aparece em respostas A2A.
- Limite: dentro da validade, a proteção não impede reapresentar o mesmo valor. A reserva duplicada é barrada pela conferência de conflito.

### Onde fica o estado das Tasks
Em um arquivo JSON local (`agente/.estado/pedidos.json`, fora do Git), por meio de um `TaskStore` próprio.
A ficha da Task e o registro privado da pausa ficam em áreas separadas. A gravação substitui o arquivo inteiro de uma vez.
Pedidos pausados sobrevivem ao reinício do agente. Tasks que estavam em processamento viram `FAILED`, sem repetir a chamada.
O arquivo não é cifrado nem tem limpeza de pedidos antigos.

### Comportamento na volta
Na volta, a resposta do usuário é avaliada antes de tudo: a recusa nunca reserva, e a sala originalmente pedida
não é reservada no lugar da escolha, mesmo que tenha ficado livre. Se a lista de alternativas mudou, há nova pergunta.
Ver [ADR-0010](docs/adr/0010-alternativa-ocupada-antes-da-resposta.md) e [ADR-0012](docs/adr/0012-resposta-do-usuario-prevalece.md).

### Proteções da entrada do agente
Por padrão, só atende a própria máquina e bloqueia chamadas com origem externa. Pedidos acima de **64 KB** recebem `413`,
sem processamento nem gravação ([ADR-0015](docs/adr/0015-limite-de-tamanho-no-agente.md)). Não há autenticação (fora do escopo).

### Limitações dos SDKs, com evidência

**1. A2A: mensagem sem `A2A-Version` é tratada como 0.3 e recusada.** O validador não envia o cabeçalho.
Em `a2a/utils/version_validator.py` (`a2a-sdk` 1.3.1):

```text
If the header is missing or empty, it is interpreted as `constants.PROTOCOL_VERSION_0_3` ('0.3').
```

Resposta observada com um pedido igual ao do validador: `-32009`, `A2A version '0.3' is not supported by this handler. Expected version '1.0'.`
O SDK segue a regra que documenta. O agente acrescenta `1.0` **somente quando o cabeçalho está ausente**
([`VersaoPadrao`](agente/agente_salas/vitrine.py)); um valor enviado é respeitado. É um desvio consciente da regra ([ADR-0007](docs/adr/0007-lado-a2a-do-agente.md)).

**2. MCP cliente: não há opção pública para declarar só `elicitation.form`.** Em `mcp/client/session.py` (`mcp` 2.3.0),
a capability só é declarada quando há callback, e inclui `url`:

```python
types.ElicitationCapability(form=types.FormElicitationCapability(), url=types.UrlElicitationCapability())
if self._elicitation_callback is not _default_elicitation_callback
```

O agente não usa callback e sobrescreve `_build_capabilities` para enviar `{"elicitation": {"form": {}}}`.

**3. MCP cliente: a numeração recomeça em cada conexão** (`self._next_id = 0`, em `mcp/shared/jsonrpc_dispatcher.py`),
e o `call_tool` não recebe um id. Como o retry precisa de id diferente, inclusive após reinício do agente,
o agente define um `request_id` único em cada chamada.

Os itens 2 e 3 dependem de partes internas do SDK. A versão está travada, e `testes/test_agente.py` confere os dois comportamentos.
O protocolo não foi reimplementado.

**4. A2A: recusar o cancelamento dentro do `AgentExecutor` marcou a Task pausada como `FAILED`** (observado em teste).
Por isso o `CancelTask` é recusado antes, no request handler.

### Problema conhecido
Durante os testes, no Windows, houve `ConnectionResetError` em duas ocasiões (uma chamada ao agente e uma ao servidor MCP).
Mais tarde, um dos 29 testes próprios falhou uma vez em um clone limpo, sem que o teste fosse identificado, e houve uma conexão recusada em 3.287 envios de uma verificação do limite de tamanho.
As causas não foram identificadas e não está descartado que sejam do projeto. Números das tentativas de reprodução em
[critérios de aceite](docs/projeto/aceite.md#observações).

## Saída do validador

Execução em um clone limpo, seguindo os comandos acima:

```text
trace-id desta execucao: 51b3b9d89a8d8d0061acb8180207ab9d
procure esse valor no stderr do servidor MCP para conferir a propagacao do traceparent.

PASS 01 tools/list traz as tres tools
PASS 02 toda tool tem inputSchema de objeto
PASS 03 listar_salas devolve structuredContent e o mesmo JSON em texto
PASS 04 _meta sem protocolVersion devolve -32602 e HTTP 400
PASS 05 _meta sem clientCapabilities devolve -32602 e HTTP 400
PASS 06 tool inexistente e recusada, por -32602 ou por isError
PASS 07 resources/read de politica://uso devolve a politica
PASS 08 resources/read de URI inexistente devolve -32602
PASS 09 sala inexistente devolve isError com a mensagem exata
PASS 10 fora da janela devolve isError com a mensagem exata
PASS 11 duracao acima de 2h devolve isError com a mensagem exata
PASS 12 intervalo invertido devolve isError com a mensagem exata
PASS 13 conflito devolve input_required com inputRequests e requestState
PASS 14 a elicitation e form mode e oferece as alternativas na ordem certa
PASS 15 conflito sem a capability elicitation devolve -32021 e HTTP 400
PASS 16 retry com inputResponses e requestState conclui a reserva
PASS 17 requestState adulterado e rejeitado com -32602
PASS 18 argumentos adulterados no retry nao tomam efeito
PASS 19 recusa conclui sem reservar e sem isError
PASS 20 conflito sem alternativa possivel devolve isError com a mensagem exata

PASS 21 agent card responde 200 no well-known com JSON
PASS 22 o card declara a interface JSON-RPC com url e versao 1.0
PASS 23 o card declara a skill reservar-sala
PASS 24 SendMessage com sala livre conclui a Task
PASS 25 o artifact chama reserva e traz a versao da politica
PASS 26 GetTask devolve id, contextId e estado corrente
PASS 27 SendMessage com sala ocupada pausa a Task
PASS 28 a Task pausada lista as alternativas na ordem certa
PASS 29 escolha fora do enum mantem a Task pausada
PASS 30 a continuacao conclui a Task na sala escolhida
PASS 31 SendMessage em Task terminal e recusado
PASS 32 a recusa termina a Task em CANCELED
PASS 33 duas Tasks pausadas ao mesmo tempo concluem cada uma com a sua reserva
PASS 34 nenhuma resposta A2A carrega o requestState
PASS 35 sala inexistente termina a Task em FAILED com a mensagem da tool
PASS 36 o agente e deterministico: o mesmo pedido produz a mesma pausa

resumo: 36 passaram, 0 falharam, de 36 verificacoes
```

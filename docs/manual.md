# Manual do produto · Central de Salas

Para quem vai **usar** a Central de Salas (por meio de um assistente ou integração) e para quem vai **mantê-la no ar**.

- [1. O que é](#1-o-que-é)
- [2. Como pedir uma sala](#2-como-pedir-uma-sala)
- [3. Situações de um pedido](#3-situações-de-um-pedido)
- [4. Regras de uso e salas](#4-regras-de-uso-e-salas)
- [5. Mensagens e o que fazer](#5-mensagens-e-o-que-fazer)
- [6. Para integrar um assistente](#6-para-integrar-um-assistente)
- [7. Para manter no ar](#7-para-manter-no-ar)
- [8. Segurança e limites](#8-segurança-e-limites)

## 1. O que é
A Central de Salas reserva as cinco salas de reunião da Hill Valley Tech. Ela não tem tela:
quem conversa com ela é um **assistente** (outro agente), usando o protocolo A2A.

```mermaid
flowchart LR
    P(["Pessoa"]) --> A["Assistente"]
    A -- "pedido" --> C["Central de Salas"]
    C -- "reserva, pergunta ou aviso" --> A
```

Os pedidos seguem um **formato fixo**. A Central não interpreta linguagem livre e não usa inteligência artificial generativa.

## 2. Como pedir uma sala

```
reservar sala=<id> inicio=<data e hora> fim=<data e hora> responsavel=<nome>
```

Exemplo:

```
reservar sala=sala-garagem inicio=2026-11-03T14:00:00-03:00 fim=2026-11-03T15:00:00-03:00 responsavel=Marty
```

- A data e a hora precisam informar o fuso. `-03:00` é o horário de São Paulo.
- O nome do responsável pode ter espaços.

### Se a sala estiver ocupada
A Central responde com as alternativas e **pausa** o pedido:

```
alternativas: sala-fusca, sala-mirante
```

Responda **no mesmo pedido**, em até **10 minutos**:

| Para | Envie |
|---|---|
| aceitar uma alternativa | `escolha=sala-fusca` |
| desistir | `escolha=recusar` |

```mermaid
flowchart TD
    A["Pedido"] --> B{"Sala livre?"}
    B -- sim --> C["Reservada"]
    B -- não --> D{"Há alternativa?"}
    D -- não --> E["Falha: sem alternativas"]
    D -- sim --> F["Pausa: escolha uma"]
    F -- "escolha válida" --> G{"A lista mudou?"}
    G -- não --> C
    G -- sim --> D
    F -- recusar --> H["Cancelado"]
    F -- "outra resposta" --> F
```

As alternativas são salas **livres no horário**, com capacidade **igual ou maior** que a da sala pedida.
São no máximo três, da menor para a maior. Em caso de empate, vale a ordem alfabética do identificador.

Se alguma opção for ocupada enquanto você decide, a Central **pergunta outra vez** com a lista atual,
mesmo que a sua escolha continue livre. Se você recusar, nada é reservado.

Se duas respostas ao mesmo pedido chegarem juntas, **vale a primeira**. Quem enviou a segunda recebe o
resultado da primeira, mesmo que tenha pedido outra coisa. Confira o resultado devolvido.

## 3. Situações de um pedido

| Situação | Significado | Aceita nova mensagem? |
|---|---|---|
| `TASK_STATE_SUBMITTED` / `WORKING` | Recebido, em processamento | Aguarde |
| `TASK_STATE_INPUT_REQUIRED` | Esperando a sua escolha | Sim |
| `TASK_STATE_COMPLETED` | Sala reservada | Não |
| `TASK_STATE_CANCELED` | Você recusou as alternativas | Não |
| `TASK_STATE_FAILED` | Não foi possível reservar; veja a mensagem | Não |

Um pedido concluído traz um resultado chamado `reserva`, com o número da reserva, a sala, o início, o fim,
o responsável e a versão da política de uso em vigor.

## 4. Regras de uso e salas
- Reservas somente entre **08:00 e 20:00**, horário de São Paulo.
- Duração máxima de **2 horas**.
- Uma sala não pode ter duas reservas sobrepostas. Uma reserva pode começar quando a outra termina.
- Datas passadas são aceitas.

| Identificador | Sala | Lugares | Recursos |
|---|---|---|---|
| `sala-aquario` | Aquario | 4 | TV |
| `sala-porao` | Porao | 6 | quadro |
| `sala-garagem` | Garagem | 12 | TV, quadro |
| `sala-fusca` | Fusca | 12 | TV |
| `sala-mirante` | Mirante | 20 | TV, quadro, câmera |

**Não há como alterar ou apagar uma reserva** nesta versão.

## 5. Mensagens e o que fazer
Mensagens de regra podem vir precedidas de um texto como `Error executing tool reservar_sala:`.

| Mensagem | O que fazer |
|---|---|
| `Formato invalido. Use: reservar sala=...` | Faça um novo pedido no formato |
| `Sala inexistente: <id>` | Use um identificador da tabela |
| `Fora da janela de uso: a politica permite reservas entre 08:00 e 20:00` | Ajuste o horário |
| `Duracao acima do limite: a politica permite no maximo 2 horas` | Reduza a duração |
| `Intervalo invalido: fim deve ser posterior a inicio` | Corrija o início e o fim |
| `Data invalida: use ISO 8601 com fuso horario...` | Informe a data completa, com fuso |
| `Sem alternativas disponiveis no intervalo` | Tente outro horário |
| `O comprovante deste pedido venceu ou nao e valido...` | Passou o prazo de resposta: faça um novo pedido |
| `Nao foi possivel concluir a conversa com o servidor de salas...` | **Confira a disponibilidade** antes de repetir; avise quem mantém o serviço |
| `Pedido interrompido por um reinicio do agente...` | **Confira a disponibilidade** antes de repetir |
| `Este pedido nao pode ser retomado...` | Faça um novo pedido |

## 6. Para integrar um assistente
| Item | Valor |
|---|---|
| Cartão do agente | `GET http://127.0.0.1:7300/.well-known/agent-card.json` |
| Endereço A2A | `http://127.0.0.1:7300/a2a` (A2A 1.0, JSON-RPC) |
| Habilidade | `reservar-sala` |
| Operações | `SendMessage` e `GetTask` |

- A primeira mensagem não leva `taskId`. A resposta à pausa **leva o `taskId`** do pedido.
- Sem o cabeçalho `A2A-Version`, a Central assume 1.0. Declarar outra versão é recusado.
- `CancelTask` é recusado: para desistir, envie `escolha=recusar`. `ListTasks` devolve uma lista vazia.
- Não há transmissão contínua (*streaming*) nem avisos automáticos: acompanhe com `GetTask`.
- Envie o cabeçalho `traceparent` para poder seguir o pedido nos registros.
- Exemplos completos de mensagens estão em [`exemplos/wire/`](../exemplos/wire/).

## 7. Para manter no ar
São dois programas. Os comandos de instalação e subida estão no [README](../README.md#como-rodar).
Para uma visão das peças, veja os [desenhos](diagramas/README.md).

| Configuração | Programa | Padrão |
|---|---|---|
| `REQUEST_STATE_SECRET` | especialista | **obrigatória**, 32 bytes ou mais |
| `MCP_PORT` | especialista | `7301` |
| `MCP_HOST` | especialista | somente a própria máquina |
| `DADOS_DIR` | especialista | pasta `dados/` |
| `AGENTE_PORT` | agente | `7300` |
| `AGENTE_HOST` | agente | somente a própria máquina (**definir desliga a proteção de origem**) |
| `AGENTE_URL` | agente | `http://127.0.0.1:<porta>/a2a`, endereço anunciado no cartão |
| `MCP_URL` | agente | `http://127.0.0.1:7301/mcp` |
| `AGENTE_ARQUIVO` | agente | `agente/.estado/pedidos.json` |

### O que acontece em um reinício

| Reiniciou | Pedidos | Reservas novas |
|---|---|---|
| Agente | Pausados continuam. Os que estavam em processamento falham, com aviso | Não são afetadas |
| Especialista, com a **mesma** chave | Comprovantes continuam válidos dentro do prazo | **São perdidas** |
| Especialista, com **outra** chave | Pedidos pausados falham ao serem respondidos | **São perdidas** |

### Registros
O especialista anota cada pedido recebido na saída de erros (*stderr*):

```
[mcp] pedido metodo="tools/call" id="agente-..." alvo="reservar_sala" traceparent="00-..."
```

Para seguir um pedido, procure o código de rastreio (`trace-id`, o segundo trecho do `traceparent`).

### Problemas comuns
| Sintoma | Verifique |
|---|---|
| O especialista não sobe e pede a chave | `REQUEST_STATE_SECRET` definida no mesmo terminal, com 32 bytes ou mais |
| Um programa não sobe | Se a porta já está em uso |
| O agente não sobe e aponta erro no arquivo de pedidos | O arquivo está ilegível. Guarde uma cópia antes de movê-lo; sem ele, os pedidos antigos somem |
| Todo pedido falha com "Nao foi possivel concluir" | Se o especialista está no ar e se `MCP_URL` está correto |
| Resposta `403` | A chamada veio com endereço ou origem que não é da própria máquina |
| Resposta `413` | O pedido passou do tamanho máximo: 64 KB no agente, cerca de 1 MB no especialista |

## 8. Segurança e limites

> **Esta versão é uma entrega de estudo. Não está pronta para uso por clientes.**

**O que há**
- Comprovante cifrado e lacrado, com validade de 10 minutos, que o assistente nunca recebe.
- Por padrão, acesso somente pela própria máquina, e bloqueio de chamadas vindas de páginas de outros endereços.
- Listagem de pedidos desativada e números de pedido difíceis de adivinhar.
- Limite de tamanho por pedido: 64 KB no agente e cerca de 1 MB no especialista.

**O que não há**
- **Identificação de usuários.** Quem alcançar o agente e souber o número de um pedido pode consultá-lo e respondê-lo.
  O especialista aceita reservas de qualquer programa da própria máquina.
- **Limite de quantidade de chamadas.** Muitos pedidos pequenos continuam possíveis.
- **Conexão cifrada** (HTTPS).
- **Consulta a falhas conhecidas das bibliotecas** e teste de invasão por especialista: não foram feitos.
- **Cifra do arquivo de pedidos.** O texto dos pedidos, com o nome do responsável, fica legível no disco.
- **Reservas permanentes.** Elas ficam na memória do especialista.
- **Várias cópias** de um mesmo programa trabalhando juntas.
- **Limpeza de pedidos antigos.** O arquivo só cresce, e a tendência é o agente ficar mais lento. Não foi medido em grande volume.
- Proteção testada para duas reservas do mesmo horário criadas no mesmo instante.

**Problema conhecido:** durante os testes, no Windows, uma conexão foi cortada sem resposta em duas ocasiões.
Houve também um teste que falhou uma vez sem ser identificado e uma conexão recusada em um teste de carga.
As causas não foram identificadas ([detalhes](projeto/aceite.md#observações)). Se uma chamada cair,
consulte o pedido ou a disponibilidade antes de repetir.

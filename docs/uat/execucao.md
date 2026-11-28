# Registro de execução dos testes de aceitação

Documento gerado por `testes/uat.py`. Não edite os resultados à mão: gere de novo.
Única alteração manual: o código da versão, atualizado depois da reescrita do histórico.

| Item | Valor |
|---|---|
| Início | 2026-11-28 18:10 (horário da máquina) |
| Duração | 11 minutos |
| Versão do código (commit) | `e38c74b` (identificado como `038fd52` quando o teste rodou; ver ADR-0017) |
| Ambiente | Windows 10, Python 3.14.6 |
| Executado por | Claude Code (execução automatizada) |
| Resultado | **17 de 17 cenários passaram** |

## Resumo

| Cenário | Título | Resultado |
|---|---|---|
| UAT-01 | Descobrir o agente | ✅ Passou |
| UAT-02 | Reservar uma sala livre | ✅ Passou |
| UAT-03 | Sala ocupada e escolha de alternativa | ✅ Passou |
| UAT-04 | Recusar as alternativas | ✅ Passou |
| UAT-05 | Resposta inválida durante a pausa | ✅ Passou |
| UAT-06 | Pedido encerrado não é reaberto | ✅ Passou |
| UAT-07 | Regras de uso das salas | ✅ Passou |
| UAT-08 | Nenhuma alternativa disponível | ✅ Passou |
| UAT-09 | Pedido fora do formato | ✅ Passou |
| UAT-10 | Dois pedidos pausados ao mesmo tempo | ✅ Passou |
| UAT-11 | A sala escolhida é ocupada antes da resposta | ✅ Passou |
| UAT-12 | Resposta depois do prazo do comprovante (espera real) | ✅ Passou |
| UAT-13 | O agente reinicia com um pedido pausado | ✅ Passou |
| UAT-14 | O especialista reinicia com um pedido pausado | ✅ Passou |
| UAT-15 | Especialista fora do ar | ✅ Passou |
| UAT-16 | Proteções | ✅ Passou |
| UAT-17 | Rastreio de ponta a ponta | ✅ Passou |

## UAT-01 · Descobrir o agente

**Objetivo:** Outro assistente consegue saber quem é o agente e o que ele faz.

| # | Ação | Esperado | Obtido | |
|---|---|---|---|---|
| 1 | Pedir o cartão do agente | nome Central de Salas | Central de Salas | ✅ |
| 2 | Ler as habilidades | reservar-sala | reservar-sala | ✅ |
| 3 | Ler como conversar | JSONRPC, versão 1.0 | JSONRPC, versão 1.0 | ✅ |

**Resultado:** ✅ Passou

## UAT-02 · Reservar uma sala livre

**Objetivo:** O pedido é concluído de primeira e entrega os dados da reserva.

| # | Ação | Esperado | Obtido | |
|---|---|---|---|---|
| 1 | Enviar `reservar sala=sala-porao inicio=2026-11-03T09:00:00-03:00 fim=2026-11-03T10:00:00-03:00 responsavel=Doc` | COMPLETED, com “confirmada” | COMPLETED: “Reserva res-0003 confirmada na sala-porao.” | ✅ |
| 2 | Consultar o pedido e ler o resultado | sala-porao, política 2026-11-01 | res-0003: sala-porao, política 2026-11-01 | ✅ |
| 3 | Conferir a agenda | sala ocupada no horário | ocupada | ✅ |

**Resultado:** ✅ Passou

## UAT-03 · Sala ocupada e escolha de alternativa

**Objetivo:** O sistema oferece alternativas, espera a escolha e reserva a sala escolhida.

| # | Ação | Esperado | Obtido | |
|---|---|---|---|---|
| 1 | Enviar `reservar sala=sala-garagem inicio=2026-11-03T14:00:00-03:00 fim=2026-11-03T15:00:00-03:00 responsavel=Marty` | INPUT_REQUIRED, com “alternativas: sala-fusca, sala-mirante” | INPUT_REQUIRED: “alternativas: sala-fusca, sala-mirante” | ✅ |
| 2 | Enviar `escolha=sala-mirante` | COMPLETED, com “sala-mirante” | COMPLETED: “Reserva res-0003 confirmada na sala-mirante.” | ✅ |
| 3 | Ler o resultado | reserva na sala-mirante | sala-mirante | ✅ |

**Resultado:** ✅ Passou

## UAT-04 · Recusar as alternativas

**Objetivo:** Quem recusa fica sem reserva, e o pedido é cancelado.

| # | Ação | Esperado | Obtido | |
|---|---|---|---|---|
| 1 | Enviar `reservar sala=sala-garagem inicio=2026-11-03T14:00:00-03:00 fim=2026-11-03T15:00:00-03:00 responsavel=Marty` | INPUT_REQUIRED, com “alternativas:” | INPUT_REQUIRED: “alternativas: sala-fusca, sala-mirante” | ✅ |
| 2 | Enviar `escolha=recusar` | CANCELED, com “recusadas” | CANCELED: “Pedido cancelado: alternativas recusadas.” | ✅ |
| 3 | Conferir a sala-fusca | continua livre | livre | ✅ |
| 4 | Conferir a sala-mirante | continua livre | livre | ✅ |

**Resultado:** ✅ Passou

## UAT-05 · Resposta inválida durante a pausa

**Objetivo:** Uma resposta errada não derruba o pedido: o sistema repete as opções.

| # | Ação | Esperado | Obtido | |
|---|---|---|---|---|
| 1 | Enviar `reservar sala=sala-garagem inicio=2026-11-03T14:00:00-03:00 fim=2026-11-03T15:00:00-03:00 responsavel=Marty` | INPUT_REQUIRED, com “alternativas:” | INPUT_REQUIRED: “alternativas: sala-fusca, sala-mirante” | ✅ |
| 2 | Enviar `escolha=sala-aquario` | INPUT_REQUIRED, com “alternativas: sala-fusca, sala-mirante” | INPUT_REQUIRED: “alternativas: sala-fusca, sala-mirante” | ✅ |
| 3 | Enviar `qualquer uma serve` | INPUT_REQUIRED, com “alternativas: sala-fusca, sala-mirante” | INPUT_REQUIRED: “alternativas: sala-fusca, sala-mirante” | ✅ |
| 4 | Enviar `escolha=sala-fusca` | COMPLETED, com “sala-fusca” | COMPLETED: “Reserva res-0003 confirmada na sala-fusca.” | ✅ |

**Resultado:** ✅ Passou

## UAT-06 · Pedido encerrado não é reaberto

**Objetivo:** Depois de concluído ou cancelado, o pedido não muda mais.

| # | Ação | Esperado | Obtido | |
|---|---|---|---|---|
| 1 | Enviar `reservar sala=sala-porao inicio=2026-11-03T09:00:00-03:00 fim=2026-11-03T10:00:00-03:00 responsavel=Marty` | COMPLETED | COMPLETED: “Reserva res-0003 confirmada na sala-porao.” | ✅ |
| 2 | Enviar nova mensagem ao pedido concluído | mensagem recusada com erro | Task df4e83e3-49f5-467e-b9d5-2dcca3acc230 is in terminal state: TASK_STATE_COMPLETED | ✅ |
| 3 | Enviar `reservar sala=sala-garagem inicio=2026-11-03T14:00:00-03:00 fim=2026-11-03T15:00:00-03:00 responsavel=Marty` | INPUT_REQUIRED | INPUT_REQUIRED: “alternativas: sala-fusca, sala-mirante” | ✅ |
| 4 | Enviar `escolha=recusar` | CANCELED | CANCELED: “Pedido cancelado: alternativas recusadas.” | ✅ |
| 5 | Enviar nova mensagem ao pedido cancelado | mensagem recusada com erro | Task 67bce158-3f14-4db7-8e1b-3c9bc59454fd is in terminal state: TASK_STATE_CANCELED | ✅ |

**Resultado:** ✅ Passou

## UAT-07 · Regras de uso das salas

**Objetivo:** Pedido que fere uma regra falha com uma explicação clara.

| # | Ação | Esperado | Obtido | |
|---|---|---|---|---|
| 1 | Enviar `reservar sala=sala-delorean inicio=2026-11-03T09:00:00-03:00 fim=2026-11-03T10:00:00-03:00 responsavel=Marty` | FAILED, com “Sala inexistente: sala-delorean” | FAILED: “Error executing tool reservar_sala: Sala inexistente: sala-delorean” | ✅ |
| 2 | Conferir o histórico do pedido | mensagem presente | presente | ✅ |
| 3 | Enviar `reservar sala=sala-aquario inicio=2026-11-03T07:00:00-03:00 fim=2026-11-03T08:00:00-03:00 responsavel=Marty` | FAILED, com “Fora da janela de uso: a politica permite reservas entre 08:00 e 20:00” | FAILED: “Error executing tool reservar_sala: Fora da janela de uso: a politica permite reservas entre 08:00 e 20:00” | ✅ |
| 4 | Conferir o histórico do pedido | mensagem presente | presente | ✅ |
| 5 | Enviar `reservar sala=sala-aquario inicio=2026-11-03T19:30:00-03:00 fim=2026-11-03T20:30:00-03:00 responsavel=Marty` | FAILED, com “Fora da janela de uso” | FAILED: “Error executing tool reservar_sala: Fora da janela de uso: a politica permite reservas entre 08:00 e 20:00” | ✅ |
| 6 | Conferir o histórico do pedido | mensagem presente | presente | ✅ |
| 7 | Enviar `reservar sala=sala-aquario inicio=2026-11-03T09:00:00-03:00 fim=2026-11-03T12:00:00-03:00 responsavel=Marty` | FAILED, com “Duracao acima do limite: a politica permite no maximo 2 horas” | FAILED: “Error executing tool reservar_sala: Duracao acima do limite: a politica permite no maximo 2 horas” | ✅ |
| 8 | Conferir o histórico do pedido | mensagem presente | presente | ✅ |
| 9 | Enviar `reservar sala=sala-aquario inicio=2026-11-03T10:00:00-03:00 fim=2026-11-03T09:00:00-03:00 responsavel=Marty` | FAILED, com “Intervalo invalido: fim deve ser posterior a inicio” | FAILED: “Error executing tool reservar_sala: Intervalo invalido: fim deve ser posterior a inicio” | ✅ |
| 10 | Conferir o histórico do pedido | mensagem presente | presente | ✅ |
| 11 | Reservar no limite (18:00 às 20:00, 2 horas) | COMPLETED | COMPLETED: “Reserva res-0003 confirmada na sala-aquario.” | ✅ |

**Resultado:** ✅ Passou

## UAT-08 · Nenhuma alternativa disponível

**Objetivo:** Sem sala que atenda, o pedido falha em vez de perguntar.

| # | Ação | Esperado | Obtido | |
|---|---|---|---|---|
| 1 | Reservar a maior sala (Mirante, 11h) | COMPLETED | COMPLETED: “Reserva res-0003 confirmada na sala-mirante.” | ✅ |
| 2 | Pedir a Mirante de novo no mesmo horário | FAILED, com “Sem alternativas disponiveis no intervalo” | FAILED: “Error executing tool reservar_sala: Sem alternativas disponiveis no intervalo” | ✅ |

**Resultado:** ✅ Passou

## UAT-09 · Pedido fora do formato

**Objetivo:** O sistema explica o formato esperado.

| # | Ação | Esperado | Obtido | |
|---|---|---|---|---|
| 1 | Enviar `quero uma sala amanha a tarde` | FAILED, com “Formato invalido. Use: reservar sala=” | FAILED: “Formato invalido. Use: reservar sala=<id> inicio=<iso8601> fim=<iso8601> responsavel=<nome>” | ✅ |

**Resultado:** ✅ Passou

## UAT-10 · Dois pedidos pausados ao mesmo tempo

**Objetivo:** Cada pedido termina com a sua própria reserva.

| # | Ação | Esperado | Obtido | |
|---|---|---|---|---|
| 1 | Enviar `reservar sala=sala-fusca inicio=2026-11-03T16:00:00-03:00 fim=2026-11-03T17:00:00-03:00 responsavel=Lorraine` | INPUT_REQUIRED, com “alternativas:” | INPUT_REQUIRED: “alternativas: sala-garagem, sala-mirante” | ✅ |
| 2 | Enviar `reservar sala=sala-garagem inicio=2026-11-03T14:00:00-03:00 fim=2026-11-03T15:00:00-03:00 responsavel=George` | INPUT_REQUIRED, com “alternativas:” | INPUT_REQUIRED: “alternativas: sala-fusca, sala-mirante” | ✅ |
| 3 | Responder o primeiro pedido | COMPLETED | COMPLETED: “Reserva res-0003 confirmada na sala-mirante.” | ✅ |
| 4 | Responder o segundo pedido | COMPLETED | COMPLETED: “Reserva res-0004 confirmada na sala-mirante.” | ✅ |
| 5 | Comparar os resultados | Lorraine às 16h e George às 14h, em reservas diferentes | res-0003 Lorraine 16:00; res-0004 George 14:00 | ✅ |

**Resultado:** ✅ Passou

## UAT-11 · A sala escolhida é ocupada antes da resposta

**Objetivo:** O sistema não reserva em duplicidade: pergunta de novo com a lista atual.

| # | Ação | Esperado | Obtido | |
|---|---|---|---|---|
| 1 | Enviar `reservar sala=sala-garagem inicio=2026-11-03T14:00:00-03:00 fim=2026-11-03T15:00:00-03:00 responsavel=Marty` | INPUT_REQUIRED, com “alternativas: sala-fusca, sala-mirante” | INPUT_REQUIRED: “alternativas: sala-fusca, sala-mirante” | ✅ |
| 2 | Outra pessoa reserva a sala-fusca no mesmo horário | reserva criada | sala-fusca ocupada | ✅ |
| 3 | Enviar `escolha=sala-fusca` | INPUT_REQUIRED, com “alternativas: sala-mirante” | INPUT_REQUIRED: “alternativas: sala-mirante” | ✅ |
| 4 | Enviar `escolha=sala-mirante` | COMPLETED, com “sala-mirante” | COMPLETED: “Reserva res-0004 confirmada na sala-mirante.” | ✅ |

**Resultado:** ✅ Passou

## UAT-12 · Resposta depois do prazo do comprovante (espera real)

**Objetivo:** Após 10 minutos, o pedido termina com um aviso claro e sem reservar.

| # | Ação | Esperado | Obtido | |
|---|---|---|---|---|
| 1 | Enviar `reservar sala=sala-garagem inicio=2026-11-03T14:00:00-03:00 fim=2026-11-03T15:00:00-03:00 responsavel=Marty` | INPUT_REQUIRED, com “alternativas:” | INPUT_REQUIRED: “alternativas: sala-fusca, sala-mirante” | ✅ |
| 2 | Esperar mais que o prazo | mais de 600 segundos | 605 segundos | ✅ |
| 3 | Enviar `escolha=sala-fusca` | FAILED, com “venceu ou nao e valido” | FAILED: “O comprovante deste pedido venceu ou nao e valido. Faca um novo pedido.” | ✅ |
| 4 | Conferir a sala-fusca | continua livre | livre | ✅ |

**Resultado:** ✅ Passou

## UAT-13 · O agente reinicia com um pedido pausado

**Objetivo:** O pedido pausado não se perde.

| # | Ação | Esperado | Obtido | |
|---|---|---|---|---|
| 1 | Enviar `reservar sala=sala-garagem inicio=2026-11-03T14:00:00-03:00 fim=2026-11-03T15:00:00-03:00 responsavel=Marty` | INPUT_REQUIRED, com “alternativas:” | INPUT_REQUIRED: “alternativas: sala-fusca, sala-mirante” | ✅ |
| 2 | Reiniciar o agente e consultar o pedido | TASK_STATE_INPUT_REQUIRED | TASK_STATE_INPUT_REQUIRED | ✅ |
| 3 | Enviar `escolha=sala-mirante` | COMPLETED, com “sala-mirante” | COMPLETED: “Reserva res-0003 confirmada na sala-mirante.” | ✅ |

**Resultado:** ✅ Passou

## UAT-14 · O especialista reinicia com um pedido pausado

**Objetivo:** O comprovante continua valendo.

| # | Ação | Esperado | Obtido | |
|---|---|---|---|---|
| 1 | Enviar `reservar sala=sala-garagem inicio=2026-11-03T14:00:00-03:00 fim=2026-11-03T15:00:00-03:00 responsavel=Marty` | INPUT_REQUIRED, com “alternativas:” | INPUT_REQUIRED: “alternativas: sala-fusca, sala-mirante” | ✅ |
| 2 | Reiniciar o especialista com a mesma chave | no ar | no ar | ✅ |
| 3 | Enviar `escolha=sala-fusca` | COMPLETED, com “sala-fusca” | COMPLETED: “Reserva res-0003 confirmada na sala-fusca.” | ✅ |

**Resultado:** ✅ Passou

## UAT-15 · Especialista fora do ar

**Objetivo:** O pedido falha com orientação, sem ficar preso.

| # | Ação | Esperado | Obtido | |
|---|---|---|---|---|
| 1 | Desligar o especialista e pedir uma sala | FAILED, com “Nao foi possivel concluir” | FAILED: “Nao foi possivel concluir a conversa com o servidor de salas. Confira a disponibilidade antes de fazer um novo pedido.” | ✅ |

**Resultado:** ✅ Passou

## UAT-16 · Proteções

**Objetivo:** O comprovante não vaza, não pode ser adulterado e o agente resiste a usos indevidos.

| # | Ação | Esperado | Obtido | |
|---|---|---|---|---|
| 1 | Enviar `reservar sala=sala-garagem inicio=2026-11-03T14:00:00-03:00 fim=2026-11-03T15:00:00-03:00 responsavel=Marty` | INPUT_REQUIRED, com “alternativas:” | INPUT_REQUIRED: “alternativas: sala-fusca, sala-mirante” | ✅ |
| 2 | Trocar um caractere do comprovante | erro -32602 | erro -32602 | ✅ |
| 3 | Tentar a operação cancelar | recusada, pedido continua pausado | TASK_STATE_INPUT_REQUIRED | ✅ |
| 4 | Tentar listar todos os pedidos | nenhum pedido revelado | nenhum | ✅ |
| 5 | Chamar como uma página de outro endereço | bloqueada (403) | 403 | ✅ |
| 6 | Enviar um pedido de 5 MB ao agente | recusado (413), sem gravar nada | 413; arquivo de pedidos com 1602 e depois 1602 bytes | ✅ |
| 7 | Enviar `escolha=sala-fusca` | COMPLETED | COMPLETED: “Reserva res-0003 confirmada na sala-fusca.” | ✅ |
| 8 | Procurar o comprovante em todas as respostas ao cliente | ausente | ausente em 6 respostas | ✅ |

**Resultado:** ✅ Passou

## UAT-17 · Rastreio de ponta a ponta

**Objetivo:** Um pedido pode ser seguido nos registros dos dois lados.

| # | Ação | Esperado | Obtido | |
|---|---|---|---|---|
| 1 | Pedir uma sala ocupada enviando o código de rastreio | INPUT_REQUIRED | INPUT_REQUIRED: “alternativas: sala-fusca, sala-mirante” | ✅ |
| 2 | Enviar `escolha=sala-fusca` | COMPLETED | COMPLETED: “Reserva res-0003 confirmada na sala-fusca.” | ✅ |
| 3 | Ler o registro do especialista | o mesmo código em todas as chamadas do agente | 5 de 5 | ✅ |
| 4 | Conferir a ordem | tools/list antes do primeiro tools/call | tools/list, resources/read, tools/call, tools/list, tools/call | ✅ |
| 5 | Comparar o número das duas chamadas de reserva | números diferentes | diferentes | ✅ |

**Resultado:** ✅ Passou

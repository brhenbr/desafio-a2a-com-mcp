# Controle do projeto

**Legenda:** ✅ feito · 🔨 em andamento · ⬜ a fazer · 🔷 precisa de decisão antes

"Verificações" são os 36 testes do corretor automático (`validador/validar.py`).
Uma história só vira ✅ quando o que ela promete foi testado.

## Mapa dos épicos

Os épicos são feitos nesta ordem, porque cada um usa o anterior.

```mermaid
flowchart LR
    E0["E0 Fundação"] --> E1["E1 Especialista<br/>em salas"]
    E1 --> E2["E2 Pergunta<br/>de volta"]
    E2 --> E3["E3 Agente<br/>por dentro"]
    E3 --> E4["E4 Agente<br/>por fora"]
    E4 --> E5["E5 A ponte"]
    E5 --> E6["E6 Prova final"]
    E6 --> E7["E7 Entrega"]

    classDef feito fill:#2e7d32,color:#fff,stroke:#1b5e20
    class E0,E1,E2,E3,E4,E5,E6 feito
```

## E0 · Fundação
| História | O que entrega | Situação |
|---|---|---|
| H0.1 | Contrato lido: exemplos e corretor automático | ✅ |
| H0.2 | Maior risco testado: pergunta de volta com comprovante lacrado | ✅ |
| H0.3 | Primeiras decisões registradas | ✅ |
| H0.4 | Primeiros desenhos escritos (a conferência da exibição passou para a H7.4) | ✅ |
| H0.5 | Controle do projeto | ✅ |
| H0.6 | Diário do aluno iniciado | ✅ |

## E1 · Especialista em salas (servidor MCP)
| História | Como quem usa, eu quero... | Verificações | Situação |
|---|---|---|---|
| H1.1 | um serviço no ar que exija identificação em todo pedido e anote cada um | 4, 5 | ✅ |
| H1.2 | ver a lista de salas | 1, 2, 3 | ✅ |
| H1.3 | ler a política de uso | 7, 8 | ✅ |
| H1.4 | consultar se uma sala está livre, respeitando as regras de uso | 10, 11, 12 | ✅ |
| H1.5 | reservar uma sala livre e ser avisado de pedidos inválidos | 6, 9 | ✅ |

## E2 · Pergunta de volta
| História | Como quem usa, eu quero... | Verificações | Situação |
|---|---|---|---|
| H2.1 | receber alternativas quando a sala está ocupada | 13, 14 | ✅ |
| H2.2 | ser avisado quando não há alternativa | 20 | ✅ |
| H2.3 | um comprovante que não possa ser adulterado e que sobreviva a um reinício | 17, 18 | ✅ |
| H2.4 | não receber perguntas se não sei respondê-las | 15 | ✅ |
| H2.5 | responder (aceitando ou recusando) e ver o pedido concluído | 16, 19 | ✅ |

## E3 · Agente por dentro (cliente do especialista)
| História | O agente precisa... | Verificações | Situação |
|---|---|---|---|
| H3.1 | descobrir as ferramentas antes de usá-las | roteiro do avaliador | ✅ |
| H3.2 | ler a versão da política | 25 (fecha no E4) | ✅ |
| H3.3 | repassar o código de rastreio em todas as conversas | roteiro do avaliador | ✅ |
| H3.4 | completar a ida e volta da pergunta, com resposta dada à mão | teste próprio | ✅ |

## E4 · Agente por fora (vitrine para outros agentes)
| História | Outro agente precisa... | Verificações | Situação |
|---|---|---|---|
| H4.1 | descobrir quem é o agente e o que ele faz | 21, 22, 23 | ✅ |
| H4.2 | fazer um pedido e acompanhar o andamento | 24, 25, 26 | ✅ |
| H4.3 | saber quando o pedido falhou | 35 | ✅ |

## E5 · A ponte
| História | O sistema precisa... | Verificações | Situação |
|---|---|---|---|
| H5.1 | pausar o pedido e mostrar as alternativas, sempre do mesmo jeito | 27, 28, 36 | ✅ |
| H5.2 | retomar com a escolha e insistir se ela for inválida | 29, 30 | ✅ |
| H5.3 | cancelar quando o usuário recusa | 32 | ✅ |
| H5.4 | não reabrir um pedido encerrado | 31 | ✅ |
| H5.5 | não misturar pedidos pausados nem mostrar o comprovante | 33, 34 | ✅ |
| H5.6 | manter os pedidos após reiniciar o agente, com os cuidados do ADR-0008 | teste próprio | ✅ |
| H5.7 | tratar comprovante vencido e alternativas que mudaram (ADR-0009 e 0010) | teste próprio | ✅ |

## E6 · Prova final
| História | O que entrega | Situação |
|---|---|---|
| H6.1 | 36 de 36 verificações, com os dois programas recém-iniciados | ✅ |
| H6.2 | Roteiro do avaliador executado passo a passo (13 passos) | ✅ |
| H6.3 | [Critérios de aceite conferidos um a um](aceite.md) (o do README fica para a E7) | ✅ |

## E7 · Entrega
| História | O que entrega | Situação |
|---|---|---|
| H7.1 | Manual do produto | ✅ |
| H7.2 | README com as quatro seções exigidas | ✅ |
| H7.3 | Revisão do que vai ficar público (sem senhas nem dados pessoais) | ✅ |
| H7.4 | Desenhos conferidos no VS Code pelo responsável ([UAT-19](../uat/manuais.md); GitHub após a publicação) | ✅ |
| H7.5 | Teste a partir de uma cópia limpa, seguindo só o README | ✅ |
| H7.6 | Publicação no GitHub, **somente após aprovação** | 🔷 |
| H7.7 | [Testes de aceitação](../uat/README.md) executados e registrados | ✅ |
| H7.8 | Limite de tamanho dos pedidos ao agente ([ADR-0015](../adr/0015-limite-de-tamanho-no-agente.md)) | ✅ |
| H7.9 | Diário revisado e incluído na entrega ([ADR-0016](../adr/0016-diario-na-entrega.md)) | ✅ |
| H7.10 | E-mail pessoal e primeiro nome fora do histórico a publicar ([ADR-0017](../adr/0017-autoria-privada-no-historico.md)) | ✅ |

## Decisões das etapas seguintes
| Etapa | Pergunta | Registro | Situação |
|---|---|---|---|
| E2 | Como montar a pergunta de volta? | [ADR-0005](../adr/0005-mecanismo-da-pergunta-de-volta.md) | ✅ |
| E2 | Como proteger o comprovante e quanto tempo ele vale? | [ADR-0006](../adr/0006-lacre-e-validade-do-comprovante.md) | ✅ |
| E4 | Como construir o lado A2A? | [ADR-0007](../adr/0007-lado-a2a-do-agente.md) | ✅ |
| E5 | Onde guardar os pedidos? | [ADR-0008](../adr/0008-onde-guardar-pedidos.md) | ✅ |
| E5 | E se o comprovante vencer? | [ADR-0009](../adr/0009-comprovante-vencido.md) | ✅ |
| E5 | E se as alternativas mudarem? | [ADR-0010](../adr/0010-alternativa-ocupada-antes-da-resposta.md) | ✅ |

## Pendências abertas
| Pendência | Quando |
|---|---|
| Conexão cortada em 2 ocasiões nos testes, sem causa identificada ([detalhe](aceite.md#observações)) | aceita como pendência; seguir observando |
| 1 teste falhou uma vez sem ser identificado e 1 conexão foi recusada ([detalhe](aceite.md#observações)) | informado; [medições](aceite.md#as-falhas-afetam-a-entrega-ou-a-segurança-2026-11-28) feitas, causa em aberto |
| Consulta a falhas conhecidas das bibliotecas: não feita, por decisão do responsável (tempo) | antes de uso real |
| Limpeza dos pedidos antigos na gaveta | uso real (fora desta entrega) |

## Combinado de autonomia
Construção sem acompanhamento até o fim da **E6** (ADR-0007 confirmado). Sem publicação.

# ADR-0010: Se as opções mudarem, conferir de novo e perguntar outra vez

- **Situação:** aceita
- **Data:** 2026-11-27

## Entenda o conceito
A lista de alternativas é uma **foto** do momento da pergunta. Até a resposta chegar, a realidade pode mudar.
Isso é decidir com **informação desatualizada**.

```mermaid
sequenceDiagram
    participant A as Marty
    participant E as Especialista
    participant B as Jennifer
    A->>E: quero uma sala ocupada
    E-->>A: alternativas: Fusca, Mirante
    B->>E: reserva a Fusca
    A->>E: escolho a Fusca
    E-->>A: as opções mudaram: Mirante?
```

## O que precisa ser feito
Conferir a disponibilidade **no momento de reservar**, e não confiar na foto antiga.

## Por que isso é um problema
Sem nova conferência, duas pessoas poderiam ficar com a mesma sala no mesmo horário. Isso quebra uma regra de uso.

## Resolver ou não?
Resolver.

## Opções
| Opção | Prós | Contras |
|---|---|---|
| **Conferir de novo e perguntar outra vez** | O cliente decide com a lista atual | Pode exigir mais uma ida e volta |
| Falhar o pedido | Mais simples | O cliente recomeça, mesmo havendo outras salas |
| Segurar as alternativas durante a pausa | A escolha fica garantida | Bloqueia salas sem uso e obriga o especialista a guardar estado |

## Decisão
O especialista confere de novo. Se houver opções, pergunta outra vez. Se não houver, devolve erro.
Quem decide é o **especialista**. O agente só repassa.

## Evidência (protótipo com salas fictícias)
| Antes da resposta... | Resultado |
|---|---|
| A sala escolhida foi ocupada | Perguntou de novo, sem reservar |
| **Outra** opção foi ocupada, e a escolhida continuou livre | **Também** perguntou de novo |
| Todas foram ocupadas | Erro "Sem alternativas disponiveis no intervalo" |
| Sobrou uma opção diferente | Perguntou de novo, com essa única opção |

## Consequências
- A biblioteca pergunta de novo **sempre que a lista muda**, mesmo que a escolha continue livre. É cauteloso, com o custo de mais uma resposta.
- A nova pergunta traz um comprovante novo. O agente precisa **substituir** o antigo.
- O desafio deixa de fora duas reservas criadas no mesmo instante (concorrência). Esse caso não é tratado.

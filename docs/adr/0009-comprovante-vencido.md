# ADR-0009: Comprovante vencido encerra o pedido como falho

- **Situação:** aceita (escolha delegada, com o critério "a que aumentar menos o tempo de resposta")
- **Data:** 2026-11-27

## Entenda o conceito
O pedido pausado (no agente) e o comprovante (do especialista) têm vidas diferentes.
A ficha pode continuar aberta na gaveta enquanto o envelope grampeado nela **já venceu**.

## O que precisa ser feito
Definir o que acontece quando o cliente responde depois dos 10 minutos.

## Por que isso é um problema
O especialista recusa o comprovante. Se ninguém tratar isso, o pedido pode ficar preso ou terminar com um erro confuso.

## Resolver ou não?
Vale resolver. Demorar mais de 10 minutos é uma situação normal.

## Opções
| Opção | Prós | Contras |
|---|---|---|
| **A. Encerrar como falho e explicar** | Um caminho simples e previsível | O cliente precisa refazer o pedido |
| B. Refazer a consulta e perguntar de novo | O cliente não redigita o pedido | Mais situações para construir e testar |

### Ter mais caminhos para construir e testar é um problema?
Não impede nada. O custo é: mais código, mais testes e mais lugares onde um defeito pode se esconder.

### Qual aumenta menos o tempo de resposta?
**Dentro do prazo, não há diferença.** A diferença só aparece quando o comprovante vence.

| Ao responder com o comprovante vencido | A | B |
|---|---|---|
| Conversas do agente com o especialista nessa resposta | 1 | 2 |
| O que o cliente recebe | aviso de falha | uma nova pergunta |
| O que falta para reservar | fazer um novo pedido e, se houver conflito, escolher | escolher |

Pelo critério definido (**tempo de cada resposta**), A é a mais rápida, porque faz uma conversa interna a menos.
O tempo em milissegundos não foi medido.
Se o critério fosse o **trabalho total do cliente até conseguir a sala**, B poderia levar vantagem, por poupar uma mensagem.

Há um segundo motivo para A: o especialista dá **a mesma recusa** para comprovante vencido e para comprovante inválido.
O agente não pode abrir o comprovante para descobrir a diferença. Com B, ele tentaria de novo também em casos suspeitos.

## Decisão
**Opção A.** O pedido termina como `FAILED`, com uma mensagem dizendo que o comprovante venceu ou não é válido
e que é preciso fazer um novo pedido.

# ADR-0013: O que o agente faz nas situações que o desafio não descreve

- **Situação:** aceita (tomada durante o trabalho autônomo; aprovada na revisão de 2026-11-27)
- **Data:** 2026-11-27

## Entenda o conceito
Um contrato descreve o caminho esperado. O sistema também recebe o **inesperado**, e precisa fazer alguma coisa.
Se ninguém decidir o que é, quem decide é o acaso (ou a biblioteca).

## O que precisava ser feito
Definir respostas para situações sem regra no desafio.

## Por que isso é um problema
Um dos casos causava dano: ao recusar a operação **cancelar** do jeito indicado pela estrutura da biblioteca,
o pedido pausado era **marcado como falho**. Bastava pedir o cancelamento para destruí-lo.

## Decisões e preço de cada uma
A regra usada: **na dúvida, não executar ações e não expor dados.**

| Situação | O que o agente faz | O que se perde |
|---|---|---|
| Pedido fora do formato | Falha, mostrando o formato certo | Não há como corrigir no mesmo pedido |
| Texto qualquer durante a pausa | Continua pausado e repete as alternativas | Não explica o erro (a linha precisa ser exata) |
| Especialista fora do ar | Falha e orienta conferir a disponibilidade | Não tenta de novo sozinho, mesmo quando seria seguro |
| Cancelar pela operação própria do A2A | Recusa na entrada, sem tocar no pedido | Para desistir, só com `escolha=recusar` |
| Listar todos os pedidos | Devolve lista vazia | Não há listagem. Sem identificação, ela revelaria pedidos alheios |
| Chamada vinda de página de outro endereço | Bloqueia (`403`) quando o agente é só local | Proteção da própria máquina; não substitui a identificação de usuários |
| Duas respostas simultâneas | No teste, uma única reserva foi criada | Testado apenas com duas respostas |

## Dois ajustes na biblioteca MCP, do lado do agente
| Ajuste | Motivo |
|---|---|
| Declarar apenas a capacidade de responder perguntas **em formulário** | A biblioteca só a declara junto de uma resposta automática, e inclui também o modo por endereço (*url*) |
| Dar um número único a cada chamada | A biblioteca recomeça a contagem a cada conexão, e a segunda chamada poderia repetir o número da primeira |

Os dois dependem de **partes internas** da biblioteca. Com a versão travada, o comportamento se mantém.
**Ao atualizar a biblioteca, é obrigatório rodar `testes/test_agente.py`**, que confere os dois pontos.

## Forma de conversar com o especialista
O agente abre uma conexão para cada passo e consulta a lista de ferramentas antes de chamar.
São mais chamadas, em troca de não depender de uma conexão antiga.

## Limite conhecido: a gaveta só cresce
Os pedidos encerrados não são apagados, e o arquivo inteiro é regravado a cada mudança.
Com o acúmulo, a tendência é o agente ficar mais lento. Para uso contínuo, será preciso uma regra de limpeza.
Não foi medido com milhares de pedidos.

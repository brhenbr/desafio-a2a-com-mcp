# ADR-0005: Usar o mecanismo pronto de pergunta de volta

- **Situação:** aceita
- **Data:** 2026-11-27

## Entenda o conceito
No MCP deste desafio, o especialista em salas **só responde**. Ele nunca inicia uma conversa.
Quando precisa de uma informação, ele **encerra a resposta com uma pergunta** e entrega um comprovante.
Quem pediu volta depois, com uma chamada nova que leva a resposta e o comprovante.
O nome desse vaivém é **MRTR**.

Pense em um cartório: o atendente não telefona para você. Ele devolve o protocolo dizendo o que falta,
e você volta ao balcão com o protocolo e o documento.

## O que precisa ser feito
Quando a sala estiver ocupada, montar a pergunta, entregar o comprovante e, na volta, saber continuar de onde parou.

## Por que isso é um problema
O especialista não guarda nada entre as duas visitas. Tudo o que for preciso para continuar tem de estar na volta.
Um erro aqui quebra a parte mais avaliada do desafio.

## Resolver ou não?
É obrigatório. A escolha é apenas **como** fazer.

## Opções
| Opção | Prós | Contras |
|---|---|---|
| **Mecanismo pronto da biblioteca** | Já testado; menos código nosso; segue o formato dos exemplos do desafio | Menos controle; precisamos nos adaptar ao comportamento dele; uma versão nova pode mudá-lo |
| Mecanismo próprio | Controle total do comportamento | Mais código e testes; mais chance de falha de segurança |

## Decisão
Usar o mecanismo pronto, com a versão da biblioteca travada (`mcp` 2.3.0).

## Consequências
- O nome interno da pergunta é escolhido pela biblioteca. O desafio aceita qualquer nome.
- O comportamento quando as opções mudam também é o da biblioteca (ver [ADR-0010](0010-alternativa-ocupada-antes-da-resposta.md)).

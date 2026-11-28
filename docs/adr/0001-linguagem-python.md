# ADR-0001: Construir em Python

- **Situação:** aceita
- **Data:** 2026-11-27

## Contexto
O enunciado aceita Python ou TypeScript, sem efeito na nota. O corretor automático é escrito em Python.

## Decisão
Os dois programas (servidor MCP e agente) serão escritos em Python. A conversa MCP usa a biblioteca oficial `mcp`.

## Evidência
Teste feito antes de construir, com Python 3.14.6 e `mcp` 2.3.0, em um protótipo descartável.

| Situação testada | Resultado |
|---|---|
| Pedido que não precisa de pergunta | Concluído direto |
| Pedido que precisa de pergunta | Devolveu a pergunta e o comprovante lacrado |
| Quem pede não sabe responder perguntas | Recusado (`-32021`, HTTP 400) |
| Pedido sem o bloco de identificação obrigatório | Recusado (`-32602`, HTTP 400) |
| Comprovante com um caractere trocado | Recusado (`-32602`) |
| Comprovante usado com um pedido diferente | Recusado (`-32602`) |
| Resposta enviada após reiniciar o programa | Concluído |
| Usuário recusa as opções | Concluído sem erro |
| Resposta fora das opções oferecidas | Devolvido como erro de execução |

Também foi instalada a `a2a-sdk` 1.3.1. Ela **não** foi testada: usá-la ou não é uma decisão futura.

## Consequências
- O projeto inteiro usa uma só linguagem.
- Os exemplos do desafio têm o formato que a biblioteca Python produz.
- Boa parte da proteção do comprovante vem pronta na biblioteca.

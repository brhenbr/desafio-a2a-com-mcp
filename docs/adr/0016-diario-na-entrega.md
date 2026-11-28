# ADR-0016: Publicar o diário do aluno

- **Situação:** aceita. Substitui, no [ADR-0003](0003-o-que-e-publicado.md), a regra de manter o diário local
- **Data:** 2026-11-28

## Entenda o conceito
Uma decisão pode mudar quando muda o que se sabe. Em vez de reescrever o registro antigo, cria-se um novo,
que diz o que substitui. Assim fica visível **o que mudou e por quê**.

## Contexto
O diário foi criado como material pessoal de estudo. Depois de lê-lo, o responsável avaliou que ele
pode ajudar outras pessoas.

## Opções
| Opção | Prós | Contras |
|---|---|---|
| Manter local | Pode ser escrito sem pensar em outros leitores | Não ajuda ninguém além do autor do projeto; sem cópia no GitHub |
| **Publicar, com revisão** | Compartilha o aprendizado e ganha cópia no GitHub | Exige revisar dados pessoais, atualizar o que envelheceu e declarar a autoria |

## Decisão
Publicar em `docs/diario/`, dentro da documentação, sem criar outra pasta na raiz.
O texto foi revisado: atualização do registro sobre a conexão cortada, ajuste para leitores em geral
e aviso de que foi escrito pelo Claude Code.

## Consequências
Os registros novos do diário passam a ser públicos. Eles não devem conter dados pessoais.

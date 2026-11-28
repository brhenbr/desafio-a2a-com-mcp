# ADR-0003: O que é publicado e o que fica local

- **Situação:** aceita; a regra sobre o diário foi substituída pelo [ADR-0016](0016-diario-na-entrega.md)
- **Data:** 2026-11-27

## Contexto
O repositório da entrega é público.

## Decisão

| Material | Destino |
|---|---|
| Código, README, ADRs, desenhos e manual do produto | Publicados |
| Controle do projeto (`docs/projeto/`) | Publicado |
| Diário do aluno (`diario/`) | Somente local, ignorado pelo Git |
| Enunciado em PDF | Somente local |
| Senha do comprovante (`REQUEST_STATE_SECRET`) | Somente local, nunca no código |

## Consequências
- O diário **não tem cópia no GitHub**. A cópia de segurança dele precisa ser feita à parte.
- O manual do produto é escrito no fim do projeto, antes da publicação.

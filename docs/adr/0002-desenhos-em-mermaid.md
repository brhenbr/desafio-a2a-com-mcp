# ADR-0002: Desenhos em Mermaid

- **Situação:** aceita
- **Data:** 2026-11-27

## Contexto
Os desenhos são parte central do entendimento do sistema e precisam acompanhar o projeto.

## Decisão
Os desenhos são escritos em Mermaid, dentro de arquivos de texto em `docs/diagramas/`.
São usados C4 (contexto, contêineres e componentes), diagrama de estados e diagrama de sequência.

Os desenhos C4 seguem os níveis do C4, mas são montados com o fluxograma comum do Mermaid,
porque o modo C4 próprio do Mermaid é experimental e oferece pouco controle do posicionamento.

## Consequências
- O GitHub mostra os desenhos como imagem.
- As mudanças nos desenhos ficam no histórico, junto com o resto do projeto.
- Há menos controle sobre a posição dos elementos do que em uma ferramenta de desenho.

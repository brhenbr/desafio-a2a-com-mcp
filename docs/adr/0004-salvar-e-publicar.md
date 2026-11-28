# ADR-0004: Salvar aos poucos, publicar só no final

- **Situação:** aceita
- **Data:** 2026-11-27

## Decisão
O trabalho é salvo em pequenos passos no computador local (*commits*), direto na linha principal (`main`).
Há uma única publicação (*push*) no final do projeto, depois da aprovação.

## Consequências
- O histórico mostra a ordem de construção.
- Até a publicação, o trabalho novo existe **somente neste computador**.

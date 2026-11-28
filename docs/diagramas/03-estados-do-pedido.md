# Vida de um pedido (Task)

```mermaid
stateDiagram-v2
    direction TB
    state "SUBMITTED (recebido)" as S
    state "WORKING (em processamento)" as W
    state "INPUT_REQUIRED (aguardando escolha)" as I
    state "COMPLETED (reservado)" as C
    state "FAILED (falhou)" as F
    state "CANCELED (cancelado)" as X

    [*] --> S : novo pedido
    S --> W
    S --> F : interrompido por reinício
    W --> C : reserva criada
    W --> F : erro ou interrupção
    W --> I : precisa de escolha (primeira vez ou lista mudou)
    I --> I : escolha fora da lista
    I --> W : escolha válida ou recusa
    W --> X : recusa confirmada
    C --> [*]
    F --> [*]
    X --> [*]
```

(Os nomes oficiais começam com `TASK_STATE_`.)

**Como ler**
- `WORKING` leva a `FAILED` quando há erro de regra, formato inválido, comprovante recusado, especialista fora do ar ou reinício.
- `INPUT_REQUIRED` é uma **pausa**: o pedido continua vivo.
- `COMPLETED`, `FAILED` e `CANCELED` são **finais**: o pedido não sai deles, e novas mensagens são recusadas.
- Na recusa, o pedido passa por `WORKING`: o agente avisa o especialista antes de cancelar.
- Comprovante vencido leva a `FAILED` ([ADR-0009](../adr/0009-comprovante-vencido.md)). Isso só é descoberto quando o cliente responde.
- Se as alternativas mudaram, o pedido volta a pausar com a lista nova ([ADR-0010](../adr/0010-alternativa-ocupada-antes-da-resposta.md)).

# A ponte: sala ocupada

```mermaid
sequenceDiagram
    autonumber
    participant A as Assistente
    participant G as Agente
    participant E as Especialista

    A->>G: reservar a Garagem às 14h
    Note over G: abre o pedido (Task)
    G->>E: o que você sabe fazer? qual é a política?
    E-->>G: ferramentas e versão da política
    G->>E: chamada nº 1: reservar a Garagem às 14h
    E-->>G: preciso de uma escolha + comprovante lacrado
    Note over E: encerra a resposta e<br/>não guarda nada sobre ela
    Note over G: pausa o pedido e<br/>guarda o comprovante nele
    G-->>A: alternativas: sala-fusca, sala-mirante

    Note over A,E: pode passar um tempo

    A->>G: escolha=sala-fusca (citando o pedido)
    Note over G: recupera o comprovante<br/>daquele pedido
    G->>E: o que você sabe fazer?
    E-->>G: ferramentas
    G->>E: chamada nº 2: mesmo pedido + escolha + comprovante intacto
    Note over E: confere o lacre e reserva
    E-->>G: reserva criada
    G-->>A: pedido concluído, com os dados da reserva
```

**Onde está a ponte:** no momento em que a pergunta do especialista vira uma pausa do pedido (depois da chamada nº 1),
e no momento em que o comprovante volta, sem alteração, junto com a escolha (chamada nº 2).
No código, os dois pontos estão marcados com `>>>` em `agente/agente_salas/ponte.py`.
O comprovante **nunca** chega ao Assistente.

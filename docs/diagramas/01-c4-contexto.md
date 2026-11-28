# C4 nível 1: contexto

```mermaid
flowchart TB
    pessoa(["<b>Colaborador</b><br/>[Pessoa]<br/>Precisa de uma sala"])
    assistente["<b>Assistente da empresa</b><br/>[Sistema externo]<br/>Qualquer outro agente"]
    central["<b>Central de Salas</b><br/>[Sistema]<br/>Reserva as salas da Hill Valley Tech"]

    pessoa -- "pede uma sala" --> assistente
    assistente -- "faz o pedido e responde perguntas<br/>[A2A]" --> central

    classDef pessoa fill:#08427b,color:#fff,stroke:#052e56
    classDef sistema fill:#1168bd,color:#fff,stroke:#0b4884
    classDef externo fill:#6b6b6b,color:#fff,stroke:#4a4a4a
    class pessoa pessoa
    class central sistema
    class assistente externo
```

**Como ler:** quem fala com a Central de Salas é outro agente, e não a pessoa diretamente.
Nos testes do desafio, esse papel é do corretor automático.

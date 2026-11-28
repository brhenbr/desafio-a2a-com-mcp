# C4 nível 2: contêineres

```mermaid
flowchart TB
    assistente["<b>Assistente da empresa</b><br/>[Sistema externo]"]

    subgraph central["Central de Salas"]
        direction TB
        agente["<b>Agente</b><br/>[Programa Python · porta 7300]<br/>Traduz entre os dois protocolos<br/>Guarda os pedidos em andamento<br/>Não conhece as regras das salas"]
        mcp["<b>Especialista em salas</b><br/>[Servidor MCP em Python · porta 7301]<br/>Aplica as regras, cria reservas<br/>e propõe alternativas"]
        dados[("<b>Dados iniciais</b><br/>[Arquivos prontos]<br/>salas, reservas e política")]
        gaveta[("<b>Pedidos</b><br/>[Arquivo local]<br/>fichas e comprovantes")]
    end

    assistente -- "quem é você? quero reservar.<br/>como está meu pedido?<br/>[A2A]" --> agente
    agente -- "o que você sabe fazer?<br/>execute isto<br/>[MCP]" --> mcp
    mcp -- "lê" --> dados
    agente -- "grava e lê" --> gaveta

    classDef conteiner fill:#438dd5,color:#fff,stroke:#2e6295
    classDef externo fill:#6b6b6b,color:#fff,stroke:#4a4a4a
    class agente,mcp,dados,gaveta conteiner
    class assistente externo
```

**Como ler**
- As setas mostram quem **inicia** a conversa. A resposta volta pelo mesmo caminho. O especialista nunca inicia uma conversa.
- O agente tem dois lados: por fora, atende outros agentes (A2A). Por dentro, é cliente do especialista (MCP).
- As reservas novas ficam na memória do especialista. Os arquivos iniciais não são alterados.

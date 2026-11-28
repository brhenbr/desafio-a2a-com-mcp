# C4 nível 3: componentes

## Por dentro do agente (`agente/agente_salas/`)

```mermaid
flowchart TB
    assistente["Assistente da empresa"]
    subgraph agente["Agente"]
        vitrine["<b>Vitrine</b> (vitrine.py)<br/>cartão, entrada A2A<br/>e proteções"]
        ponte["<b>Ponte</b> (ponte.py)<br/>decide a situação<br/>de cada pedido"]
        comandos["<b>Comandos</b> (comandos.py)<br/>lê os dois formatos fixos"]
        gaveta["<b>Gaveta</b> (armazenamento.py)<br/>fichas e área privada"]
        cliente["<b>Cliente do especialista</b><br/>(especialista.py)"]
    end
    arquivo[("pedidos.json")]
    especialista["Especialista em salas"]

    assistente --> vitrine --> ponte
    ponte --> comandos
    ponte --> gaveta --> arquivo
    vitrine -- "consulta de pedidos" --> gaveta
    ponte --> cliente -- "MCP" --> especialista
```

## Por dentro do especialista (`servidor-mcp/central_salas/`)

```mermaid
flowchart TB
    agente["Agente"]
    subgraph esp["Especialista em salas"]
        registro["<b>Registro</b> (registro.py)<br/>anota cada pedido"]
        conversa["<b>Conversa MCP</b> (servidor.py)<br/>ferramentas, recurso, pergunta<br/>e lacre do comprovante"]
        regras["<b>Regras das salas</b> (dominio.py)<br/>validações, conflitos,<br/>alternativas e reservas"]
    end
    dados[("dados/")]

    agente --> registro --> conversa --> regras --> dados
```

**Como ler:** em cada desenho, só uma peça fala o protocolo com o outro programa.
O arquivo `rede.py`, presente nos dois, cuida dos endereços onde cada um atende.

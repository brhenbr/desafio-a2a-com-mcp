# 03 · Construindo o especialista em salas

*2026-11-27 · etapas 1 e 2*

## Separar a regra da conversa
O especialista tem duas partes:

```mermaid
flowchart LR
    C["Conversa MCP<br/>(servidor.py)<br/>como perguntar e responder"] --> R["Regras das salas<br/>(dominio.py)<br/>o que é permitido"]
    R --> D[("salas, reservas<br/>e política")]
```

A seta tem um sentido só: as regras **não sabem** que o MCP existe.
Se amanhã o protocolo mudar, as regras continuam as mesmas.

## "Passou no teste" não é o mesmo que "está certo"
O jeito mais direto de montar a pergunta de volta tinha dois furos, e um deles era grave:
a pessoa **recusava**, a sala original ficava livre e o sistema **reservava mesmo assim**.

O corretor automático não testa essa situação. Ela apareceu ao perguntar:
**"e se o mundo mudar entre a pergunta e a resposta?"** (ADR-0012).

**Regra para levar:** um consentimento vale para o que foi perguntado. Na dúvida, **não** execute a ação.

## Conferir duas vezes, no momento certo
A disponibilidade é conferida ao perguntar e **outra vez ao gravar**.
A primeira serve para informar; a segunda, para decidir.

## Desempenho: medir antes de explicar
As mesmas 20 verificações levaram 45 segundos usando o nome `localhost` e 0,2 segundo usando o número `127.0.0.1`.
O apelido `localhost` leva a dois endereços, e o programa só atendia em um.
Ao atender nos dois, o tempo caiu para 0,2 segundo.

**Regra para levar:** antes de culpar o programa pela lentidão, olhe o **caminho** da mensagem.

## O diário de bordo do sistema (*log*)
O especialista anota cada pedido que recebe: o que foi pedido, o número da chamada e o código de rastreio.
É por essas anotações que dá para **provar** o que aconteceu, por exemplo que a segunda chamada tem outro número.

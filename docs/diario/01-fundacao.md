# 01 · O que estamos construindo e as primeiras ideias

*2026-11-27*

## O projeto em uma analogia
Pense em um prédio com uma **recepcionista** e um **zelador das salas**.

- O **zelador** (servidor MCP) conhece as salas e as regras. Só ele decide.
- A **recepcionista** (agente) atende quem chega, leva o pedido ao zelador e traz a resposta. Ela não decide nada sobre salas.
- Quem chega é **outro assistente** da empresa.

```mermaid
flowchart LR
    V["Outro assistente"] -- A2A --> R["Recepcionista<br/>(agente)"]
    R -- MCP --> Z["Zelador<br/>(servidor MCP)"]
```

## Dois protocolos, dois sentidos
Um protocolo é um acordo sobre como conversar.

| | MCP | A2A |
|---|---|---|
| Liga | um agente às suas **ferramentas** | um agente a **outro agente** |
| Ideia central | "o que você sabe fazer? faça isto" | "tome este pedido e me diga em que pé está" |
| No nosso desenho | por dentro | por fora |

A frase do desafio, "profundidade por dentro e alcance por fora", é isto: o MCP dá capacidades ao agente,
e o A2A permite que outros o encontrem e o usem.

## Conversa sem memória (*stateless*)
Neste desafio, nenhum lado pode supor que o outro se lembra da conversa anterior.
No MCP, cada mensagem precisa se identificar de novo: que versão fala e o que sabe fazer.
No A2A, quem quer continuar um assunto cita o número do pedido.

É como um guichê em que o atendente troca a cada visita. Quem quiser continuar um assunto precisa trazer um papel.

**Por que isso é útil:** o assunto não depende de uma ligação aberta, nem da memória de quem atendeu antes.

## Os dois "papéis" que permitem continuar um assunto

| | Comprovante (`requestState`) | Pedido (`Task`) |
|---|---|---|
| Protocolo | MCP | A2A |
| Onde as informações ficam | **no próprio papel**, que vai com quem pediu | **no atendente**, em uma ficha |
| O que o outro lado leva | o comprovante inteiro | só o número do pedido |
| Analogia | um formulário preenchido, em envelope lacrado | um número de protocolo |

A ponte junta os dois: a recepcionista grampeia o **envelope lacrado** do zelador na ficha daquele **número de protocolo**.

## Perguntar de volta, sem esperar na linha
O jeito intuitivo seria o zelador ficar esperando na linha. Aqui isso não existe.
Ele responde "não posso concluir, preciso disto, leve este envelope" e encerra.
A resposta chega depois, como uma **chamada nova** (com número novo) que traz o envelope de volta.
Essa troca em várias idas e voltas é o que a sigla **MRTR** nomeia.

## Por que desconfiar do envelope
Ele passa pelas mãos de quem pediu. Alguém poderia tentar trocar a sala ou o horário.
Por isso é **lacrado**: dá para carregar, mas não para alterar sem que se perceba.
Ele também tem **validade**.

**Cuidado:** o lacre garante que o conteúdo não mudou. Ele sozinho não prova **quem** está entregando o envelope.
Neste desafio não há identificação de usuários (está fora do escopo).

## Testar o maior risco primeiro
Antes de construir, montamos um protótipo descartável e **atacamos** a pergunta de volta:
alteramos o envelope, trocamos o pedido que ia junto e reiniciamos o serviço.
As duas fraudes foram recusadas, e o envelope legítimo continuou valendo depois do reinício.

**Lição de desenho:** quando o projeto depende de uma peça que você nunca usou, teste essa peça antes de construir em volta dela.
Ler que ela funciona não é o mesmo que ver.

Achado do teste: a biblioteca já entrega o envelope **cifrado**. Ou seja, além de não poder ser alterado,
o conteúdo também não pode ser lido. O desafio só exige o lacre.
Ela também já **prende o envelope ao pedido original**: usado com outro pedido, é recusado.

## O que é um ADR
Um registro curto de uma decisão: contexto, escolha e consequências.
Ele serve para que, no futuro, ninguém precise adivinhar **por que** algo é assim.

## Épico e história
- **Épico:** um grande bloco do trabalho (por exemplo, "A ponte").
- **História:** um pedaço pequeno, que dá para testar (por exemplo, "cancelar quando o usuário recusa").

Ligar cada história a um teste evita o "está quase pronto": ou o teste passa, ou não passa.

# 04 · O agente e a ponte

*2026-11-27 · etapas 3, 4 e 5*

## O agente é um tradutor
Ele não sabe o que é uma sala ocupada. Ele só traduz situações de um protocolo para o outro.

| O especialista diz (MCP) | O agente diz (A2A) |
|---|---|
| "preciso de uma escolha" (`input_required`) | pedido **pausado** (`INPUT_REQUIRED`) |
| "reservado" | pedido **concluído**, com o resultado |
| "recusado, não reservei" | pedido **cancelado** |
| "erro" | pedido **falho**, com a mensagem |

Como as regras ficam em um lugar só, mudar uma regra de sala não exige mexer no agente.

## A ponte, em dois momentos

```mermaid
flowchart TB
    subgraph ida["IDA"]
        direction LR
        P["pergunta + envelope"] --> G["guarda o envelope<br/>na ficha do pedido"] --> A["anuncia a pausa"]
    end
    subgraph volta["VOLTA"]
        direction LR
        R["resposta + número do pedido"] --> B["busca a ficha"] --> E["nova chamada com<br/>o MESMO envelope"]
    end
    ida --> volta
```

**A ordem importa:** primeiro **guardar**, depois **anunciar**. Se fosse o contrário e o programa caísse entre os dois,
o cliente veria uma pergunta que o agente não conseguiria continuar.

## Duas áreas na gaveta
A ficha que o cliente vê e o envelope ficam **separados**. Em vez de lembrar de esconder o envelope
em cada resposta, ele nunca é colocado no lugar de onde as respostas saem.

**Para o desenho de sistemas:** é mais seguro **separar** um segredo do que **filtrá-lo** na saída.

## Falhar sem repetir
Se o agente desliga no meio de um pedido, ao voltar ele **não tenta de novo**. A reserva pode já ter sido feita.

Quando não se sabe se uma ação aconteceu, repetir pode **duplicá-la**. O caminho seguro é avisar e pedir conferência.
(Uma operação que pode ser repetida sem efeito extra é chamada de **idempotente**. A nossa reserva não tem
essa garantia formal.)

## O código de rastreio (`traceparent`)
É como o código de uma encomenda. O número principal (`trace-id`) acompanha o pedido por todos os sistemas.
Cada trecho do caminho recebe um número próprio (`span-id`).
Com ele, dá para juntar as anotações de dois programas diferentes e reconstruir a história de **um** pedido.

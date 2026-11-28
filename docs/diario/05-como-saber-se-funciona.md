# 05 · Como saber se funciona de verdade

*2026-11-27 · etapa 6*

## Camadas de prova

| Prova | Pergunta que responde |
|---|---|
| Corretor do desafio (36) | Cumpre o contrato visto de fora? |
| Roteiro do avaliador | Cumpre o que será conferido à mão, inclusive nos registros? |
| Testes próprios | E quando algo dá errado? |
| Cópia limpa, com outra versão do Python | Funciona fora da pasta e da configuração onde foi feito? |
| Teste de carga | Aguenta muitos pedidos? Em quanto tempo responde? |

## O corretor aprovou tudo, e ainda havia um defeito
As 36 verificações passaram na primeira execução completa. Depois, um teste próprio descobriu que a operação
**cancelar**, que nem fazia parte do desafio, **destruía** um pedido pausado.

**Lições**
- O corretor prova o que ele testa, e nada além.
- "Não suportamos essa função" também precisa ser testado. Recusar não pode causar dano.

## Para observar o meio do caminho: um gravador
O corretor vê o que entra e o que sai do agente. Para ver o que o agente diz ao especialista, colocamos um
**intermediário** que anota tudo e repassa.

```mermaid
flowchart LR
    T["teste"] --> A["agente"] --> G["gravador"] --> E["especialista"]
```

## Quando não se sabe a causa, diz-se que não se sabe
Uma conexão foi cortada durante os testes. Várias repetições não reproduziram o erro. Mais tarde, ele **voltou**,
em outro ponto. Depois disso, milhares de chamadas e dezenas de rodadas completas também não o reproduziram.
A causa continua desconhecida.

Não reproduzir **não** quer dizer que foi resolvido: a primeira rodada de repetições pareceu tranquila, e ele voltou.
O erro fica anotado como pendência, com os números das tentativas, para que alguém o reconheça se aparecer.
Também não se acrescentou uma repetição automática para escondê-lo.

## Guarde a saída inteira
Em outra ocasião, um teste falhou, e a saída tinha sido **cortada** para mostrar só o resumo. O nome do teste se perdeu.
Foram precisas muitas repetições, e a falha não voltou.

**Regra para levar:** ao executar testes, guarde o resultado completo. Resumir é para ler, não para registrar.

## Disputa de tempo: force, não espere
Para saber o que acontece quando duas respostas chegam juntas, repetir o teste dezenas de vezes diz pouco,
porque a sobreposição perigosa pode quase nunca ocorrer. Atrasamos de propósito uma das respostas e **forçamos**
a sobreposição. Assim deu para observar o comportamento: vale a primeira resposta.

## Onde se apoiar com cuidado
Em dois pontos, o agente mexe em **partes internas** da biblioteca, que o autor dela pode mudar sem aviso.
As proteções são duas: **travar a versão** e ter um **teste** que acusa se o comportamento mudar.

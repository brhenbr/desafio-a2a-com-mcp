# 02 · Decidir antes de construir

*2026-11-27*

## Por que tantas perguntas antes do código?
Quase todas as perguntas de desenho têm a mesma forma: **"e quando as coisas não acontecem como o esperado?"**

| Pergunta | O que pode dar errado | Registro |
|---|---|---|
| Onde guardar os pedidos? | O programa desliga | ADR-0008 |
| E se o comprovante vencer? | O cliente demora | ADR-0009 |
| E se a sala for ocupada? | O mundo muda enquanto se espera | ADR-0010 |

**Para usar em qualquer desenho de sistema:** sempre que houver uma **espera** entre duas ações, pergunte:
1. E se alguém **desligar** durante a espera?
2. E se a espera for **longa demais**?
3. E se a informação **envelhecer**?
4. E se a resposta chegar **duas vezes** ou **vier alterada**?

## Prós e contras: toda escolha tem um preço
- Guardar em arquivo ganha estabilidade e passa a ter dados no disco para proteger.
- Um prazo longo ganha conforto e aumenta a janela de uso indevido.

Quando dois objetivos puxam para lados opostos, como "mais seguro" e "mais estável",
vale dizer qual pesou mais e o que foi feito para compensar o outro.

## O critério muda a resposta
"Qual é mais rápido?" teve duas respostas: o tempo de **cada resposta** e o trabalho **total até conseguir a sala**.
Antes de comparar opções, vale definir **o que** está sendo medido.

## Duas peças corretas podem não se encaixar
A biblioteca do A2A segue uma regra: mensagem sem etiqueta de versão é da versão antiga.
O corretor do desafio não envia a etiqueta. Juntos, não funcionam.

Isso só apareceu porque imitamos **exatamente** o que o corretor envia.
**Lição:** teste a integração com as mensagens reais de quem vai usar o sistema.

## Pronto para cliente é mais do que passar no teste
O desafio deixa de fora, por exemplo, a identificação de usuários. Passar nas 36 verificações **não** significa
estar pronto para uso real. Escrever os limites é parte do desenho.

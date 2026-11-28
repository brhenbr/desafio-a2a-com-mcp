# ADR-0007: Biblioteca oficial do A2A, com um ajuste de versão na entrada

- **Situação:** proposta, aguardando confirmação do ajuste
- **Data:** 2026-11-27

## Entenda o conceito
O **A2A** é o acordo de conversa entre agentes. O nosso agente precisa se apresentar (cartão de identidade),
receber pedidos e informar o andamento de cada um.

Uma **biblioteca** é um conjunto de peças prontas que seguem esse acordo.
Um **cabeçalho** é uma etiqueta que vai por fora da mensagem. Aqui, a etiqueta `A2A-Version` diz qual versão do acordo está sendo usada.

## O que precisa ser feito
Escolher entre usar as peças prontas ou construir essa camada.
A condição combinada foi: usar a biblioteca oficial e, **se ela não cumprir o desafio, consultar antes de seguir**.

## Por que isso é um problema
O teste mostrou um choque:

- A biblioteca (`a2a-sdk` 1.3.1) entende que uma mensagem **sem a etiqueta** é da versão antiga (0.3) e a recusa.
- O corretor automático do desafio **não envia a etiqueta**.

Resultado: do jeito que vem, o agente recusaria os pedidos do corretor.
A biblioteca está seguindo a própria regra, descrita no código dela. Não se trata de um defeito.

## Resolver ou não?
Resolver é obrigatório: sem isso, as verificações que enviam pedidos pelo A2A falham.

## Opções
| Opção | Prós | Contras |
|---|---|---|
| **Biblioteca + ajuste na entrada (recomendada)**: sem etiqueta, assumir 1.0 | Ajuste pequeno e isolado; mantém o controle de estados e os formatos prontos | Contraria a regra de que "sem etiqueta é 0.3": um cliente antigo sem etiqueta seria tratado como 1.0 |
| Construir a camada | Controle total; sem dependência dessa biblioteca | Mais código e testes; garantir a aderência ao A2A passa a ser responsabilidade nossa |

## Decisão proposta
Biblioteca oficial com o ajuste. Uma etiqueta **enviada** é respeitada: quem declarar 0.3 continua sendo recusado.
O README explicará o ajuste e mostrará a evidência.

## Evidência (protótipo)
| Situação | Resultado |
|---|---|
| Sem etiqueta e sem ajuste | Recusado (`-32009`) |
| Sem etiqueta e com ajuste | Aceito |
| Etiqueta 0.3 e com ajuste | Recusado |
| Pausa, consulta, retomada e falha | Funcionaram |
| Mensagem a um pedido encerrado | Recusada |
| Pedido pausado, após reiniciar o agente, com armazenamento em arquivo | Consultado e retomado |

## Tratar um sistema antigo como atual é um problema?
Neste projeto, o risco é baixo. O agente só atende a versão 1.0, **com ou sem o ajuste**.
Além da etiqueta, a versão antiga usa outros nomes de operação e outro formato de mensagem.

| Sistema antigo simulado, sem etiqueta | Sem ajuste | Com ajuste |
|---|---|---|
| Operação com o nome antigo (`message/send`) | Recusado: operação não existe | Igual |
| Caso artificial: nome novo com conteúdo antigo | Recusado: versão não aceita | Recusado: formato inválido |

O que muda é o **motivo informado** em alguns casos de recusa, o que pode dificultar o diagnóstico.
Foram simulados apenas esses dois casos.

O ajuste deve ser reavaliado se o agente passar a atender mais de uma versão,
ou se uma versão futura mudar o significado de uma mensagem sem mudar o formato.

## Pontos para a construção
- No teste, a mensagem final de falha apareceu na situação do pedido, mas **não no histórico**.
  Como o desafio a exige no histórico, o agente terá de registrá-la ali.
- Na consulta de um pedido, o formato da resposta difere um pouco do exemplo do desafio.
  O código do corretor aceita as duas formas.

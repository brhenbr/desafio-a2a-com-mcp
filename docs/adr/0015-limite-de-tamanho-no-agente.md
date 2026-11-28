# ADR-0015: Limitar o tamanho dos pedidos ao agente

- **Situação:** aceita
- **Data:** 2026-11-28

## Entenda o conceito
Um ataque pode não tentar **invadir**, e sim **esgotar**: encher o disco ou ocupar o programa até ele parar de atender.
Isso se chama **negação de serviço**. A primeira defesa é limitar o tamanho do que se aceita receber.

## O que precisava ser feito
Impedir que o agente aceite pedidos muito maiores do que o necessário.

## Por que isso é um problema
Em um teste, o agente aceitou um pedido de **5 MB** e o arquivo de pedidos ficou com 5 MB.
Como o arquivo inteiro é regravado a cada mudança, a tendência é que envios grandes e repetidos
encham o disco e deixem o agente lento. Esse efeito acumulado não foi medido.

## Opções
| Opção | Prós | Contras |
|---|---|---|
| Não limitar | Nada a fazer | A falha continua |
| **Limitar o tamanho do pedido** | Correção pequena e isolada | Não impede muitos pedidos pequenos |
| Controlar também a quantidade de pedidos por origem | Cobre o excesso de chamadas | Sem identificação de usuários, é difícil saber quem é quem |

## Decisão
Limite de **64 KB** por pedido, conferido antes de processar ou gravar. O excesso é recusado com `413`.
O especialista já tinha um limite de cerca de 1 MB.

## Consequências e limites
- Um pedido legítimo, com poucas centenas de caracteres, fica muito abaixo do limite.
- **Continuam possíveis** muitos pedidos pequenos. A gaveta continua sem limpeza (ADR-0013).
- Em pedidos acima de 10 MB, o agente deixa de ler o restante, e o cliente pode ver a conexão cortada em vez do aviso.

## Evidência
`testes/test_agente.py` (envio de 5 MB, com e sem o tamanho declarado, e de 70 KB; envio de 30 KB aceito),
`testes/test_especialista.py` (limite do especialista) e o UAT-16.

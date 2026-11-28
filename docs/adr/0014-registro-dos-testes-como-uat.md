# ADR-0014: Registrar os testes como testes de aceitação

- **Situação:** aceita (pedida pelo responsável do produto)
- **Data:** 2026-11-27

## Entenda o conceito
- **Teste técnico:** verifica se uma peça ou uma regra do protocolo se comporta como deve.
- **Teste de aceitação (UAT):** verifica, na linguagem de quem usa, se o produto entrega o combinado,
  e termina com uma **aprovação** de quem é responsável por ele.

## O que precisava ser feito
Deixar registrado o que foi testado, de um modo que dê para ler sem saber programar.

## Por que isso é um problema
"Os testes passaram" não diz **o que** foi testado. E um registro escrito à mão pode se afastar do que de fato aconteceu.

## Opções
| Opção | Prós | Contras |
|---|---|---|
| Escrever o registro à mão | Texto livre | Pode divergir da execução; trabalhoso de repetir |
| **Gerar o registro a partir da execução** | O "obtido" vem da resposta real; dá para repetir | O texto é padronizado; o programa de teste também precisa estar certo |

## Decisão
Os cenários ficam em `testes/uat.py`, que gera `docs/uat/execucao.md`. O que depende de passos manuais ou de olhar a tela
fica em `docs/uat/manuais.md`. O campo de **aceitação fica em branco** até o responsável preenchê-lo.
Os registros são publicados junto com a documentação.

## Consequências
Quem executa não é quem aceita. Um cenário aprovado automaticamente ainda não está **aceito**.

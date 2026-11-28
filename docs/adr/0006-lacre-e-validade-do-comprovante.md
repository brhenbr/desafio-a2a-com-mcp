# ADR-0006: Lacre da biblioteca, com validade de 10 minutos

- **Situação:** aceita
- **Data:** 2026-11-27

## Entenda o conceito
O **comprovante** (`requestState`) guarda o que o especialista precisa para continuar o pedido.
Ele viaja com quem pediu e volta depois.

- **Assinar** é lacrar: dá para detectar qualquer alteração.
- **Cifrar** é pôr em um envelope opaco: além disso, não dá para ler.
- **Validade** é o prazo depois do qual o comprovante deixa de ser aceito.
- A **chave** é o segredo usado para lacrar e conferir. Quem a tem consegue fabricar comprovantes.

## O que precisa ser feito
Proteger o comprovante e escolher um prazo. O desafio exige um prazo de 5 a 30 minutos.

## Por que isso é um problema
O comprovante passa por mãos que não controlamos. Sem lacre, alguém poderia trocar a sala,
o horário ou o responsável, e o especialista acreditaria. Sem prazo, um comprovante copiado valeria para sempre.

## Resolver ou não?
Resolver é obrigatório.

## Opções para o prazo
| Prazo | Prós | Contras |
|---|---|---|
| 5 minutos | Menor janela para uso indevido | Quem demora precisa recomeçar |
| **10 minutos** | Equilíbrio entre tempo de resposta e exposição; é o padrão da biblioteca | Quem se ausentar por mais tempo recomeça |
| 30 minutos | Mais confortável para quem responde | Janela maior para uso indevido |

## Decisão
Usar a proteção da biblioteca, que **assina e cifra**, com validade de **10 minutos**.
A chave vem da variável `REQUEST_STATE_SECRET`, com pelo menos 32 bytes aleatórios, e nunca fica no código.

## Evidência (protótipo)
Foram recusados o comprovante alterado, o usado com outro pedido e o vencido (o vencimento foi testado com prazo de 1 segundo).
O comprovante legítimo continuou valendo depois de o programa reiniciar com a mesma chave.

## Limites
- O lacre não identifica **quem** apresenta o comprovante. Identificação de usuários está fora do escopo.
- O lacre sozinho não impede que o mesmo comprovante seja apresentado mais de uma vez dentro do prazo.
  A proteção contra reserva duplicada vem da conferência de conflito feita pelo especialista.
- Se a chave mudar, os comprovantes já emitidos deixam de valer.

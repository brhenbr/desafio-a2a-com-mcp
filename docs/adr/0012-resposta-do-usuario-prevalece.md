# ADR-0012: Na volta, a resposta do usuário vem em primeiro lugar

- **Situação:** aceita (complementa os ADRs 0005 e 0010)
- **Data:** 2026-11-27

## Entenda o conceito
No mecanismo da biblioteca, uma etapa roda **antes** da reserva e decide se há algo a perguntar.
Ela roda de novo **a cada volta**. Se, na volta, ela concluir que "não há o que perguntar",
a resposta que veio junto é **ignorada**.

## O que precisava ser feito
Garantir que a recusa e a escolha sejam sempre levadas em conta.

## Por que isso é um problema
Um protótipo, montado do jeito mais direto, mostrou dois erros:

| Na volta... | O que acontecia | Por que é grave |
|---|---|---|
| A sala **original** ficou livre e o usuário **recusou** | A original era **reservada** | Cria uma reserva que a pessoa recusou |
| As opções mudaram e o usuário **recusou** | Vinha uma **nova pergunta** | O desafio diz que recusar encerra sem reservar |

No primeiro caso, o mesmo valeria para uma escolha: a original seria reservada no lugar da sala escolhida.
Neste sistema, a original pode ficar livre quando o especialista reinicia,
porque as reservas novas existem só na memória.

## Resolver ou não?
Resolver. O sistema não pode fazer o contrário do que a pessoa respondeu.

## Opções
| Opção | Prós | Contras |
|---|---|---|
| **Ajustar a nossa etapa de decisão** | Mantém o mecanismo aprovado; correção pequena | Depende do comportamento da biblioteca (versão travada) |
| Abandonar o mecanismo pronto | Controle total | Reverte o ADR-0005 e traz mais código |

## Decisão
Quando for uma **volta** (há comprovante):
1. Se a pessoa **recusou**, encerra sem reservar, antes de qualquer outra conferência.
2. Caso contrário, a sala original **não** é reservada no lugar da escolha. Vale a lista de alternativas:
   se for a mesma da pergunta, a escolha é atendida. Se mudou, há nova pergunta (ADR-0010).

## Consequências
Se, na volta, não existir nenhuma alternativa, o resultado é "Sem alternativas disponiveis no intervalo",
mesmo que a sala original esteja livre. A pessoa pode fazer um novo pedido.

## Evidência
Testes próprios em `testes/test_especialista.py`.

# Testes de aceitação (UAT)

## O que são
Um **teste de aceitação** responde, em linguagem de quem usa: **"o produto faz o que foi combinado?"**
Cada cenário tem um objetivo, ações, o resultado esperado e o resultado obtido.

## Documentos
| Documento | Conteúdo |
|---|---|
| [Registro de execução](execucao.md) | UAT-01 a UAT-17: cada ação, o esperado e a resposta real do sistema |
| [Instalação e visual](manuais.md) | UAT-18 (instalação a partir de cópia limpa) e UAT-19 (desenhos) |

## Quem executou e quem aceita
Executar e **aceitar** são papéis diferentes. A execução foi automatizada, feita pelo Claude Code.
A aceitação cabe ao responsável pelo produto, depois de ler o registro.

| Papel | Quem | Data | Decisão |
|---|---|---|---|
| Execução | Claude Code | 2026-11-27 | UAT-01 a UAT-18 passaram; UAT-19 pendente |
| Aceitação | _(preencher)_ | _(preencher)_ | ☐ Aceito ☐ Aceito com ressalvas ☐ Não aceito |

**Ressalvas:** _(preencher)_

## Pontos para avaliar na aceitação
Os cenários passaram. Estes comportamentos aparecem no registro e merecem uma decisão consciente:

| Ponto | Onde ver | Contexto |
|---|---|---|
| Mensagens de regra chegam com o prefixo técnico `Error executing tool reservar_sala:` | UAT-07, UAT-08 | O prefixo vem da biblioteca. O desafio o aceita, e o agente repassa a mensagem sem alterar |
| Se as opções mudam, o sistema pergunta de novo | UAT-11 | Decisão do ADR-0010 |
| Depois do prazo, a pessoa refaz o pedido | UAT-12 | Decisão do ADR-0009 |
| Os desenhos ainda não foram conferidos | UAT-19 | Depende de olhar a tela |

## Como executar de novo
Instale os dois projetos (`uv sync` em `servidor-mcp/` e em `agente/`). Depois, na raiz:

```bash
python testes/uat.py docs/uat/execucao.md
```

Leva cerca de 12 minutos, porque o UAT-12 espera o prazo real do comprovante. Cada cenário sobe os dois programas do zero.

## O que estes testes não cobrem
- Uso por pessoas por meio de um assistente real. As mensagens são enviadas por programa.
- Grande volume de pedidos acumulados, uso por várias máquinas e segurança contra um invasor.
- O problema intermitente registrado nos [critérios de aceite](../projeto/aceite.md#observações):
  uma execução sem falhas não prova que ele foi resolvido.

As provas técnicas complementares estão em `testes/` e nos [critérios de aceite](../projeto/aceite.md).

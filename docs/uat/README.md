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
| Execução | Claude Code | 2026-11-27 | Ver o registro |
| Aceitação | _(preencher)_ | _(preencher)_ | ☐ Aceito ☐ Aceito com ressalvas ☐ Não aceito |

**Ressalvas:** _(preencher)_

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

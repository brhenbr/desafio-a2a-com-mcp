# Testes de aceitação que não são totalmente automáticos

## UAT-18 · Instalação a partir de uma cópia limpa

**Objetivo:** quem nunca viu o projeto consegue colocá-lo no ar seguindo só o README.

**Execução:** 2026-11-28, por Claude Code, no Windows com Python 3.14.6, sobre o commit `e38c74b` (identificado como `038fd52` quando o teste rodou; ver ADR-0017).
Um roteiro automatizado repetiu os comandos da seção "Como rodar" (variante Git Bash).

| # | Ação | Esperado | Obtido | |
|---|---|---|---|---|
| 1 | Clonar o repositório em uma pasta nova | Sem PDF, pedidos guardados ou instalação anterior | Nenhum deles presente | ✅ |
| 2 | Terminal 1: instalar, gerar a chave e subir o especialista | No ar na porta 7301 | No ar | ✅ |
| 3 | Terminal 2: instalar e subir o agente | No ar na porta 7300 | No ar | ✅ |
| 4 | Terminal 3: rodar o corretor | 36 verificações, saída 0 | 36 passaram, 0 falharam, saída 0 | ✅ |
| 5 | Procurar o código de rastreio do corretor no registro do especialista | Presente | Presente em 9 linhas | ✅ |
| 6 | Rodar os testes do projeto | Todos passam | Na 1ª execução, 28 de 29. Nas 14 seguintes, 29 de 29 | ⚠️ |
| 7 | Rodar o roteiro do avaliador (passos 2 a 13) | Sem falhas | Sem falhas | ✅ |
| 8 | Gerar a chave com o comando de PowerShell (execução de 2026-11-27) | Chave de 64 caracteres | 64 caracteres | ✅ |

**Resultado:** ✅ A instalação passou, com as ressalvas abaixo. ⚠️ Um teste do projeto falhou uma vez, sem ser
identificado ([detalhes](../projeto/aceite.md#observações)).

**Diferenças em relação ao uso real**
- A cópia veio do repositório **deste computador**, porque o trabalho ainda não foi publicado.
  O endereço de clone do README só poderá ser testado depois da publicação.
- A máquina já tinha o `uv`, o Python e peças baixadas anteriormente. Não foi testada uma máquina sem nada instalado.
- Os três "terminais" foram simulados por processos do mesmo roteiro.
- No PowerShell, só o comando da chave foi testado.
- O README foi completado depois desta execução com a saída do corretor obtida nela.

## UAT-19 · Desenhos exibidos como imagem

**Objetivo:** os desenhos podem ser vistos e entendidos.

**Situação:** ✅ **passou no VS Code.** Conferido pelo responsável em 2026-11-28: viu todos os desenhos e os
considerou bons. ⏳ Falta conferir no GitHub, depois da publicação.

**Histórico:** no VS Code, os desenhos começavam a carregar e falhavam, com a extensão Mermaid instalada.
A suspeita era a existência de dois desenhadores (o embutido no VS Code e a extensão
`bierner.markdown-mermaid`). **O que resolveu não foi informado**, então a causa não está confirmada.

| # | Ação | Esperado | Obtido | |
|---|---|---|---|---|
| 1 | Conferir os desenhos no VS Code | Exibidos e legíveis | Todos os existentes na conferência foram vistos e aprovados | ✅ |
| 2 | Conferir o desenho do [diário 07](../diario/07-pensar-como-um-invasor.md), criado depois dessa conferência | Exibido e legível | Aprovado pelo responsável em 2026-11-28 | ✅ |
| 3 | Depois da publicação, conferir os desenhos no GitHub | Exibidos e legíveis | | ☐ |

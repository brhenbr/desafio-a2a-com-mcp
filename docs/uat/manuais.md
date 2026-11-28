# Testes de aceitação que não são totalmente automáticos

## UAT-18 · Instalação a partir de uma cópia limpa

**Objetivo:** quem nunca viu o projeto consegue colocá-lo no ar seguindo só o README.

**Execução:** 2026-11-27, por Claude Code, no Windows com Python 3.14.6, sobre o commit `0c97591`.
Um roteiro automatizado repetiu os comandos da seção "Como rodar" (variante Git Bash).

| # | Ação | Esperado | Obtido | |
|---|---|---|---|---|
| 1 | Clonar o repositório em uma pasta nova | Sem diário, PDF, pedidos guardados ou instalação anterior | Nenhum deles presente | ✅ |
| 2 | Terminal 1: instalar, gerar a chave e subir o especialista | No ar na porta 7301 | No ar | ✅ |
| 3 | Terminal 2: instalar e subir o agente | No ar na porta 7300 | No ar | ✅ |
| 4 | Terminal 3: rodar o corretor | 36 verificações, saída 0 | 36 passaram, 0 falharam, saída 0 | ✅ |
| 5 | Procurar o código de rastreio do corretor no registro do especialista | Presente | Presente em 9 linhas | ✅ |
| 6 | Rodar os testes do projeto | Todos passam | 26 de 26 | ✅ |
| 7 | Rodar o roteiro do avaliador (passos 2 a 13) | Sem falhas | Sem falhas | ✅ |
| 8 | Gerar a chave com o comando de PowerShell | Chave de 64 caracteres | 64 caracteres | ✅ |

**Resultado:** ✅ Passou, com as ressalvas abaixo.

**Diferenças em relação ao uso real**
- A cópia veio do repositório **deste computador**, porque o trabalho ainda não foi publicado.
  O endereço de clone do README só poderá ser testado depois da publicação.
- A máquina já tinha o `uv`, o Python e peças baixadas anteriormente. Não foi testada uma máquina sem nada instalado.
- Os três "terminais" foram simulados por processos do mesmo roteiro.
- No PowerShell, só o comando da chave foi testado.
- O README foi completado depois desta execução com a saída do corretor obtida nela.

## UAT-19 · Desenhos exibidos como imagem

**Objetivo:** os desenhos podem ser vistos e entendidos.

**Situação:** ⏳ **pendente.** Depende de olhar a tela.

**Histórico:** no VS Code, os desenhos começavam a carregar e falhavam, com a extensão Mermaid instalada.

**Causa provável, ainda não confirmada:** o VS Code 1.148.0 traz um desenhador Mermaid **embutido**
(`mermaid-markdown-features`), e há também a extensão `bierner.markdown-mermaid` 1.32.1.
Os dois atuam na mesma visualização.

| # | Ação | Esperado | Obtido | |
|---|---|---|---|---|
| 1 | Desativar a extensão `Markdown Preview Mermaid Support` e recarregar o VS Code | — | | ☐ |
| 2 | Abrir `docs/diagramas/04-sequencia-da-ponte.md` e pressionar Ctrl+Shift+V | Desenho exibido | | ☐ |
| 3 | Conferir os desenhos 1, 2, 3 e 5 em `docs/diagramas/` | Exibidos e legíveis | | ☐ |
| 4 | Conferir os desenhos do `README.md`, do `docs/manual.md`, do controle e do ADR-0010 | Exibidos e legíveis | | ☐ |
| 5 | Depois da publicação, conferir os mesmos desenhos no GitHub | Exibidos e legíveis | | ☐ |

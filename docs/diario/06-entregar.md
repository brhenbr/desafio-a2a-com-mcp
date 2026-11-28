# 06 · Entregar é mais do que o código funcionar

*2026-11-27 · etapa 7*

## Cada documento tem um leitor

| Documento | Leitor | Pergunta que responde |
|---|---|---|
| README | quem vai avaliar ou instalar | "Como coloco no ar e onde está o principal?" |
| Manual | quem vai usar ou manter | "Como peço uma sala? O que faço se der erro?" |
| ADR | quem vai mudar o sistema | "Por que isto é assim?" |
| UAT | quem vai aprovar | "O produto faz o que foi combinado?" |
| Diário | quem está aprendendo | "Que ideias dá para levar para outro projeto?" |

## Teste de aceitação (UAT)

```mermaid
flowchart LR
    C["Cenário<br/>objetivo e ações"] --> E["Execução<br/>esperado x obtido"] --> A["Aceitação<br/>decisão do responsável"]
```

**Passar não é aceitar.** Um cenário pode passar, e o responsável ainda não gostar do comportamento.
Exemplo: a mensagem de erro chega com um pedaço técnico em inglês. O contrato permite. Se isso serve para o cliente, é uma decisão de quem responde pelo produto.

## A cópia limpa
O projeto pode funcionar só porque a sua máquina tem algo que ninguém mais tem: um arquivo esquecido, uma configuração antiga.
Clonar em uma pasta vazia e seguir **somente as instruções** revela essas dependências escondidas.

Mesmo assim, o teste teve limites: a máquina era a mesma e já tinha as ferramentas. Vale dizer isso no registro.

## Antes de publicar
Publicar é difícil de desfazer, porque outros podem copiar. A revisão procura:
- **segredos**, como a chave do comprovante;
- **dados pessoais** (neste projeto, um desenho usava o nome de uma pessoa real como personagem de exemplo);
- **caminhos** do seu computador;
- **links** que levam a lugar nenhum.

Uma armadilha: apagar algo em uma versão nova **não apaga** o que ficou nas versões anteriores do histórico.
E cada versão salva leva o nome e o e-mail configurados no Git.

Por isso a limpeza é feita **antes** de publicar. O GitHub oferece um endereço de e-mail privado
(terminado em `@users.noreply.github.com`) para assinar as versões. Configurá-lo **no começo** do projeto
evita ter de reescrever o histórico no final.

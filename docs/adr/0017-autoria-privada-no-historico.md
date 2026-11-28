# ADR-0017: Publicar o histórico sem dados pessoais

- **Situação:** aceita
- **Data:** 2026-11-28

## Entenda o conceito
O **histórico** é a sequência de todas as versões salvas. Cada versão leva uma **assinatura** (nome e e-mail)
e um **código** calculado a partir do conteúdo, da assinatura e da versão anterior.
Mudar qualquer um deles gera um código novo. Isso se chama **reescrever o histórico**.

## O que precisava ser feito
Retirar das versões ainda não publicadas o e-mail pessoal e o nome de uma pessoa real,
usado como personagem em um desenho antigo.

## Por que isso é um problema
O repositório é público. Corrigir só a versão atual não apaga o que está nas anteriores.
Depois de publicado, outras pessoas podem ter cópias, e desfazer deixa de ser garantido.

## Opções
| Opção | Prós | Contras |
|---|---|---|
| Publicar como estava | Nada a fazer | Os dados ficam no histórico público |
| **Reescrever antes de publicar** | Retira os dados das versões enviadas | Os códigos das versões mudam |
| Juntar tudo em uma única versão | Histórico simples | Perde a ordem de construção |

## Decisão
Reescrever somente as versões não publicadas, assinando com o endereço privado do GitHub
(`@users.noreply.github.com`) e o nome de usuário público. A versão inicial do desafio não foi alterada.
Neste projeto, o Git passou a usar esse endereço nas versões novas.

## Consequências
- Datas, mensagens e ordem das versões foram preservadas, e o conteúdo final ficou idêntico.
- Os códigos mudaram. As referências nos registros de teste foram atualizadas.
- O código testado como `038fd52` é o mesmo da versão `e38c74b`.
- Uma cópia do histórico antigo permanece **somente no computador local** e não é enviada ao publicar a linha principal.

## Evidência
Conferido após a reescrita: uma única assinatura nas versões a enviar; nenhum dos dados retirados em assinaturas,
mensagens ou arquivos dessas versões; mesmo conteúdo final; mesmas datas e mensagens.

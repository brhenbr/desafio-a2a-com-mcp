# 07 · Pensar como um invasor

## Seis perguntas para qualquer sistema

| Pergunta | O que ela procura |
|---|---|
| **Quem alcança?** | De onde dá para chegar até o sistema |
| **Quem é você?** | Se o sistema sabe quem está falando |
| **O que pode fazer?** | O que cada um consegue ver e mudar |
| **Quanto pode enviar?** | Se alguém consegue esgotar disco, memória ou tempo |
| **O que pode vazar?** | O que aparece em respostas, arquivos e registros |
| **Dá para saber quem fez?** | Se os registros permitem investigar |

## Fronteiras de confiança

```mermaid
flowchart LR
    X["Página de outro endereço"] -. bloqueada .-> A
    O["Outro programa<br/>no mesmo computador"] -- entra --> A["Agente"]
    O -- entra --> S["Especialista"]
    A --> S
```

Uma **fronteira de confiança** é a linha entre o que o sistema controla e o que ele não controla.
Tudo o que atravessa essa linha precisa ser tratado como suspeito.

Neste projeto, o acesso fica limitado ao próprio computador. Isso **reduz** quem alcança, mas não responde
"quem é você?": qualquer programa da mesma máquina entra.

## A falha que passou por todos os testes
Todas as verificações do desafio e todos os testes de aceitação passavam, e o agente aceitava um pedido
de **5 MB** e **guardava tudo** no arquivo. Ninguém tinha perguntado **"quanto pode enviar?"**.

A correção foi um limite de tamanho, conferido **antes** de processar ou gravar.
Um pedido legítimo tem poucas centenas de caracteres. O limite ficou em 64 KB, com bastante folga.

**Lições**
- Testes que confirmam o que o sistema **deve** fazer não mostram o que ele **não deveria** aceitar.
- Toda entrada precisa de um limite.
- Um limite resolve um ataque, não todos: muitos pedidos pequenos continuam possíveis.

## Limitar o acesso não é identificar
| Proteção | O que resolve | O que não resolve |
|---|---|---|
| Atender só o próprio computador | Acesso por outras máquinas | Outros programas da mesma máquina |
| Lacre no comprovante | Alteração do conteúdo | Quem está apresentando o comprovante |
| Número de pedido difícil de adivinhar | Chute | Quem descobriu o número |

**Declarar o que não foi protegido** faz parte do trabalho. É o que permite a outra pessoa decidir se pode usar o sistema.

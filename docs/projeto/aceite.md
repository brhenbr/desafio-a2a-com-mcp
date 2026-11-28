# Conferência dos critérios de aceite

Conferido em 2026-11-27.

Atualizado em 2026-11-28, depois do limite de tamanho. As linhas sobre o Python 3.10 e 3.14.6 com 26 testes
são da execução anterior a essa mudança.

## Como conferir de novo
Instale os dois projetos (`uv sync` em `servidor-mcp/` e em `agente/`). Depois, na raiz, com as portas 7300 e 7301 livres:

```bash
python testes/roteiro_avaliador.py                      # inclui o corretor (36 verificações)
cd testes && python -m unittest test_especialista test_agente
```

## Resultado geral
| Prova | Resultado |
|---|---|
| Corretor do desafio | 36 de 36 |
| Roteiro do avaliador, passos 2 a 13 | Sem falhas |
| Testes próprios | 29 de 29 (com 1 falha intermitente, ver Observações) |
| [Testes de aceitação](../uat/README.md) | UAT-01 a UAT-18 passaram; UAT-19 (desenhos) pendente |
| Cópia limpa do repositório com Python 3.10.19 | As três provas acima passaram |
| Python 3.14.6 | 26 de 26 testes. Roteiro: 1 execução interrompida no passo 13 (ver Observações), depois 26 seguidas sem falhas |

**V** = número da verificação no corretor. **R** = passo do roteiro.

## Servidor MCP
| Critério | Situação | Prova |
|---|---|---|
| Porta 7301, três ferramentas | ✅ | V01 |
| Entradas descritas em JSON Schema válido | ✅ | V02 e validação dos esquemas |
| `listar_salas` conforme o esquema de saída e igual em texto | ✅ | V03 e validação contra o esquema |
| Pedido sem identificação obrigatória: `-32602`, HTTP 400 | ✅ | V04, V05 |
| Ferramenta inexistente recusada | ✅ | V06 |
| Política de uso e endereço inexistente | ✅ | V07, V08; conteúdo idêntico ao arquivo |
| Quatro erros de regra com a mensagem exata | ✅ | V09 a V12 |
| Registro de método, número e rastreio | ✅ | R5 e teste próprio |

## Pergunta de volta (MRTR)
| Critério | Situação | Prova |
|---|---|---|
| Sala ocupada devolve pergunta única e comprovante | ✅ | V13 |
| Alternativas restritas e na ordem | ✅ | V14 |
| Sem a capacidade: `-32021`, HTTP 400 | ✅ | V15, R13 |
| A volta conclui a reserva | ✅ | V16 |
| Comprovante adulterado: `-32602` | ✅ | V17, R11 |
| Dados adulterados na volta não valem | ✅ | V18 |
| Funciona após reiniciar o especialista | ✅ | R12 e teste próprio |
| Chave só pela variável de ambiente, com 32 bytes ou mais | ✅ | Chave curta impede a subida; busca no histórico sem segredos |
| Recusa conclui sem reservar | ✅ | V19 e testes próprios |

## Agente como cliente do MCP
| Critério | Situação | Prova |
|---|---|---|
| Descobre as ferramentas antes de chamar | ✅ | R5 e teste próprio |
| Mesmo rastreio recebido pelo A2A | ✅ | R5 e teste próprio |
| Declara a capacidade em formulário | ✅ | Teste próprio, observando cada chamada |

## Agente como servidor A2A
| Critério | Situação | Prova |
|---|---|---|
| Cartão publicado, interface, versão e habilidade | ✅ | V21 a V23, R3 |
| Sala livre conclui com o resultado `reserva` e a versão da política | ✅ | V24, V25 |
| Consulta do pedido | ✅ | V26, R8 |
| Pedido encerrado não aceita mensagem | ✅ | V31 |
| Sala inexistente falha, com a mensagem no histórico | ✅ | V35, R10 e teste próprio |

## A ponte
| Critério | Situação | Prova |
|---|---|---|
| Pausa com as alternativas na ordem | ✅ | V27, V28, R7 |
| Escolha conclui na sala certa | ✅ | V30, R8 |
| Recusa cancela | ✅ | V32, R9 |
| Escolha inválida mantém a pausa | ✅ | V29 |
| Duas pausas não se misturam | ✅ | V33 |
| Comprovante não aparece ao cliente A2A | ✅ | V34 e teste próprio |

## Validação e entrega
| Critério | Situação | Prova |
|---|---|---|
| 36 verificações com saída 0 | ✅ | R4 |
| `dados/`, `validador/` e `exemplos/` intactos | ✅ | Comparação com a versão inicial |
| Mesmo pedido, mesmo resultado; sem biblioteca de LLM | ✅ | V36 e busca nas dependências travadas |
| README com as quatro seções, comandos válidos em cópia limpa | ✅ | [UAT-18](../uat/manuais.md), com a ressalva de que o clone foi local |

## Observações
- O especialista anuncia também a capacidade `prompts`, vazia, que a biblioteca declara por conta própria.
  As exigidas (`tools` e `resources`) estão presentes.
- **Pendência: conexão cortada de forma intermitente** (`ConnectionResetError`, observada no Windows).

| Ocorrência | Onde |
|---|---|
| 1ª | Primeira execução dos testes do agente, em uma chamada ao **agente** |
| 2ª | Roteiro do avaliador, passo 13, em uma chamada ao **especialista**, após reiniciá-lo |

  Tentativas de reproduzir, todas sem o corte: 26 rodadas seguidas do roteiro completo;
  2.560 pedidos ao especialista, com 160 reinícios, metade na configuração de rede comum;
  358 pedidos ao agente, com 8 reinícios; e novas execuções dos testes próprios.
  Depois, na etapa 7, o corte também não apareceu nos testes em cópia limpa nem na execução dos UATs.
  **A causa não foi identificada.** Também não foi descartado que ela esteja no nosso código.
  Se aparecer na correção, a execução pode falhar.

### Depois do limite de tamanho (2026-11-28)

| Ocorrência | O que se sabe |
|---|---|
| Um dos 29 testes falhou na primeira execução em um clone limpo | Foi uma conferência que não bateu (`failures=1`). O nome do teste **foi perdido**, porque a saída foi cortada na execução |
| 1 conexão recusada (`WinError 10061`) em um envio de 5 MB em pedaços | Em 3.287 envios, em duas verificações. O registro do agente não mostrou erro interno. A primeira não anotou se o agente tinha acabado de reiniciar; a segunda, com essa anotação, não teve diferenças |

Tentativas de reproduzir a falha do teste: 14 rodadas seguidas dos 29 testes no clone limpo, todas aprovadas.
O teste das duas respostas simultâneas foi repetido 61 vezes, sem falhas. Com a sobreposição **forçada**, em seis
combinações, a segunda resposta só foi tratada depois da primeira, com no máximo uma reserva.
**As duas ocorrências continuam sem causa identificada.** Uma conexão recusada apareceria no teste como `errors`,
e não como `failures`: por isso a segunda ocorrência não explica a primeira.

### As falhas afetam a entrega ou a segurança? (2026-11-28)

| Medição | Resultado |
|---|---|
| Corretor do desafio, completo, com os dois programas recém-iniciados a cada vez | 62 execuções, 2.232 verificações, nenhuma falha |
| Testes de proteção e de recuperação (14 testes, 6 rodadas) | 84 execuções, nenhuma falha |

**Leitura:** não apareceu evidência de que as falhas intermitentes impeçam a entrega ou causem erro grave de segurança.
**Isso não é uma prova.** Sem a causa:
- uma das conexões cortadas ocorreu em um passo do roteiro do avaliador (passo 13), portanto pode acontecer na correção;
  nas execuções completas do roteiro feitas depois, não voltou;
- o teste que falhou uma vez não foi identificado, e por isso não dá para saber se ele tratava de uma proteção.

As limitações de segurança conhecidas (sem identificação de usuários, sem HTTPS) não são falhas intermitentes:
estão declaradas no [manual](../manual.md#8-segurança-e-limites), e a autenticação está fora do escopo do desafio.

## Tempo de resposta
| Medida (nesta máquina) | Valor |
|---|---|
| Pedido que termina em pergunta, 150 em sequência: mediana | 146 ms |
| O mesmo: 95% abaixo de | 234 ms |
| As 20 verificações do especialista via `localhost`, antes e depois do ajuste de rede | 45,3 s → 0,2 s |

# ADR-0008: Guardar os pedidos em um arquivo local protegido contra gravação pela metade

- **Situação:** aceita (escolha delegada, com o critério "mais segura e estável para um cliente")
- **Data:** 2026-11-27

## Entenda o conceito
- **Memória** é a mesa de trabalho do programa: rápida, mas esvaziada quando ele desliga.
- **Arquivo** é a gaveta: o conteúdo continua lá depois de religar.
- Guardar algo de modo duradouro se chama **persistir**.

## O que precisa ser feito
Decidir onde o agente guarda cada pedido, sua situação e o comprovante dos pedidos pausados.

## Por que isso é um problema
Entre a pergunta e a resposta, o agente precisa se lembrar do pedido.
Se ele reiniciar nesse intervalo usando só a memória, o cliente responde e ouve "não conheço esse pedido".

## Resolver ou não?
O desafio não exige que os pedidos sobrevivam a um reinício do agente.
**Para um cliente, vale resolver**, porque reinícios acontecem (falhas e atualizações).

## Opções
| Opção | Segurança | Estabilidade | Custo |
|---|---|---|---|
| Memória | Nada fica gravado em disco | Reiniciou, perdeu os pedidos | Mínimo |
| **Arquivo local** | Os dados ficam em disco e precisam de cuidado | Pedidos sobrevivem ao reinício | Baixo |
| Banco de dados | Depende da configuração | Mais preparado para crescer | Maior; o enunciado desencoraja |

As duas qualidades pedidas puxam para lados diferentes: a memória expõe menos dados, e o arquivo é mais estável.

## Decisão
**Arquivo local**, com estes cuidados:

1. **Gravação por substituição:** o arquivo novo é escrito à parte e só então troca de lugar com o antigo,
   para evitar um arquivo pela metade.
2. **Comprovante em área privada:** ele fica separado da ficha que é mostrada ao cliente.
3. **Fora do GitHub:** o arquivo é ignorado pelo Git.
4. **Acesso só local:** por padrão, os dois programas atendem apenas a própria máquina.
5. **Números de pedido difíceis de adivinhar.**
6. **Pedido interrompido no meio do processamento:** ao religar, é encerrado como falho,
   com orientação para conferir a reserva. O agente não repete a ação sozinho, porque ela pode já ter acontecido.

## Limites: isto não torna o produto pronto para um cliente
- Não há identificação de usuários (fora do escopo). Quem alcançar o agente e souber o número de um pedido pode respondê-lo.
- O arquivo não é cifrado. O texto dos pedidos, com o nome do responsável, fica legível no disco.
  O comprovante já sai cifrado do especialista.
- Atende **um único** agente rodando. Várias cópias exigiriam um armazenamento compartilhado.
- As **reservas** continuam só na memória do especialista, como o desafio permite. Se ele reiniciar, as novas se perdem.

## Evidência
Em um protótipo com armazenamento simples em arquivo, um pedido pausado foi consultado e concluído após o agente reiniciar.
Os seis cuidados acima ainda serão construídos e testados.

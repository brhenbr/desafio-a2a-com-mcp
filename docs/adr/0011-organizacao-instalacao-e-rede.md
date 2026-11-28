# ADR-0011: Organização do código, instalação e endereços de atendimento

- **Situação:** aceita (decisão de construção, tomada durante o trabalho autônomo)
- **Data:** 2026-11-27

## Entenda o conceito
- Uma **dependência** é uma peça pronta, feita por outras pessoas, que o programa usa.
- **Travar versões** é anotar exatamente qual edição de cada peça foi usada, para a instalação se repetir igual.
- `localhost` é o apelido da própria máquina. Ele pode levar a dois endereços: `127.0.0.1` e `::1`.

## O que precisava ser feito
Organizar os dois programas, instalar as peças e definir onde cada programa atende.

## Por que isso é um problema
- Sem versões travadas, uma atualização futura pode quebrar o projeto.
- No Windows testado, atender só em `127.0.0.1` tornava **lenta** cada chamada feita para `localhost`:
  as 20 verificações do especialista levaram **45,3 s**. Atendendo nos dois endereços, levaram **0,2 s**.
- Atender em todos os endereços da máquina exporia um serviço sem identificação de usuários à rede.

## Decisão
- Um projeto independente em cada pasta (`servidor-mcp/` e `agente/`), com versões travadas
  no `pyproject.toml` e no `uv.lock`. A instalação usa a ferramenta `uv`.
- No servidor, as **regras das salas** (`dominio.py`) ficam separadas da **conversa MCP** (`servidor.py`).
- Por padrão, cada programa atende **somente a própria máquina**, nos dois endereços locais.

## Consequências
- Quem avaliar precisa do `uv`. O README explicará como instalar.
- As regras podem ser lidas sem conhecer o MCP.
- Para atender outras máquinas, é preciso configurar isso de propósito. Antes, seria necessário haver identificação de usuários.

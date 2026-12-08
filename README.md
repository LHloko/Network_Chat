# Network Chat

Aplicação de comunicação cliente-servidor desenvolvida em Python, utilizando sockets TCP. Permite que múltiplos usuários se conectem a um servidor e troquem mensagens públicas e privadas em uma sala de bate-papo.

Projeto acadêmico desenvolvido para a disciplina de Redes de Computadores, com foco em comunicação entre processos, arquitetura cliente/servidor, protocolos de aplicação e concorrência.

## Funcionalidades implementadas

- Conexões TCP simultâneas.
- Registro de usuários por apelido, com validação de duplicidade.
- Mensagens públicas para a sala.
- Mensagens privadas para um usuário específico.
- Listagem de usuários conectados.
- Notificações de entrada e saída.
- Tratamento de desconexões e erros de protocolo.
- Cliente Python com interface de terminal.
- Protocolo de aplicação JSON Lines.

## Tecnologias

| Tecnologia | Finalidade |
|---|---|
| Python 3 | Implementação do cliente e servidor |
| Socket TCP | Comunicação entre processos |
| Threading | Atendimento concorrente de clientes |
| Queue | Comunicação entre threads do cliente |
| JSON / JSON Lines | Formato e enquadramento das mensagens |
| Pytest | Testes automatizados |
| Git | Controle de versão |

## Arquitetura

O servidor aceita conexões TCP e cria uma thread dedicada para cada cliente. A classe `ChatRoom` mantém as sessões em memória e coordena o envio de mensagens.

```text
Cliente Python A ----\
                      \
                       >---- Servidor TCP ---- ChatRoom
                      /
Cliente Python B ----/
```

Documentação detalhada:
- [Arquitetura](docs/architecture.md)
- [Protocolo](docs/protocol.md)
- [Testes](docs/testing.md)

## Estrutura do projeto

```text
chat-network/
├── client/
│   ├── __init__.py
│   ├── main.py
│   └── protocol.py
├── server/
│   ├── __init__.py
│   ├── main.py
│   ├── client_handler.py
│   ├── room.py
│   └── protocol.py
├── tests/
│   ├── test_client.py
│   ├── test_integration.py
│   ├── test_protocol.py
│   └── test_server.py
├── docs/
│   ├── architecture.md
│   ├── protocol.md
│   └── testing.md
├── README.md
└── requirements.txt
```

## Requisitos

- Python 3.10 ou superior (recomendado: Python 3.12).
- Git.
- Pytest para executar os testes.

## Instalação

Clone o repositório:

```bash
git clone https://github.com/LHloko/Network_Chat.git
cd Network_Chat
```

Crie e ative um ambiente virtual no Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

## Execução

### 1. Iniciar o servidor

Na raiz do projeto:

```bash
python3 -m server.main
```

O servidor usa atualmente os valores padrão definidos em `server/main.py`:
- Host: `0.0.0.0`
- Porta: `5000`
- Transporte: TCP

### 2. Iniciar um cliente

Em outro terminal, ative o ambiente virtual, entre na raiz do projeto e execute:

```bash
python3 -m client.main
```

Informe o endereço do servidor e a porta. Para testar na mesma máquina, use `127.0.0.1` e `5000`.

### 3. Comandos do chat

| Comando | Ação |
|---|---|
| `/all <mensagem>` | Envia uma mensagem pública |
| `/msg <usuario> <mensagem>` | Envia uma mensagem privada |
| `/list` | Lista usuários conectados |
| `/help` | Exibe a ajuda |
| `/quit` | Sai do chat |

Para testar vários usuários, execute o cliente em terminais diferentes.

## Testes automatizados

Execute a suíte completa:

```bash
python3 -m pytest -v
```

Para executar apenas os testes de integração TCP:

```bash
python3 -m pytest tests/test_integration.py -v
```

Na última execução completa registrada durante a documentação, **32 testes passaram**. Execute novamente a suíte para verificar o estado do código após novas alterações.

## Estado e próximos passos

### Implementado
- [x] Servidor TCP e gerenciamento de conexões.
- [x] Cliente Python.
- [x] Protocolo JSON Lines.
- [x] Registro e validação de usuários.
- [x] Mensagens públicas e privadas.
- [x] Listagem e notificações.
- [x] Testes unitários do protocolo, cliente e sala.
- [x] Testes de integração TCP iniciais.
- [x] Documentação inicial de arquitetura, protocolo e testes.

### Próximas etapas planejadas
- [ ] Revisar configuração e encerramento do servidor.
- [ ] Preparar execução como serviço com `systemd`.
- [ ] Implantar o servidor em um container LXC no Proxmox.
- [ ] Testar clientes na rede local e em redes externas.
- [ ] Avaliar acesso remoto seguro.
- [ ] Desenvolver API e comunicação WebSocket.
- [ ] Criar dashboard de monitoramento.

## Limitações atuais

- Usuários e sessões existem somente em memória.
- Não há autenticação por senha nem persistência de contas.
- Não há TLS; não utilize o serviço para transmitir dados sensíveis em redes não confiáveis.
- Não há histórico persistente de mensagens.
- API, WebSocket, interface web e dashboard ainda não foram implementados.

## Contexto acadêmico

**Disciplina:** Redes de Computadores  
**Tema:** Aplicação cliente/servidor para comunicação entre múltiplos usuários  
**Linguagem:** Python  
**Transporte:** TCP  
**Protocolo de aplicação:** JSON Lines

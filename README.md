# Network Chat

Aplicação de comunicação cliente/servidor desenvolvida em Python, utilizando sockets TCP para permitir que múltiplos usuários se conectem a um servidor e troquem mensagens em uma sala de bate-papo.

O projeto foi desenvolvido como trabalho acadêmico da disciplina de Redes de Computadores, com o objetivo de explorar conceitos de comunicação entre processos, arquitetura cliente/servidor, protocolos de aplicação e concorrência.

## Objetivos

- Implementar uma aplicação cliente/servidor utilizando TCP Sockets.
- Permitir conexões simultâneas de múltiplos clientes.
- Desenvolver um protocolo próprio para comunicação entre os processos.
- Implementar troca de mensagens públicas e privadas.
- Gerenciar usuários e suas respectivas conexões.
- Tratar desconexões e situações de erro.

## Funcionalidades

### Gerenciamento de conexões
- Conexão de múltiplos clientes simultaneamente.
- Registro de usuários por apelido.
- Validação de apelidos duplicados.
- Identificação de entradas e saídas da sala.
- Tratamento de desconexões inesperadas.

### Comunicação
- Envio de mensagens públicas para todos os usuários conectados.
- Envio de mensagens privadas para usuários específicos.
- Identificação de destinatários inexistentes.
- Notificações de entrada e saída de usuários.

### Gerenciamento da sala
- Listagem de usuários conectados.
- Controle centralizado das sessões.
- Sincronização de operações concorrentes.

## Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python 3 | Linguagem de programação |
| Socket | Comunicação TCP entre processos |
| Threading | Tratamento concorrente de conexões |
| JSON | Formato de serialização das mensagens |
| JSON Lines | Delimitação das mensagens transmitidas |
| Pytest | Testes automatizados |
| Git | Controle de versão |

## Arquitetura

A aplicação segue o modelo cliente/servidor.

O servidor mantém um socket TCP em estado de escuta e aceita conexões de diferentes clientes. Cada conexão é administrada por uma thread independente, permitindo que vários usuários utilizem a aplicação simultaneamente.

O gerenciamento dos usuários é centralizado em uma sala de bate-papo, responsável por controlar as sessões e distribuir as mensagens.

```text
                  NETWORK CHAT

                     SERVER
                  TCP - Port 5000
                       |
                 +-----+-----+
                 |           |
              Thread 1    Thread 2
                 |           |
              Client 1    Client 2
                 |           |
              Thread 3    Thread 4
                 |           |
              Client 3    Client 4
```

## Protocolo de comunicação

A comunicação entre os processos utiliza um protocolo de aplicação baseado em JSON Lines.

Cada mensagem é representada por um objeto JSON codificado em UTF-8 e finalizado com uma quebra de linha (`\n`).

### Tipos de mensagens

| Tipo | Descrição |
|---|---|
| `register` | Solicita o registro de um usuário |
| `register_ok` | Confirma o registro |
| `register_error` | Recusa o registro |
| `public` | Envia uma mensagem pública |
| `private` | Envia uma mensagem privada |
| `list` | Solicita a lista de usuários |
| `user_list` | Retorna os usuários conectados |
| `disconnect` | Solicita desconexão |
| `notification` | Notifica eventos da sala |
| `error` | Informa erros de processamento |

### Exemplos

**Registro de usuário**

```json
{"type":"register","nickname":"luiz"}
```

**Mensagem pública**

```json
{"type":"public","content":"Olá, pessoal!"}
```

**Mensagem privada**

```json
{
  "type":"private",
  "recipient":"maria",
  "content":"Olá, Maria!"
}
```

**Listagem de usuários**

```json
{"type":"list"}
```

**Desconexão**

```json
{"type":"disconnect"}
```

## Estrutura do projeto

```text
chat-network/
│
├── client/
│   ├── __init__.py
│   ├── main.py
│   └── protocol.py
│
├── server/
│   ├── __init__.py
│   ├── main.py
│   ├── client_handler.py
│   ├── room.py
│   └── protocol.py
│
├── tests/
│   ├── test_protocol.py
│   └── test_server.py
│
├── docs/
│   └── protocol.md
│
├── README.md
├── requirements.txt
└── .gitignore
```

## Como executar

### 1. Clonar o repositório

```bash
git clone https://github.com/SEU-USUARIO/chat-network.git

cd chat-network
```

### 2. Criar o ambiente virtual

```bash
python3 -m venv .venv
```

### 3. Ativar o ambiente virtual

Linux:

```bash
source .venv/bin/activate
```

Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 5. Executar o servidor

Na raiz do projeto:

```bash
python3 -m server.main
```

Por padrão, o servidor utiliza:

- Endereço: `0.0.0.0`
- Porta: `5000`
- Protocolo de transporte: TCP

### 6. Conectar um cliente para testes

Enquanto o servidor estiver em execução, abra outro terminal e utilize o Netcat:

```bash
nc 127.0.0.1 5000
```

Realize o registro:

```json
{"type":"register","nickname":"luiz"}
```

Após receber a confirmação, envie mensagens utilizando os formatos definidos no protocolo.

Para testar múltiplos usuários, abra outros terminais e estabeleça novas conexões.

## Testes

O projeto utiliza Pytest para validar os componentes da aplicação.

Para executar os testes:

```bash
python3 -m pytest -v
```

Os testes atuais verificam:

- Serialização e desserialização de mensagens.
- Tratamento de mensagens JSON inválidas.
- Suporte a caracteres especiais e Unicode.
- Registro e remoção de usuários.
- Rejeição de apelidos duplicados.
- Distribuição de mensagens públicas.
- Entrega de mensagens privadas.
- Tratamento de destinatários inexistentes.

## Desenvolvimento futuro

O projeto está sendo desenvolvido de forma incremental. Além dos requisitos acadêmicos, estão previstas melhorias para transformar a aplicação em um pequeno laboratório de redes.

### Próximas implementações

- [ ] Finalizar o cliente Python com interface de terminal.
- [ ] Ampliar os testes automatizados de integração.
- [ ] Melhorar o tratamento de erros e desconexões.
- [ ] Hospedar o servidor em uma infraestrutura Proxmox.
- [ ] Simular clientes em diferentes redes.
- [ ] Implementar uma API para monitoramento.
- [ ] Desenvolver um dashboard web.
- [ ] Disponibilizar visualização de usuários, conexões e eventos em tempo real.

## Contexto acadêmico

Projeto desenvolvido para a disciplina de Redes de Computadores.

**Tema:** Aplicação cliente/servidor para comunicação entre múltiplos usuários.

**Linguagem:** Python.

**Transporte:** TCP.

**Protocolo de aplicação:** JSON Lines.
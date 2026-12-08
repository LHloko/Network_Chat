# Arquitetura do Network Chat

## 1. Visão geral

O Network Chat é uma aplicação cliente-servidor desenvolvida em Python. Os processos se comunicam por sockets TCP e trocam mensagens em formato JSON Lines.

O servidor mantém uma sala de bate-papo em memória. Cada conexão aceita é encaminhada para uma thread dedicada, que administra o registro do usuário, recebe comandos e envia respostas ou notificações.

```text
+-------------------+             TCP              +----------------------+
| Cliente Python A  | <--------------------------> |                      |
|                   |                              |   Servidor TCP       |
| - thread de input |                              |   server/main.py     |
| - thread receiver |                              |          |           |
+-------------------+                              |          v           |
                                                   |   handle_client      |
+-------------------+             TCP              |   (thread por       |
| Cliente Python B  | <--------------------------> |    conexão)          |
|                   |                              |          |           |
| - thread de input |                              |          v           |
| - thread receiver |                              |      ChatRoom        |
+-------------------+                              |   (sessões/locks)    |
                                                   +----------------------+
```

## 2. Componentes e responsabilidades

### `server/main.py`

Ponto de entrada do servidor. Define os valores padrão de host e porta, cria o socket TCP, aceita conexões e inicia uma thread daemon para cada cliente.

- `create_server()`: cria, configura, associa e coloca o socket em escuta.
- `serve_forever(...)`: aceita conexões até que o evento de parada seja sinalizado.
- `start_server()`: instancia a sala, inicia o servidor e trata o encerramento.


### `server/client_handler.py`

Gerencia o ciclo de vida de uma conexão individual.

- Recebe bytes do socket e separa mensagens pelo delimitador `\n`.
- Decodifica cada linha usando o protocolo.
- Exige que a primeira mensagem seja `register`.
- Valida e registra o apelido na sala.
- Processa comandos `public`, `private`, `list` e `disconnect`.
- Trata erros de protocolo e encerra a conexão.
- Remove a sessão e notifica os demais usuários quando o cliente sai.

Limites observados na implementação:
- Buffer de leitura: 4096 bytes por chamada de `recv`.
- Tamanho máximo de uma mensagem JSON: 65536 bytes.
- Comprimento máximo do conteúdo de uma mensagem pública ou privada: 2000 caracteres.
- Comprimento máximo do apelido: 20 caracteres.

### `server/room.py`

Contém `ChatRoom` e `ClientSession`.

`ClientSession` representa uma conexão registrada e mantém:
- apelido;
- socket do cliente;
- endereço remoto;
- `send_lock`, que serializa envios concorrentes para aquele socket.

`ChatRoom` mantém um dicionário de sessões indexado por `nickname.casefold()`. Isso faz com que a comparação de apelidos não diferencie maiúsculas e minúsculas.

O `lock` da sala protege operações sobre o dicionário de clientes. O `send_lock` individual evita que duas threads escrevam simultaneamente no mesmo socket.

Principais operações:
- `register()` e `unregister()`;
- `get_users()` e `get_client()`;
- `send_to_client()`;
- `broadcast()`;
- `send_private()`.

### `server/protocol.py`

Define `ProtocolError`, `encode_message()` e `decode_message()`.

- Codifica objetos Python como JSON UTF-8, acrescentando `\n`.
- Decodifica uma mensagem JSON recebida.
- Exige que a mensagem seja um objeto JSON e contenha um campo `type` textual.
- Converte erros de serialização ou decodificação em `ProtocolError`.

### `client/main.py`

Implementa a interface de terminal e a lógica do cliente.

- `MessageReader` acumula bytes até obter uma linha JSON completa.
- `register()` solicita o registro e interpreta a resposta.
- `process_command()` converte comandos de terminal em mensagens do protocolo.
- `receive_messages()` recebe mensagens em uma thread e as coloca em uma fila de eventos.
- `read_commands()` lê a entrada do usuário em outra thread.
- `run_chat()` coordena os eventos e encerra a conexão.

A fila (`queue.Queue`) desacopla as threads de entrada e recepção do loop principal. O loop principal é responsável por processar eventos e coordenar o encerramento.

### `client/protocol.py`

Disponibiliza no cliente as funções e exceções do protocolo do servidor, evitando duplicação da implementação de serialização.

## 3. Ciclo de vida de uma conexão

1. O cliente abre uma conexão TCP com o servidor.
2. O cliente envia `register` com seu apelido.
3. O servidor verifica se a primeira mensagem é `register`.
4. `ChatRoom.register()` valida o apelido e verifica duplicidade.
5. Em caso de sucesso, o servidor envia `register_ok`.
6. O servidor transmite uma notificação `user_joined` aos usuários conectados.
7. A thread da conexão passa a processar comandos.
8. Ao receber `disconnect`, perder a conexão ou encontrar uma falha, o handler encerra o ciclo.
9. O bloco `finally` remove a sessão, notifica os demais usuários com `user_left` e fecha o socket.

Na implementação atual, falhas de registro são respondidas com uma mensagem do tipo `error`. Não há um tipo separado `register_error` no handler documentado.

## 4. Concorrência e sincronização

O servidor utiliza uma thread daemon por conexão. Isso permite que uma conexão bloqueada aguardando dados não impeça o atendimento das demais.

Há dois níveis de sincronização na sala:

- `ChatRoom.lock`: protege o dicionário compartilhado de sessões.
- `ClientSession.send_lock`: serializa escritas no socket de cada cliente.

A sala obtém uma cópia das sessões antes de executar um broadcast, evitando manter o lock global durante todas as operações de envio.

No cliente, as threads de entrada e recepção encaminham eventos para uma fila. O loop principal processa esses eventos e controla o encerramento.

## 5. Tratamento de falhas e limitações

A implementação trata mensagens JSON inválidas, conexões encerradas, erros de envio, apelidos inválidos ou duplicados, destinatários inexistentes e conteúdo vazio ou acima do limite.

Limitações conhecidas nesta etapa:
- Usuários e sessões são mantidos somente em memória.
- Não há autenticação por senha ou persistência de contas.
- Não há criptografia TLS; o tráfego TCP não deve ser considerado confidencial em redes não confiáveis.
- Não há histórico persistente de mensagens.
- O servidor ainda não possui configuração externa completa.
- Não há API HTTP, WebSocket ou dashboard nesta versão.

Esses itens são possibilidades de evolução, não funcionalidades já entregues.

## 6. Execução

Na raiz do repositório, com o ambiente virtual ativado:

```bash
python3 -m server.main
```

Em outro terminal:

```bash
python3 -m client.main
```

O servidor usa, por padrão, `0.0.0.0:5000`. O cliente solicita endereço e porta; para execução local, use `127.0.0.1` e `5000`.

Consulte também:
- [Protocolo](protocol.md)
- [Testes](testing.md)
- [README](../README.md)

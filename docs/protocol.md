# Protocolo de comunicação

## 1. Transporte e enquadramento

O Network Chat utiliza TCP como protocolo de transporte e JSON Lines como formato de enquadramento das mensagens.

Cada mensagem:
1. é representada por um objeto JSON;
2. é codificada em UTF-8;
3. termina com o byte de nova linha (`\n`).

O delimitador é necessário porque TCP fornece um fluxo contínuo de bytes e não preserva, por si só, os limites das chamadas de envio. Uma chamada `recv()` pode retornar uma mensagem completa, parte de uma mensagem ou várias mensagens juntas.

Por isso, cliente e servidor mantêm buffers e extraem uma mensagem sempre que encontram `\n`.

## 2. Formato geral

Toda mensagem deve ser um objeto JSON e possuir um campo `type` textual.

Exemplo:

```json
{"type":"public","content":"Olá, pessoal!"}
```

Mensagens são transmitidas em uma única linha. A indentação abaixo é usada apenas para facilitar a leitura dos exemplos.

## 3. Mensagens cliente → servidor

| Tipo | Campos | Finalidade |
|---|---|---|
| `register` | `nickname` | Solicita o registro. Deve ser a primeira mensagem da conexão. |
| `public` | `content` | Envia mensagem para a sala. |
| `private` | `recipient`, `content` | Envia mensagem privada a um usuário. |
| `list` | — | Solicita a lista de usuários conectados. |
| `disconnect` | — | Solicita o encerramento da sessão. |

### Registro

```json
{"type":"register","nickname":"Luiz"}
```

O apelido é removido de espaços nas extremidades, deve ter entre 1 e 20 caracteres e não pode estar em uso. A comparação é feita sem diferenciar maiúsculas e minúsculas.

### Mensagem pública

```json
{"type":"public","content":"Olá, sala!"}
```

O conteúdo deve ser texto não vazio e ter no máximo 2000 caracteres. A mensagem é distribuída a todos os clientes registrados, incluindo o remetente.

### Mensagem privada

```json
{"type":"private","recipient":"Bob","content":"Olá, Bob!"}
```

O destinatário deve existir e o conteúdo deve ser texto não vazio, com no máximo 2000 caracteres. Em caso de sucesso, o servidor envia a mensagem ao destinatário. O remetente não recebe confirmação de sucesso na implementação atual.

### Listagem

```json
{"type":"list"}
```

## 4. Mensagens servidor → cliente

| Tipo | Campos relevantes | Finalidade |
|---|---|---|
| `register_ok` | `nickname` | Confirma o registro. |
| `error` | `message` | Informa erro de registro ou processamento. |
| `notification` | `event`, `nickname`, `message` | Informa entrada ou saída de usuário. |
| `public` | `sender`, `content` | Entrega mensagem pública. |
| `private` | `sender`, `content` | Entrega mensagem privada. |
| `user_list` | `users` | Retorna os apelidos conectados. |

### Confirmação de registro

```json
{"type":"register_ok","nickname":"Luiz"}
```

### Erro

```json
{"type":"error","message":"Apelido invalido ou ja esta em uso"}
```

Na implementação atual, o handler usa `error` para falhas de registro. Não há uma resposta `register_error` separada.

### Notificação de entrada

```json
{"type":"notification","event":"user_joined","nickname":"Luiz","message":"Luiz entrou na sala"}
```

### Notificação de saída

```json
{"type":"notification","event":"user_left","nickname":"Luiz","message":"Luiz, saiu da sala"}
```

### Mensagem pública entregue

```json
{"type":"public","sender":"Luiz","content":"Olá, sala!"}
```

### Mensagem privada entregue

```json
{"type":"private","sender":"Luiz","content":"Olá, Bob!"}
```

### Lista de usuários

```json
{"type":"user_list","users":["Luiz","Bob"]}
```

## 5. Erros e encerramento

O servidor responde com `error` para comandos desconhecidos, conteúdo inválido, destinatário inválido ou inexistente e falhas de entrega.

Se a primeira mensagem não for `register`, o servidor envia `error` e encerra a conexão. Se a conexão for encerrada pelo cliente ou ocorrer uma falha de protocolo, o servidor executa a limpeza da sessão quando houver registro ativo.

O comando `disconnect` não possui confirmação específica: o servidor encerra o processamento, remove a sessão e notifica os demais usuários.

## 6. Limites implementados

| Elemento | Limite |
|---|---:|
| Apelido | 20 caracteres |
| Conteúdo público ou privado | 2000 caracteres |
| Linha JSON recebida pelo servidor | 65536 bytes |
| Buffer de leitura por `recv()` no servidor | 4096 bytes |

Os limites de conteúdo são medidos em caracteres Python; o limite de linha é medido em bytes recebidos.

## 7. Implementação

A implementação está em:
- `server/protocol.py`: codificação e decodificação;
- `server/client_handler.py`: recepção, validação e tratamento dos comandos;
- `client/main.py`: leitura das respostas e envio dos comandos.

O protocolo é específico deste projeto e não implementa autenticação, criptografia ou versionamento de mensagens.

# Estratégia e execução dos testes

## 1. Objetivo

Os testes automatizados verificam o comportamento dos componentes do Network Chat e a comunicação entre cliente e servidor.

O projeto utiliza Pytest. A última execução completa registrada durante a preparação desta documentação coletou **32 testes e obteve 32 aprovações**.

Esse resultado é um registro da execução feita no ambiente de desenvolvimento; execute a suíte novamente após alterações no código.

## 2. Organização

```text
tests/
├── test_client.py
├── test_integration.py
├── test_protocol.py
└── test_server.py
```

### `test_protocol.py` — testes unitários do protocolo

Verifica:
- codificação de mensagens;
- decodificação de mensagens;
- suporte a Unicode;
- JSON inválido;
- JSON cujo conteúdo não é um objeto;
- ausência ou tipo inválido do campo `type`;
- objetos que não podem ser serializados.

### `test_server.py` — testes unitários da sala

Verifica:
- registro de usuário;
- rejeição de apelido duplicado;
- rejeição de apelido inválido;
- remoção de usuário;
- broadcast;
- envio privado;
- destinatário inexistente.

### `test_client.py` — testes unitários do cliente

Verifica:
- leitura de mensagens completas;
- mensagens fragmentadas em múltiplas leituras;
- múltiplas mensagens no mesmo fluxo;
- encerramento da conexão;
- comandos públicos e privados;
- listagem e saída;
- comandos inválidos e argumentos ausentes;
- encaminhamento de mensagens recebidas;
- detecção de desconexão e erro de protocolo.

### `test_integration.py` — testes de integração TCP

Utiliza sockets TCP reais para verificar a interação entre os componentes.

Cenários cobertos:
- cliente consegue se registrar;
- apelido duplicado é rejeitado;
- mensagem pública chega aos clientes;
- mensagem privada chega somente ao destinatário.

## 3. Como executar

Ative o ambiente virtual:

```bash
source .venv/bin/activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

Execute todos os testes:

```bash
python3 -m pytest -v
```

Execute somente os testes unitários do protocolo:

```bash
python3 -m pytest tests/test_protocol.py -v
```

Execute somente os testes unitários da sala:

```bash
python3 -m pytest tests/test_server.py -v
```

Execute somente os testes do cliente:

```bash
python3 -m pytest tests/test_client.py -v
```

Execute somente os testes de integração:

```bash
python3 -m pytest tests/test_integration.py -v
```

## 4. Interpretação

- **Teste unitário:** valida uma unidade isolada, como uma função de protocolo ou um método da sala.
- **Teste de integração:** valida a colaboração entre componentes, neste caso cliente e servidor por uma conexão TCP real.

A aprovação dos testes demonstra que os cenários cobertos funcionaram na execução realizada. Ela não garante, por si só, ausência de falhas em todas as condições de rede, carga ou concorrência.

## 5. Próximos cenários recomendados

A cobertura de integração pode ser ampliada para incluir:
- consulta da lista de usuários;
- mensagem privada para destinatário inexistente;
- notificação de saída;
- desconexão inesperada;
- continuidade do servidor após a saída de um cliente;
- mensagens inválidas e limites de tamanho;
- múltiplos clientes enviando mensagens simultaneamente.

## 6. Observação sobre configuração do servidor

A fixture de integração usa a função `create_server()` para iniciar o servidor. Na versão atual do código, essa função recebe `host`, `port` e `backlog`, mas usa as constantes globais no `bind()` e no `listen()`. Antes de ampliar os testes com portas dinâmicas ou paralelismo, corrija a função para respeitar os argumentos recebidos.

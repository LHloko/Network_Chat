import socket
import threading
import pytest

from server.room import ChatRoom
from client.main import MessageReader
from server.main import create_server, serve_forever
from server.protocol import encode_message


@pytest.fixture
def running_server():
    """Inicia um servidor TCP real em uma porta disponível."""

    room_stop_event = threading.Event()
    server_socket = create_server(host="127.0.0.1", port=0)
    host, port = server_socket.getsockname()

    server_thread = threading.Thread(
        target=serve_forever,
        args=(server_socket, ChatRoom(),room_stop_event),
        daemon=True,
    )
    server_thread.start()

    clients = []

    def connect_client():
        client_socket = socket.create_connection((host, port), timeout=2)
        client_socket.settimeout(2)
        clients.append(client_socket)

        return {
            "socket": client_socket,
            "reader": MessageReader(),
        }

    yield connect_client

    for client in clients:
        try:
            client.close()
        except OSError:
            pass

    room_stop_event.set()
    server_socket.close()
    server_thread.join(timeout=2)


def send_json(client, message):
    """Envia uma mensagem usando o protocolo JSON Lines."""

    client["socket"].sendall(encode_message(message))


def receive_json(client):
    """Recebe uma mensagem do servidor."""

    return client["reader"].receive(client["socket"])


def receive_until_type(client, message_type, max_messages=10):
    """Ignora mensagens intermediárias até encontrar o tipo esperado."""

    for _ in range(max_messages):
        message = receive_json(client)

        if message is None:
            raise AssertionError("Conexão encerrada antes da resposta esperada.")

        if message.get("type") == message_type:
            return message

    raise AssertionError(
        f"Mensagem do tipo '{message_type}' não recebida."
    )


def register_client(client, nickname):
    """Registra um cliente e confirma o resultado."""

    send_json(client, {
        "type": "register",
        "nickname": nickname,
    })

    return receive_until_type(client, "register_ok")

def test_client_can_register(running_server):
    client = running_server()

    response = register_client(client, "Alice")

    assert response["type"] == "register_ok"
    assert response["nickname"] == "Alice"


def test_server_rejects_duplicate_nickname(running_server):
    first_client = running_server()
    second_client = running_server()

    register_client(first_client, "Alice")

    send_json(second_client, {
        "type": "register",
        "nickname": "Alice",
    })

    response = receive_until_type(second_client, "error")

    assert response["type"] == "error"


def test_public_message_reaches_all_clients(running_server):
    alice = running_server()
    bob = running_server()

    register_client(alice, "Alice")
    register_client(bob, "Bob")

    send_json(alice, {
        "type": "public",
        "content": "Olá, pessoal!",
    })

    alice_message = receive_until_type(alice, "public")
    bob_message = receive_until_type(bob, "public")

    assert alice_message["sender"] == "Alice"
    assert bob_message["sender"] == "Alice"

    assert alice_message["content"] == "Olá, pessoal!"
    assert bob_message["content"] == "Olá, pessoal!"


def test_private_message_reaches_only_recipient(running_server):
    alice = running_server()
    bob = running_server()

    register_client(alice, "Alice")
    register_client(bob, "Bob")

    # Remove notificações de entrada que ainda estão pendentes.
    for client in (alice, bob):
        client["socket"].settimeout(0.1)

        try:
            while True:
                receive_json(client)
        except socket.timeout:
            pass
        finally:
            client["socket"].settimeout(2)

    send_json(alice, {
        "type": "private",
        "recipient": "Bob",
        "content": "Mensagem privada",
    })

    response = receive_until_type(bob, "private")

    assert response["sender"] == "Alice"
    assert response["content"] == "Mensagem privada"

    # Agora não há notificações antigas pendentes em Alice.
    alice["socket"].settimeout(0.2)

    try:
        with pytest.raises(socket.timeout):
            receive_json(alice)
    finally:
        alice["socket"].settimeout(2)
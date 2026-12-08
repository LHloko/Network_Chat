import json 
import socket 
import queue
import threading

from client.main import MessageReader, process_command, receive_messages

def create_socket_pair():
    """Cria dois sockets conectados para simular cliente e servidor"""

    return socket.socketpair()

def receive_json(sock):
    """Recebe e decodifica uma mensagem JSON Lines"""

    data = bytearray()

    while b"\n" not in data:
        chunk = sock.recv(4096)

        if not chunk:
            break

        data.extend(chunk)

    line, _, _ = data.partition(b"\n")

    return json.loads(line.decode("utf-8"))

# Testando MessageReader

def test_message_reader_receives_complete_message():
    client, server = create_socket_pair()
    reader = MessageReader()

    try:
        server.sendall(b'{"type":"public", "content":"ola, todos"}\n')

        message = reader.receive(client)

        assert message == {
            "type":"public", 
            "content":"ola, todos"
        }

    finally:
        client.close()
        server.close()

def test_message_reader_handles_fragmented_message():
    client, server = create_socket_pair()
    reader = MessageReader()

    try:
        server.sendall(b'{"type":"public",')
        server.sendall(b'"content":"Ola"}\n')

        message = reader.receive(client)

        assert message == {
            "type": "public",
            "content": "Ola",
        }

    finally:
        client.close()
        server.close()


def test_message_reader_handles_multiple_messages():
    client, server = create_socket_pair()
    reader = MessageReader()

    try:
        server.sendall(
            b'{"type":"public","content":"Primeira"}\n'
            b'{"type":"public","content":"Segunda"}\n'
        )

        first = reader.receive(client)
        second = reader.receive(client)

        assert first["content"] == "Primeira"
        assert second["content"] == "Segunda"

    finally:
        client.close()
        server.close()


def test_message_reader_returns_none_when_connection_closes():
    client, server = create_socket_pair()
    reader = MessageReader()

    try:
        server.close()

        message = reader.receive(client)

        assert message is None

    finally:
        client.close()


#Teste dos comandos 

def test_public_message_command():
    client, server = create_socket_pair()

    try:
        result = process_command(
            client,
            "/all Ola pessoal",
        )

        message = receive_json(server)

        assert result is True
        assert message == {
            "type": "public",
            "content": "Ola pessoal",
        }

    finally:
        client.close()
        server.close()


def test_private_message_command():
    client, server = create_socket_pair()

    try:
        result = process_command(
            client,
            "/msg Henrique Tudo bem?",
        )

        message = receive_json(server)

        assert result is True
        assert message == {
            "type": "private",
            "recipient": "Henrique",
            "content": "Tudo bem?",
        }

    finally:
        client.close()
        server.close()


def test_list_command():
    client, server = create_socket_pair()

    try:
        result = process_command(client, "/list")

        message = receive_json(server)

        assert result is True
        assert message == {
            "type": "list",
        }

    finally:
        client.close()
        server.close()


def test_quit_command():
    client, server = create_socket_pair()

    try:
        result = process_command(client, "/quit")

        message = receive_json(server)

        assert result is False
        assert message == {
            "type": "disconnect",
        }

    finally:
        client.close()
        server.close()


def test_unknown_command_does_not_send_message():
    client, server = create_socket_pair()

    try:
        result = process_command(client, "/unknown")

        server.setblocking(False)

        assert result is True

        try:
            data = server.recv(4096)
            assert data == b""

        except BlockingIOError:
            pass

    finally:
        client.close()
        server.close()


def test_private_command_without_arguments():
    client, server = create_socket_pair()

    try:
        result = process_command(client, "/msg Henrique")

        server.setblocking(False)

        assert result is True

        try:
            data = server.recv(4096)
            assert data == b""

        except BlockingIOError:
            pass

    finally:
        client.close()
        server.close()


def test_empty_public_message_is_not_sent():
    client, server = create_socket_pair()

    try:
        result = process_command(client, "/all ")

        server.setblocking(False)

        assert result is True

        try:
            data = server.recv(4096)
            assert data == b""

        except BlockingIOError:
            pass

    finally:
        client.close()
        server.close()

def test_receiver_detects_server_disconnection():
    client, server = create_socket_pair()

    reader = MessageReader()
    event_queue = queue.Queue()
    stop_event = threading.Event()

    server.close()

    receiver = threading.Thread(
        target=receive_messages,
        args=(client, reader, event_queue, stop_event),
    )

    receiver.start()
    receiver.join(timeout=1)

    try:
        assert not receiver.is_alive()

        event, payload = event_queue.get_nowait()

        assert event == "disconnected"

    finally:
        client.close()


def test_receiver_forwards_received_message():
    client, server = create_socket_pair()

    reader = MessageReader()
    event_queue = queue.Queue()
    stop_event = threading.Event()

    receiver = threading.Thread(
        target=receive_messages,
        args=(client, reader, event_queue, stop_event),
    )

    receiver.start()

    try:
        server.sendall(
            b'{"type":"public","sender":"Luiz","content":"Ola"}\n'
        )

        event, message = event_queue.get(timeout=1)

        assert event == "message"
        assert message["sender"] == "Luiz"
        assert message["content"] == "Ola"

    finally:
        stop_event.set()
        client.close()
        server.close()
        receiver.join(timeout=1)


def test_receiver_detects_protocol_error():
    client, server = create_socket_pair()

    reader = MessageReader()
    event_queue = queue.Queue()
    stop_event = threading.Event()

    receiver = threading.Thread(
        target=receive_messages,
        args=(client, reader, event_queue, stop_event),
    )

    receiver.start()

    try:
        server.sendall(b"mensagem invalida\n")

        event, error = event_queue.get(timeout=1)

        receiver.join(timeout=1)

        assert event == "protocol_error"
        assert error
        assert not receiver.is_alive()

    finally:
        stop_event.set()
        client.close()
        server.close()
        receiver.join(timeout=1)
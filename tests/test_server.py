import pytest
import socket

from server.room import ChatRoom


def create_client():
    """Cria um par de sockets para simular uma conexão."""
    server_socket, client_socket = socket.socketpair()
    client_socket.settimeout(1)

    return server_socket, client_socket


def test_register_user():
    room = ChatRoom()
    server_socket, client_socket = create_client()

    try:
        result = room.register(
            "luiz",
            server_socket,
            ("127.0.0.1", 50001)
        )

        assert result is True
        assert room.get_users() == ["luiz"]

    finally:
        server_socket.close()
        client_socket.close()


def test_reject_duplicate_nickname():
    room = ChatRoom()

    server1, client1 = create_client()
    server2, client2 = create_client()

    try:
        assert room.register("luiz", server1, ("127.0.0.1", 50001))
        assert not room.register("LUIZ", server2, ("127.0.0.1", 50002))

        assert room.get_users() == ["luiz"]

    finally:
        server1.close()
        client1.close()
        server2.close()
        client2.close()


def test_reject_invalid_nickname():
    room = ChatRoom()

    server_socket, client_socket = create_client()

    try:
        assert not room.register("", server_socket, ("127.0.0.1", 50001))
        assert not room.register("a" * 21, server_socket, ("127.0.0.1", 50001))

        assert room.get_users() == []

    finally:
        server_socket.close()
        client_socket.close()


def test_unregister_user():
    room = ChatRoom()
    server_socket, client_socket = create_client()

    try:
        room.register("luiz", server_socket, ("127.0.0.1", 50001))

        result = room.unregister("luiz")

        assert result is True
        assert room.get_users() == []

    finally:
        server_socket.close()
        client_socket.close()


def test_broadcast_message():
    room = ChatRoom()

    server1, client1 = create_client()
    server2, client2 = create_client()

    try:
        room.register("luiz", server1, ("127.0.0.1", 50001))
        room.register("maria", server2, ("127.0.0.1", 50002))

        message = {
            "type": "public",
            "sender": "luiz",
            "content": "Ola, pessoal!"
        }

        room.broadcast(message)

        received1 = client1.recv(4096)
        received2 = client2.recv(4096)

        assert b"Ola, pessoal!" in received1
        assert b"Ola, pessoal!" in received2

    finally:
        server1.close()
        client1.close()
        server2.close()
        client2.close()


def test_private_message():
    room = ChatRoom()

    server1, client1 = create_client()
    server2, client2 = create_client()

    try:
        room.register("luiz", server1, ("127.0.0.1", 50001))
        room.register("maria", server2, ("127.0.0.1", 50002))

        message = {
            "type": "private",
            "sender": "luiz",
            "content": "Mensagem privada"
        }

        result = room.send_private("maria", message)

        assert result is True
        assert b"Mensagem privada" in client2.recv(4096)

        with pytest.raises(socket.timeout):
            client1.recv(4096)

    finally:
        server1.close()
        client1.close()
        server2.close()
        client2.close()


def test_private_message_to_nonexistent_user():
    room = ChatRoom()

    result = room.send_private(
        "inexistente",
        {
            "type": "private",
            "content": "Olá"
        }
    )

    assert result is False
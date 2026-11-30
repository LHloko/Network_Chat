"""
# Cria uma classe para cadastro de user e Gerencia as salas dos usuários
"""
import logging
import socket 
import threading

from dataclasses import dataclass, field
from typing import Optional

from server.protocol import encode_message

logger = logging.getLogger(__name__)

@dataclass
class ClientSession:
    """Representa um candango(cliente) conectado ao servidor"""

    nickname: str
    client_socket: socket.socket
    address:tuple
    send_lock:threading.Lock = field(default_factory=threading.Lock)

class ChatRoom:
    """Gerencia os usuarios e as mensagens da sala"""

    def __init__(self):
        self.clients: dict[str, ClientSession] = {}
        self.lock = threading.Lock()

    def register(
            self,
            nickname: str,
            client_socket: socket.socket,
            address: tuple
    )->bool:
        """Registra um usuario, caso seu apelido esteja disponivel"""

        nickname = nickname.strip()

        if not nickname or len(nickname)>20:
            logger.info("Digita algo que preste ai, avacalha nao")
            return False

        nickname_key = nickname.casefold()

        with self.lock:
            if nickname_key in self.clients:
                return False

            self.clients[nickname_key] = ClientSession(
                nickname=nickname,
                client_socket=client_socket,
                address=address
            )

            logger.info("Candango %s registrado", nickname)
            return True

    def unregister(
            self,
            nickname:str,
            client_socket: Optional[socket.socket] = None,
    )-> bool:
        """Remove um usuario registrado da sala"""

        nickname_key = nickname.casefold()

        with self.lock:
            session = self.clients.get(nickname_key)

            if session is None:
                return False

            #Evita de remover uma sessao diferente por engano
            if(
                client_socket is not None
                and session.client_socket is not client_socket
            ):
                return False

            del self.clients[nickname_key]

            logger.info("Usuario %s removido sa sala", session.nickname)

            return True

    def get_users(self) -> list[str]:
        """Retorna os apelidos conectados a sala"""

        with self.lock:
            return [
                session.nickname
                for session in self.clients.values()
            ]

    def get_client(self, nickname:str) -> Optional[ClientSession]:
        """Localiza uma sessao por apelido """

        with self.lock:
            return self.clients.get(nickname.casefold())

    def _send_to_client(
            self,
            session: ClientSession,
            message: dict,
    )-> bool:
        """Envia uma mensagem para o cliente informado"""

        try:
            data = encode_message(message)

            with session.send_lock:
                session.client_socket.sendall(data)

            return True

        except OSError as error:
            logger.warning(
                "Falha ao enviar mensagem para %s:%s",
                session.nickname,
                error
            )

            return False

    def send_to_client(
            self,
            nickname:str,
            message:dict
    )-> bool:
        """Envia uma mensagem para um cliente passado o apelido"""
        session=self.get_client(nickname)

        if session is None:
            return False

        return self._send_to_client(session,message)


    def broadcast(self, message:dict)->None:
        """Envia uma mensagem para todos os usuarios conectados"""

        with self.lock:
            sessions = list(self.clients.values())

        failed_clients = []

        for session in sessions:
            if not self._send_to_client(session, message):
                failed_clients.append(session)

        for session in failed_clients:
            self.unregister(session.nickname, session.client_socket)

    def send_private(self, recipient:str, message: dict)->bool:
        """Envia uma mensagem a um destinatario"""

        session = self.get_client(recipient)

        if session is None:
            return False

        if not self._send_to_client(session, message):
            self.unregister(session.nickname, session.client_socket)
            return False

        return True
        
"""
# Inicialização e configuração do servidor TCP 
"""
import logging
import socket 
import threading

from server.client_handler import handle_client
from server.room import ChatRoom

HOST = "0.0.0.0"
PORT = 5000
BACKLOG = 10 

logging.basicConfig(
    level = logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S"
)

logger = logging.getLogger(__name__)

def start_server():
    room = ChatRoom()

    #criando um socket de rede IPV4 e protocolo TCP
    server_socket = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    #permitir que o mesmo end/porta seja usado imediatamente apos fechar o servidor
    server_socket.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    try: 
        server_socket.bind((HOST,PORT)),
        server_socket.listen(BACKLOG)

        logger.info("Servidor iniciando...")
        logger.info("Escutando em %s:%s", HOST,PORT)

        while True:
            client_socket,address = server_socket.accept()
            

            client_thread = threading.Thread(
                target=handle_client,
                args=(client_socket,address,room),
                daemon=True
            )

            client_thread.start()
    
    except KeyboardInterrupt:
        logger.info("Encerrando servidor...")

    except OSError as error:
        logger.error("Erro no servidor: %s", error)

    finally:
        server_socket.close()
        logger.info("Servidor encerrado!")

if __name__ == "__main__":
    start_server()
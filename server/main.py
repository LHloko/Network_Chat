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

def create_server(host=HOST, port=PORT, backlog=BACKLOG):
    """Cria, configura e inicia o socket de escuta"""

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

    server_socket.bind((HOST,PORT))
    server_socket.listen(BACKLOG)

    # Permite verificar periodicamente o evento de encerramento.
    server_socket.settimeout(0.2)

    return server_socket

def serve_forever(server_socket, room, stop_event):
    """Aceita conexões enquanto o servidor estiver ativo"""

    while not stop_event.is_set():
        try:
            client_socket,address = server_socket.accept()

        except socket.timeout:
            continue

        except OSError:
            if stop_event.is_set():
                break
            raise

        client_thread = threading.Thread(
            target=handle_client,
            args=(client_socket, address, room),
            daemon=True,
        )

        client_thread.start()


def start_server():
    """Inicia o servidor"""
    
    room = ChatRoom()
    stop_event = threading.Event()
    server_socket = create_server()

    logger.info("Servidor iniciando...")
    logger.info("Escutando em %s:%s",*server_socket.getsockname())
    
    try:
        serve_forever(server_socket, room, stop_event)

    except KeyboardInterrupt:
        logger.info("Encerrando servidor...")

    except OSError as error:
        logger.error("Erro no servidor: %s", error)

    finally:
        stop_event.set()
        server_socket.close()
        logger.info("Servidor encerrado!")

if __name__ == "__main__":
    start_server()
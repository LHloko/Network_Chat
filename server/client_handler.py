"""
# Gerenciamento individual de cada conexão 
"""

import logging
import socket 

from server.protocol import ProtocolError, decode_message

logger = logging.getLogger(__name__)

BUFFER_SIZER = 4096
MAX_MENSSAGE_SIZE = 65536

def handle_client(client_socket: socket.socket, adress: tuple):
    """
    Gerencia a comunicação com um cliente conectado 
    """

    logger.info("Cliente conectado: %s:%s", *adress)
    buffer = bytearray()

    try:
        while True:
            data = client_socket.recv(BUFFER_SIZER)

            #recv retorna bytes vazios  quando a conexão termina 
            if not data:
                break

            buffer.extend(data)

            # Capando mensagem grande demais 
            if len(buffer) > MAX_MENSSAGE_SIZE and b"\n" not in buffer:
                logger.warning("Voce digita de mais sô, passo da conta: %s", adress)
                break

            # Processa todas as mensagens completas recebidas 
            while b"\n" in buffer: 
                line, _, remaining = buffer.partition(b"\n")
                buffer = bytearray(remaining)

                if not line:
                    continue

                try: 
                    message = decode_message(bytes(line))
                    logger.info(
                        "Mensagem reebida de %s:%s",
                        adress,
                        message
                    )

                except ProtocolError as error:
                    logger.warning(
                        "Mensagem invalida de %s:%s",
                        adress,
                        message
                    )
    except ConnectionResetError as error:
        logger.info("Conexão interrompida pelo cliente: %s", adress)

    except OSError as error:
        logger.info("Erro na conexão com %s: %s", adress, message)

    finally:
        client_socket.close()
        logger.info("Cliente %s deconectado", adress)



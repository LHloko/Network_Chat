"""
# Gerenciamento individual de cada conexão 
"""

import logging
import socket 

from collections.abc import Iterator

from server.protocol import ProtocolError, decode_message, encode_message
from server.room import ChatRoom

logger = logging.getLogger(__name__)

BUFFER_SIZER = 4096
MAX_MENSSAGE_SIZE = 65536

def receive_messages(client_socket:socket.socket)->Iterator[dict]:
    """
    Recebe e interpreta mensagens JSON Lines de um socket TCP 
    Acumula dados ate encontrar o delimitador de uma mensagem. 
    """

    buffer = bytearray()

    while True:
        data = client_socket.recv(BUFFER_SIZER)

        if not data:
            if buffer:
                logger.warning("Conexao encerrado com mensagem incompleta")

            return

        buffer.extend(data)

        while b"\n" in buffer:
            line,_,remaining = buffer.partition(b"\n")
            buffer = bytearray(remaining)

            if len(line) > MAX_MENSSAGE_SIZE:
                raise ProtocolError("Mensagem excedeu o tamanho maximo, vc é um baita falador em maldito")

            if not line:
                continue

            yield decode_message(bytes(line))

        if len(buffer) > MAX_MENSSAGE_SIZE:
            raise ProtocolError("Mensagem excedeu o tamano maximo")
        

def send_direct(client_socket:socket.socket, message:dict)->bool:
    """
    Envia uma mensagem diretamente pelo socket
    """

    try:
        client_socket.sendall(encode_message(message))
        return True

    except OSError as error:
        logger.warning("Erro ao enviar respota: %s", error)
        return False
    

def handle_client(client_socket: socket.socket, address: tuple, room: ChatRoom):
    """
    Gerencia o ciclo de vida de uma conexao 
    """

    nickname = None 

    logger.info("Nova conexao estabelecida em %s:%s", *address)

    try:
        messages = receive_messages(client_socket)

        #A primeira mensagem obrigatoriamente deve ser register.
        try:
            first_message = next(messages)

        except StopIteration:
            logger.info("Cliente desconectou antes do registro: %s",address)
            return

        if first_message.get("type") != "register":
            send_direct(client_socket, {
                "type":"register_error",
                "message":"A primeira mensagem deve ser register."
            })
            return

        
        request_nickname = first_message.get("nickname")

        if not isinstance(request_nickname, str):
            send_direct(client_socket,{
                "type":"register_error",
                "message":"nickname invalido"
            })  
            return

        request_nickname = request_nickname.strip()

        if not room.register(
            request_nickname,
            client_socket,
            address
        ):
            send_direct(client_socket,{
                "type":"register_error",
                "message":"Apelido invalido ou ja esta em uso"
            })
            return

        nickname = request_nickname

        # Confirma o registro ao proprio cliente
        if not room.send_to_client(nickname, {
            "type":"register_ok",
            "nickname":nickname
        }):
            return

        logger.info("Cliente registrado, bem-vindo candando %s",nickname)

        # Notifica os users da room sobre o novo user 
        room.broadcast({
            "type":"notification",
            "event":"user_joined",
            "nickname":nickname,
            "message":f"{nickname} entrou na sala"
        })

        # Processa as mensagens seguintes.
        for message in messages:
            message_type = message.get("type")

            #Desconexao
            if message_type == "disconnect":
                logger.info("Desconexao solicitada por %s", nickname)
                break

            #Listar
            elif message_type == "list":
                users = room.get_users()

                room.send_to_client(nickname, {
                    "type":"user_list",
                    "users":users
                })

            #Public ou private 
            elif message_type == "public":
                content = message.get("content")

                #mensagem vazia
                if not isinstance(content, str) or not content.strip():
                    room.send_to_client(nickname,{
                        "type":"error",
                        "message":"O animal, a mensagem nao pode vir vazia"
                    })
                    continue

                if len(content) > 2000:
                    room.send_to_client(nickname,{
                        "type":"erro",
                        "message":"A mensagem excede o maximo de 2000 caracteres"
                    })
                    continue

                room.broadcast({
                    "type":"public",
                    "sender":nickname,
                    "content":content
                })

            #Privada
            elif message_type == "private":
                recipient = message.get("recipient")

                #nickname invalido
                if not isinstance(recipient, str) or not recipient.strip():
                    room.send_to_client(nickname,{
                        "type":"error",
                        "message":"Destinatario invalido"
                    })
                    continue

                #destinatario inexistente
                if room.get_client(recipient) is None:
                    room.send_to_client(nickname,{
                        "type":"error",
                        "message":f"Destinatario {recipient} nao encontrado"
                    })
                    continue

                content = message.get("content")
                
                #mensagem vazia
                if not isinstance(content, str) or not content.strip():
                    room.send_to_client(nickname,{
                        "type":"error",
                        "message":"O animal, a mensagem nao pode vir vazia 2"
                    })
                    continue

                if len(content) > 2000:
                    room.send_to_client(nickname,{
                        "type":"erro",
                        "message":"A mensagem excede o maximo de 2000 caracteres"
                    })
                    continue

                delivered = room.send_private(recipient,{
                    "type":"private",
                    "sender":nickname,
                    "content":content,
                })  

                if not delivered:
                    room.send_to_client(nickname,{
                        "type":"error",
                        "message":f"Nao foi possivel enviar a mensagem para {recipient}"
                    })

            else:
                room.send_to_client(nickname,{
                    "type":"error",
                    "message":f"Esse comando {message_type} nao exite, negao"
                })


    except ProtocolError as error:
        logger.warning(
            "Erro de protocolo com %s:%s",
            address,
            error
        )


        if nickname is not None:
            room.send_to_client(nickname,{
                "type":"error",
                "message":"Mensagem invalida"
            })
        else:
            send_direct(client_socket,{
                "type":"register_error",
                "message":"Mensagem de registro invalida"
            })

    except ConnectionResetError:
        logger.warning("Erro na conexão %s:%s", *address, error)

    finally:
        if nickname is not None:
            removed = room.unregister(nickname, client_socket)

            if removed:
                room.broadcast({
                    "type":"notification",
                    "event":"user_left",
                    "nickname":nickname,
                    "content":f"{nickname}, saiu da sala"
                })

        client_socket.close()
        logger.info("Conexao encerrada:%s",address)
        



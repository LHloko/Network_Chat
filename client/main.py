"""
# Interface de terminal e interação com o usuário
"""

import socket 
import threading
import queue

from client.protocol import(
    ProtocolError,
    encode_message,
    decode_message,
)

BUFFER_SIZE = 4096
DEFAULT_PORT = 5000

class MessageReader:
    """Le as mensagens JSON Line de um socket TCP"""

    def __init__(self):
        self.buffer = bytearray()

    def receive(self,client_socket):
        """
        Recebe uma mensagem completa.
        Acumula os bytes recebidos até encontrar uma quebra de linha.
        Retorna None caso a conexao seja encerrada.
        """

        while b"\n" not in self.buffer:
            data = client_socket.recv(BUFFER_SIZE)

            if not data:
                return None

            self.buffer.extend(data)

        line,_,remaining = self.buffer.partition(b"\n")
        self.buffer = bytearray(remaining)

        if not line:
            raise ProtocolError("Mensagem vazia recebida")

        return decode_message(bytes(line))

def send_message(client_socket, message):
    """
    Codifica e envia uma mensagem pelo socket 
    """

    encoded = encode_message(message)
    client_socket.sendall(encoded)

def register(client_socket,nickname,reader):
    """
    Opera o registro de um user no servidor
    """

    send_message(client_socket,{
        "type":"register",
        "nickname":nickname
        },           
    )

    response = reader.receive(client_socket)

    if response is None:
        print("O servidor encerrou a conexao.")
        return False

    if response.get("type") == "register_ok":
        print(f"Registro realizado com sucesso: {nickname}")
        return True

    if response.get("type") == "error":
        print(f"Erro no registro:{response.get('message','Erro desconhecido')}")
        return False

    print(f"Resposta inesperada do servidor:{response}")
    return False 

def display_message(message):
    """
    Apresenta uma mensagem recebida no terminal
    """

    message_type = message.get("type")

    if message_type == "public":
        sender = message.get("sender","Desconhecido")
        content = message.get("content","")

        print(f"\n[PUBLICO] {sender}: {content}")


    elif message_type == "private":
        sender = message.get("sender","Desconhecido")
        content = message.get("content","")

        print(f"\n[PRIVADO] {sender}: {content}")

    elif message_type == "user_list":
        users = message.get("users", [])

        print(f"\n--- USUARIOS CONECTADOS ---")
        for user in users:
            print(f"- {user}")
        print("------------------------------")
        
    elif message_type == "notification":
        event = message.get("event", "")
        nickname = message.get("nickname","")
        description = message.get("message","")

        if event == "user_joined":
            print(f"\n[ENTRADA] {description or nickname}")

        elif event == "user_left":
            print(f"\n[SAIDA] {description or nickname}")

        else:
            print(f"\n[NOTIFICACAO] {description or event}")

    elif message_type == "error":
        print(f"\n[ERRO] {message.get('message', 'Erro desconhecido')}")

    else:
        print(f"\n[OLHA A MENSAGEM] {message}")

def receive_messages(client_socket,reader,event_queue, stop_event):
    """
    Thread responsavel por receber mensagens continuamente.
    Enquanto essa funcao aguarda dados do servidor, a thread principal continua 
    recebendo comandos do usuario.
    """

    try:
        while not stop_event.is_set():
            message = reader.receive(client_socket)

            if message is None:
                if not stop_event.is_set():
                    event_queue.put(("disconnected",None))

                stop_event.set()
                break

            event_queue.put(("message",message))

    except ProtocolError as exc:
        if not stop_event.is_set():
            event_queue.put(("protocol_error", str(exc)))

        stop_event.set()

    except OSError as exc:
        if not stop_event.is_set():
            event_queue.put(("disconnected", str(exc)))

        stop_event.set()

def read_commands(event_queue, stop_event):
    """
    Thread responsável pela entrada do usuário.

    A entrada é encaminhada para a fila, permitindo que
    a thread principal continue monitorando a conexão.
    """

    while not stop_event.is_set():

        try:
            command = input("> ")

        except EOFError:
            event_queue.put(("input_closed", None))
            return

        except KeyboardInterrupt:
            event_queue.put(("input_closed", None))
            return

        event_queue.put(("command", command.strip()))

def print_help():
    """
    Apresenta os comandos disponiveis 
    """

    print("""
========== COMANDOS DO BAIANO_SKYNET_CHAT ==========

/all <mensagem>             Enviar mensagem pública
/msg <usuario> <mensagem>   Enviar mensagem privada
/list                       Listar usuários conectados
/help                       Mostrar comandos disponíveis
/quit                       Sair do chat

====================================================
""")




def process_command(client_socket, command):
    """
    Interpreta e envia os comandos enviados pelos usuarios
    """

    if command.startswith("/all "):
        content = command[len("/all "):].strip()

        if not content:
            print("A mensagem publica nao pode ser vazia.")
            return True

        send_message(
            client_socket,
            {
                "type":"public",
                "content":content,
            }
        )

    elif command.startswith("/msg "):
        parts = command.split(maxsplit=2)

        if len(parts) < 3:
            print("Uso correto: /msg <usuario> <mesagem>")
            return True

        recipient = parts[1]
        content = parts[2]

        if not content:
            print("A mensagem privada nao pode estar vazia")
            return True

        send_message(
            client_socket,
            {
                "type": "private",
                "recipient": recipient,
                "content": content,
            }
        )

    elif command.strip() == "/list":
        send_message(
            client_socket,
            {
                "type":"list",
            }
        )

    elif command.strip() == "/help":
        print_help()

    elif command.strip() == "/quit":
        send_message(
            client_socket,
            {
                "type":"disconnect",
            }
        )

        return False

    else:
        print("Comando desconhecido. Digite /help para consultar os comandos.")

    return True

def run_chat(client_socket, reader):
    """
    Controla o ciclo de vida da sessao do cliente 
    """

    event_queue = queue.Queue()
    stop_event = threading.Event()

    receiver = threading.Thread(
        target = receive_messages,
        args = (client_socket, reader, event_queue, stop_event),
        daemon = True,
        name = "chat-receiver",
    )

    input_thread = threading.Thread(
        target = read_commands,
        args=(event_queue, stop_event),
        daemon=True,
        name="chat-input",
    )

    receiver.start()
    input_thread.start()

    try:
        while not stop_event.is_set():
            
            try:
                event, payload = event_queue.get(timeout=0.2)

            except queue.Empty:
                continue

            if event == "message":
                display_message(payload)

            elif event == "command":
                if not payload:
                    continue

                should_continue = process_command(
                    client_socket,
                    payload,
                )

                if not should_continue:
                    break

            elif event == "disconnected":
                print("\nO servidor morreu e encerrou a conexao")
                break

            elif event == "protocol_error":
                print(f"\nErro no protocolo: {payload}")
                break

            elif event == "input_closed":
                print("\nEntrada encerrada. Desconectando...")

    finally:
        stop_event.set()

        try:
            client_socket.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass

        client_socket.close()
        receiver.join(timeout=1)
        print("Conexao encerrada!")


def main():
    host = input("Endereco IP do servidor [127.0.0.1]: ").strip()

    if not host:
        host="127.0.0.1"

    port_input=input(f"Porta [{DEFAULT_PORT}]: ").strip()

    try:
        port = int(port_input) if port_input else DEFAULT_PORT

        if not 1<= port <= 65535:
            raise ValueError

    except ValueError:
        print("Port invalida.")
        return

    nickname = input("Digite seu apelido: ").strip()

    if not nickname:
        print("O apelido nao pode ser vazio")
        return 

    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        print(f"Conectado a {host}:{port}...")
        
        client_socket.connect((host,port))
        
        print("Conexao estabelecida")

        reader = MessageReader()

        if not register(client_socket, nickname, reader):
            return

        print(f"Ben-viado ao chat {nickname}!")
        
        print_help()

        run_chat(client_socket, reader)

    except ConnectionRefusedError:
        print("O servidor recusou a conexao")

    except OSError as exc:
        print(f"Erro de conexao: {exc}")

    except ProtocolError as exc:
        print(f"Erro no protocolo: {exc}")

    finally:
        try:
            client_socket.shutdown(socket.SHUT_RDWR)

        except OSError:
            pass

        client_socket.close()

        print("Conexao encerrada, eh tudo por hoje!")       


if __name__ == "__main__":
    main()




















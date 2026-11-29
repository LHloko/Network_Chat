"""
# Codificar e descodificar as mensagens
"""

import json 
from typing import Any 

class ProtocolError(Exception):
    """Erro relacionado a codificacao ou decodificacao do protocolo."""

def encode_message(message: dict[str, Any]) -> bytes:
    """
    Seriliza uma mensagem Python para JSON Lines.

        Args: 
            message: Dicionario contendo os dados da mensagem.

        Returns:
            Mensagem JSON codificada um UTF-8 e termina em newline.
    """
    try: 
        serialized = json.dumps(message, ensure_ascii=False)
        return (serialized + "\n").encode("utf-8")
    
    except (TypeError, ValueError) as exc:
        raise ProtocolError("Não foi possivel codificar a mensagem.") from exc

def decode_message(data:bytes) -> dict[str,Any]:
    """
    Desserializa uma mensagem JSON recebida.

        Args:
            data: Mensagem JSON em bytes, sem necessidade de remover newline.

        Returns:
            Dicionário contendo os dados recebidos.
    """
    try: 
        message = json.loads(data.decode("utf-8"))

        if not isinstance(message,dict):
            raise ProtocolError("A mensagem deve ser um objeto JSON.")

        if not isinstance(message.get("type"), str):
            raise ProtocolError("A mensagem deve possuir um campo 'type' válido.")

        return message

    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ProtocolError("Mensagem JSON inválida.") from exc
"""
# Comunicação com o protocol do servidor
"""

from server.protocol import(
    ProtocolError,
    encode_message,
    decode_message,
)

all = [
    "ProtocolError",
    "encode_message",
    "decode_message",
]
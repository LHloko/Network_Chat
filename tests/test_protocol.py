import pytest

from server.protocol import (
    ProtocolError,
    encode_message,
    decode_message,
)

def test_encode_message():
    message={
        "type":"public",
        "content":"Olá, skylab"
    }

    result = encode_message(message)

    assert isinstance(result,bytes)
    assert result.endswith(b"\n")

def test_decode_message():
    data=b'{"type":"public","content":"Ola,skylab"}\n'

    result = decode_message(data)

    assert result["type"] == "public"
    assert result["content"] == "Ola,skylab"

def test_unicode_message():
    message = {
    "type": "public",
    "content": "Olá, mundo! çãõ"
    }

    result = decode_message(encode_message(message))

    assert result == message

def test_decode_invalid_json():
    with pytest.raises(ProtocolError):
        decode_message(b'{"type":invalid}\n')

def test_decode_non_object_json():
    with pytest.raises(ProtocolError):
        decode_message(b'["public", "hello"]\n')

def test_decode_without_type():
    with pytest.raises(ProtocolError):
        decode_message(b'{"content":"Hello"}\n')

def test_encode_invalid_object():
    with pytest.raises(ProtocolError):
        encode_message({"type": "public", "content": object()})
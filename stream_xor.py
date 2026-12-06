"""Stream XOR untuk demonstrasi perkuliahan."""
import base64
import hmac
import json
import secrets


def keystream(key, nonce, length):
    stream = bytearray()
    for counter in range((length + 31) // 32):
        block = hmac.digest(key, b"stream\0" + nonce + counter.to_bytes(8, "big"), "sha256")
        stream.extend(block)
    return stream[:length]


def xor_bytes(data, key, nonce):
    return bytes(value ^ mask for value, mask in zip(data, keystream(key, nonce, len(data))))


def encrypt(record, key):
    nonce = secrets.token_bytes(16)
    plaintext = json.dumps(record, ensure_ascii=False).encode("utf-8")
    ciphertext = xor_bytes(plaintext, key, nonce)
    tag = hmac.digest(key, b"tag\0" + nonce + ciphertext, "sha256")
    return base64.b64encode(nonce + tag + ciphertext).decode("ascii")


def decrypt(payload, key):
    raw = base64.b64decode(payload, validate=True)
    nonce, tag, ciphertext = raw[:16], raw[16:48], raw[48:]
    expected = hmac.digest(key, b"tag\0" + nonce + ciphertext, "sha256")
    if len(raw) <= 48 or not hmac.compare_digest(tag, expected):
        raise ValueError("Data terenkripsi gagal diverifikasi.")
    return json.loads(xor_bytes(ciphertext, key, nonce).decode("utf-8"))

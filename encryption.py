import os
import hashlib
import json
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def hash_password(password: str) -> str:
    """Hash password to create a unique vault identifier"""
    return hashlib.sha256(password.encode()).hexdigest()

def generate_key(password: str) -> bytes:
    return password.encode("utf-8").ljust(32, b"0")[:32]

def encrypt_data(key: bytes, data: bytes) -> bytes:
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)
    ciphertext = aesgcm.encrypt(nonce, data, None)
    return nonce + ciphertext

def decrypt_data(key: bytes, data: bytes) -> bytes:
    aesgcm = AESGCM(key)
    nonce = data[:12]
    ciphertext = data[12:]
    return aesgcm.decrypt(nonce, ciphertext, None)

def encrypt_vault(vault_data: dict, password: str) -> bytes:
    """Encrypt entire vault dictionary"""
    key = generate_key(password)
    json_data = json.dumps(vault_data).encode()
    return encrypt_data(key, json_data)

def decrypt_vault(encrypted_data: bytes, password: str) -> dict:
    """Decrypt entire vault dictionary"""
    key = generate_key(password)
    json_data = decrypt_data(key, encrypted_data)
    return json.loads(json_data.decode())
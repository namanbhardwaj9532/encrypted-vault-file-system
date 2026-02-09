import os, hashlib, json
from encryption import encrypt_data, decrypt_data, generate_key

VAULT_DIR = "vaults"
os.makedirs(VAULT_DIR, exist_ok=True)

# Server-side vault cache
VAULT_STATE = {}

def get_vault_path(password: str):
    """Each password maps to its own unique vault file."""
    vault_hash = hashlib.sha256(password.encode()).hexdigest()[:16]
    return os.path.join(VAULT_DIR, f"vault_{vault_hash}.vfs")

def save_vault_to_disk(key, structure, path):
    """Save vault to disk encrypted"""
    encrypted = encrypt_data(key, json.dumps(structure).encode())
    with open(path, "wb") as f:
        f.write(encrypted)

def create_new_vault(password: str):
    """Create a new vault for given password"""
    vault_path = get_vault_path(password)
    key = generate_key(password)
    
    if not os.path.exists(vault_path):
        structure = {"root": {"type": "folder", "children": {}}}
        encrypted = encrypt_data(key, json.dumps(structure).encode())
        with open(vault_path, "wb") as f:
            f.write(encrypted)
        return True
    return False

def unlock_vault_file(password: str):
    """Unlock and load vault from disk"""
    vault_path = get_vault_path(password)
    
    if not os.path.exists(vault_path):
        return None, None, "No vault found"
    
    key = generate_key(password)
    try:
        with open(vault_path, "rb") as f:
            data = f.read()
        decrypted = decrypt_data(key, data)
        structure = json.loads(decrypted.decode())
        return key, structure, vault_path
    except Exception:
        return None, None, "Invalid password or corrupted vault"
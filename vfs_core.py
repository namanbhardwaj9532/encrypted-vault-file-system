import json, os, base64
from encryption import encrypt_data, decrypt_data, generate_key

VFS_FILE = "vault.vfs"

class VFS:
    """Virtual File System wrapper class"""
    def __init__(self, vault_data):
        self.structure = vault_data
    
    def create_file(self, folder_path, filename, file_content):
        """Create a file in the vault"""
        path_list = [p for p in folder_path.strip('/').split('/') if p]
        node = self.structure.get("root", {})
        for part in path_list:
            node = node.get("children", {}).get(part)
            if not node or node["type"] != "folder":
                raise FileNotFoundError("Folder not found.")
        node["children"][filename] = {
            "type": "file",
            "data": base64.b64encode(file_content).decode()
        }
    
    def read_file(self, file_path):
        """Read file from vault"""
        path_list = [p for p in file_path.strip('/').split('/') if p]
        filename = path_list.pop()
        node = self.structure.get("root", {})
        for part in path_list:
            node = node.get("children", {}).get(part)
            if not node or node["type"] != "folder":
                raise FileNotFoundError("Folder not found.")
        file_node = node["children"].get(filename)
        if not file_node or file_node["type"] != "file":
            raise FileNotFoundError("File not found.")
        return base64.b64decode(file_node["data"])
    
    def delete(self, item_path):
        """Delete file or folder"""
        path_list = [p for p in item_path.strip('/').split('/') if p]
        name = path_list.pop()
        node = self.structure.get("root", {})
        for part in path_list:
            node = node.get("children", {}).get(part)
            if not node or node["type"] != "folder":
                raise FileNotFoundError("Folder not found.")
        if name in node["children"]:
            del node["children"][name]
        else:
            raise FileNotFoundError("Item not found.")
    
    def create_folder(self, folder_path, folder_name):
        """Create a new folder"""
        path_list = [p for p in folder_path.strip('/').split('/') if p]
        node = self.structure.get("root", {})
        for part in path_list:
            node = node.get("children", {}).get(part)
            if not node or node["type"] != "folder":
                raise FileNotFoundError("Folder not found.")
        if folder_name not in node["children"]:
            node["children"][folder_name] = {"type": "folder", "children": {}}
    
    def list_directory(self, folder_path):
        """List contents of a directory"""
        path_list = [p for p in folder_path.strip('/').split('/') if p]
        node = self.structure.get("root", {})
        for part in path_list:
            node = node.get("children", {}).get(part)
            if not node or node["type"] != "folder":
                raise FileNotFoundError("Folder not found.")
        return node.get("children", {})

# Legacy functions (kept for backward compatibility)
def create_vault(password: str):
    key = generate_key(password)
    if not os.path.exists(VFS_FILE):
        structure = {"root": {"type": "folder", "children": {}}}
        encrypted = encrypt_data(key, json.dumps(structure).encode())
        with open(VFS_FILE, "wb") as f:
            f.write(encrypted)
    return key

def load_vault(password: str):
    if not os.path.exists(VFS_FILE):
        raise FileNotFoundError("Vault not found.")
    key = generate_key(password)
    with open(VFS_FILE, "rb") as f:
        data = f.read()
    try:
        decrypted = decrypt_data(key, data)
        structure = json.loads(decrypted.decode())
        return key, structure
    except Exception:
        raise ValueError("Invalid password or corrupted vault.")

def save_vault(key: bytes, structure: dict):
    encrypted = encrypt_data(key, json.dumps(structure).encode())
    with open(VFS_FILE, "wb") as f:
        f.write(encrypted)
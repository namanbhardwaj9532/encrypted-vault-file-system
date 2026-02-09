from vfs_core import VFS

def _build_path(folder_path_list):
    """Convert folder path list to string path"""
    if not folder_path_list:
        return "/"
    return "/" + "/".join(folder_path_list)

def handle_file_upload(structure, folder_path, file):
    """Upload file to vault"""
    vfs = VFS(structure)
    path_str = _build_path(folder_path)
    vfs.create_file(path_str, file.filename, file.read())
    
def handle_folder_creation(structure, folder_path, folder_name):
    """Create folder in vault"""
    vfs = VFS(structure)
    path_str = _build_path(folder_path)
    vfs.create_folder(path_str, folder_name)

def handle_text_file_creation(structure, folder_path, filename, content):
    """Create text file in vault"""
    if not filename.endswith(".txt"):
        filename += ".txt"
    vfs = VFS(structure)
    path_str = _build_path(folder_path)
    vfs.create_file(path_str, filename, content.encode())

def handle_file_deletion(structure, folder_path, name):
    """Delete file or folder"""
    vfs = VFS(structure)
    path_str = _build_path(folder_path)
    item_path = f"{path_str.rstrip('/')}/{name}" if path_str != "/" else f"/{name}"
    vfs.delete(item_path)

def get_file_data(structure, folder_path, filename):
    """Get file content for download/preview"""
    vfs = VFS(structure)
    path_str = _build_path(folder_path)
    file_path = f"{path_str.rstrip('/')}/{filename}" if path_str != "/" else f"/{filename}"
    return vfs.read_file(file_path)

def get_preview_mimetype(filename):
    """Determine mimetype for preview"""
    ext = filename.lower().split('.')[-1]
    if ext in ["png", "jpg", "jpeg", "gif"]:
        return f"image/{ext if ext != 'jpg' else 'jpeg'}"
    elif ext == "pdf":
        return "application/pdf"
    elif ext in ["txt", "log", "md", "json", "csv"]:
        return "text/plain"
    else:
        return "application/octet-stream"
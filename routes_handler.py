from flask import render_template, request, redirect, send_file, session, flash
import io
from vault_manager import VAULT_STATE, get_vault_path, save_vault_to_disk, create_new_vault, unlock_vault_file
from file_handler import (
    handle_file_upload, handle_folder_creation, handle_text_file_creation,
    handle_file_deletion, get_file_data, get_preview_mimetype
)

def register_routes(app):
    """Register all Flask routes"""
    
    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/create_vault", methods=["POST"])
    def create_vault_route():
        password = request.form["password"]
        
        if create_new_vault(password):
            flash("✅ Vault created successfully!")
        else:
            flash("⚠ Vault already exists for this password.")
        return redirect("/")

    @app.route("/unlock_vault", methods=["POST"])
    def unlock_vault():
        password = request.form["password"]
        key, structure, vault_path = unlock_vault_file(password)

        if key is None:
            flash(f"❌ {vault_path}")
            return redirect("/")

        session["key"] = key.hex()
        session["vault_path"] = vault_path
        session["path"] = []
        VAULT_STATE[vault_path] = structure

        flash("🔓 Vault unlocked!")
        return redirect("/explorer")

    @app.route("/explorer")
    def explorer():
        if "key" not in session:
            return redirect("/")

        vault_path = session["vault_path"]
        structure = VAULT_STATE.get(vault_path)
        if structure is None:
            flash("⚠ Session expired. Please unlock your vault again.")
            return redirect("/")

        path = session.get("path", [])
        node = structure["root"]
        for part in path:
            node = node["children"][part]
        items = node["children"]
        return render_template("explorer.html", items=items, path=path)

    @app.route("/open/<folder>")
    def open_folder(folder):
        path = session.get("path", [])
        path.append(folder)
        session["path"] = path
        return redirect("/explorer")

    @app.route("/back")
    def go_back():
        path = session.get("path", [])
        if path:
            path.pop()
        session["path"] = path
        return redirect("/explorer")

    @app.route("/upload", methods=["POST"])
    def upload_file():
        if "key" not in session:
            return redirect("/")
        file = request.files["file"]
        if not file:
            return redirect("/explorer")

        vault_path = session["vault_path"]
        structure = VAULT_STATE.get(vault_path)
        folder_path = session["path"]

        handle_file_upload(structure, folder_path, file)

        key = bytes.fromhex(session["key"])
        save_vault_to_disk(key, structure, vault_path)
        VAULT_STATE[vault_path] = structure
        flash(f"✅ File '{file.filename}' uploaded successfully!")
        return redirect("/explorer")

    @app.route("/create_folder", methods=["POST"])
    def create_folder_route():
        name = request.form["folder_name"]
        vault_path = session["vault_path"]
        structure = VAULT_STATE.get(vault_path)
        folder_path = session["path"]

        handle_folder_creation(structure, folder_path, name)
        key = bytes.fromhex(session["key"])
        save_vault_to_disk(key, structure, vault_path)
        VAULT_STATE[vault_path] = structure

        flash(f"📁 Folder '{name}' created successfully!")
        return redirect("/explorer")

    @app.route("/download/<filename>")
    def download_file(filename):
        vault_path = session["vault_path"]
        structure = VAULT_STATE.get(vault_path)
        folder_path = session["path"]
        data = get_file_data(structure, folder_path, filename)
        return send_file(io.BytesIO(data), as_attachment=True, download_name=filename)

    @app.route("/delete/<name>")
    def delete_item_route(name):
        vault_path = session["vault_path"]
        structure = VAULT_STATE.get(vault_path)
        folder_path = session["path"]

        handle_file_deletion(structure, folder_path, name)
        key = bytes.fromhex(session["key"])
        save_vault_to_disk(key, structure, vault_path)
        VAULT_STATE[vault_path] = structure

        flash(f"🗑 '{name}' deleted successfully!")
        return redirect("/explorer")

    @app.route("/logout")
    def logout():
        vault_path = session.get("vault_path")
        if vault_path:
            VAULT_STATE.pop(vault_path, None)
        session.clear()
        flash("🔒 Vault locked and session cleared.")
        return redirect("/")

    @app.route("/write_text", methods=["POST"])
    def write_text_file():
        if "key" not in session:
            return redirect("/")

        filename = request.form["filename"].strip()
        content = request.form["content"]

        if not filename:
            flash("❌ Filename cannot be empty!")
            return redirect("/explorer")

        vault_path = session["vault_path"]
        structure = VAULT_STATE.get(vault_path)
        folder_path = session["path"]

        handle_text_file_creation(structure, folder_path, filename, content)

        key = bytes.fromhex(session["key"])
        save_vault_to_disk(key, structure, vault_path)
        VAULT_STATE[vault_path] = structure

        flash(f"📝 Text file '{filename}' created successfully!")
        return redirect("/explorer")

    @app.route("/preview/<filename>")
    def preview_file(filename):
        if "key" not in session:
            return redirect("/")

        vault_path = session["vault_path"]
        structure = VAULT_STATE.get(vault_path)
        folder_path = session["path"]
        data = get_file_data(structure, folder_path, filename)
        mimetype = get_preview_mimetype(filename)

        return send_file(
            io.BytesIO(data),
            mimetype=mimetype,
            as_attachment=False,
            download_name=filename
        )
from flask import Flask, request, jsonify, render_template, send_from_directory
from werkzeug.utils import secure_filename
import os

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")

if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

app.config["UPLOAD_FOLDER"] = UPLOAD_DIR

def is_video_file(mimetype: str) -> bool:
    return isinstance(mimetype, str) and mimetype.startswith("video/")

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"error": "no_file"}), 400
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "empty_filename"}), 400
    if not is_video_file(file.mimetype):
        return jsonify({"error": "invalid_type", "mimetype": file.mimetype}), 400
    filename = secure_filename(file.filename)
    save_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file.save(save_path)
    return jsonify({"ok": True, "filename": filename, "path": f"/files/{filename}"}), 200

@app.route("/files/<path:filename>", methods=["GET", "DELETE"])
def serve_uploaded(filename: str):
    if request.method == "GET":
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)
    base = os.path.basename(filename)
    safe = secure_filename(base)
    if not safe:
        return jsonify({"error": "invalid_filename"}), 400
    target = os.path.join(app.config["UPLOAD_FOLDER"], safe)
    if not os.path.exists(target):
        return jsonify({"error": "not_found"}), 404
    try:
        os.remove(target)
        return jsonify({"ok": True, "filename": safe}), 200
    except OSError:
        return jsonify({"error": "delete_failed"}), 500

@app.route("/delete", methods=["POST"])
def delete_file():
    filename = request.json.get("filename") if request.is_json else request.form.get("filename")
    if not filename:
        return jsonify({"error": "no_filename"}), 400
    base = os.path.basename(filename)
    safe = secure_filename(base)
    if not safe:
        return jsonify({"error": "invalid_filename"}), 400
    target = os.path.join(app.config["UPLOAD_FOLDER"], safe)
    if not os.path.exists(target):
        return jsonify({"error": "not_found"}), 404
    try:
        os.remove(target)
        return jsonify({"ok": True, "filename": safe}), 200
    except OSError:
        return jsonify({"error": "delete_failed"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

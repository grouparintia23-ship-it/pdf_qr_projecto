import os
import base64
import qrcode
import requests
from flask import Flask, request, render_template_string
from werkzeug.utils import secure_filename

# Configuración Flask
app = Flask(__name__)
QR_FOLDER = 'static/qr_codes'
TEMP_FOLDER = 'temp'

# 🔐 GitHub
GITHUB_USER = 'jairovargas1418'  # ← tu usuario confirmado
GITHUB_REPO = 'pdf-publicos'     # ← tu repositorio
GITHUB_TOKEN = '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'  # ← tu token personal
GITHUB_BRANCH = 'main'

# 🌐 Dominio GitHub Pages
GITHUB_PAGES_URL = f'https://{GITHUB_USER}.github.io/{GITHUB_REPO}'

# Crear carpetas si no existen
os.makedirs(QR_FOLDER, exist_ok=True)
os.makedirs(TEMP_FOLDER, exist_ok=True)

# Subir archivo a GitHub
def upload_to_github(filepath, filename):
    with open(filepath, 'rb') as f:
        content = base64.b64encode(f.read()).decode()

    url = f"https://api.github.com/repos/{GITHUB_USER}/{GITHUB_REPO}/contents/{filename}"
    headers = {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3+json"
    }
    data = {
        "message": f"Subir {filename}",
        "content": content,
        "branch": GITHUB_BRANCH
    }

    response = requests.put(url, headers=headers, json=data)
    if response.status_code in [201, 200]:
        return f"{GITHUB_PAGES_URL}/{filename}"
    elif response.status_code == 422:
        return f"{GITHUB_PAGES_URL}/{filename}"  # Ya existe, reutilizamos el enlace
    else:
        raise Exception(f"Error al subir a GitHub: {response.status_code} → {response.text}")

# Ruta principal
@app.route('/', methods=['GET', 'POST'])
def upload_pdf():
    if request.method == 'POST':
        file = request.files['pdf']
        if file and file.filename.endswith('.pdf'): # type: ignore
            filename = secure_filename(file.filename) # type: ignore
            local_path = os.path.join(TEMP_FOLDER, filename)
            file.save(local_path)

            public_url = upload_to_github(local_path, filename)

            qr_img = qrcode.make(public_url)
            qr_path = os.path.join(QR_FOLDER, f"{filename}.png")
            qr_img.save(qr_path) # type: ignore

            return render_template_string("""
                <h2>✅ Archivo subido a GitHub Pages</h2>
                <p><a href="{{ url }}" target="_blank">📄 Abrir PDF público</a></p>
                <img src="{{ qr_path }}" alt="Código QR">
            """, url=public_url, qr_path=f"/{qr_path}")
    return '''
        <h1>📤 Sube tu archivo PDF</h1>
        <form method="post" enctype="multipart/form-data">
            <input type="file" name="pdf">
            <input type="submit" value="Generar QR público">
        </form>
    '''

# Ejecutar la app
if __name__ == '__main__':
    app.run(debug=True)

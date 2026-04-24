from flask import Flask, request, jsonify
import requests
import os
from flask_cors import CORS

app = Flask(__name__)
CORS(app) # Permite que cualquier pagina web se conecte a tu API

# Tu clave privada embebida para que siga siendo Ilimitada y sin autenticacion
API_KEY = os.environ.get("ACEMUSIC_API_KEY", "6ea2358a03c7470da5cb0a45e63024dc")

@app.route('/')
def home():
    return jsonify({
        "api": "Estudio de Canciones IA (Servidor Render)",
        "status": "online",
        "caracteristica": "Sin limite de 60 segundos. Soporta canciones de hasta 10 minutos.",
        "version": "4.0 Larga Duracion"
    })

@app.route('/api', methods=['POST'])
def generate_song():
    data = request.json or {}
    prompt = data.get("prompt", "pop song")
    lyrics = data.get("lyrics", "")
    duration = data.get("duration", 120) # Por defecto 2 minutos

    url = "https://api.acemusic.ai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "acemusic/acestep-v1.5-xl-turbo",
        "messages": [{"role": "user", "content": lyrics}] if lyrics else [],
        "audio_config": {
            "prompt": prompt,
            "duration": duration,
            "format": "mp3",
            "instrumental": False,
            "vocal_language": "es"
        }
    }

    try:
        # Timeout gigante de 15 minutos para que Python espere pacientemente
        response = requests.post(url, headers=headers, json=payload, timeout=900)
        if response.status_code == 200:
            res_data = response.json()
            # Extraer el audio en Base64
            audio_url = res_data["choices"][0]["message"]["audio"][0]["audio_url"]["url"]
            return jsonify({"success": True, "audio_url": audio_url, "message": "Cancion generada con exito."})
        else:
            return jsonify({"success": False, "error": response.text}), response.status_code
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)

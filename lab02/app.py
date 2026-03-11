from flask import Flask, request, jsonify, render_template
from cipher.caesar import CaesarCipher
from cipher.vigenere import VigenereCipher
from cipher.railfence import RailFenceCipher
from cipher.playfair import PlayFairCipher
from cipher.transposition import TranspositionCipher

app = Flask(__name__)

# Khởi tạo các instance logic
caesar_cipher = CaesarCipher()
vigenere_cipher = VigenereCipher()
rail_cipher = RailFenceCipher()
playfair_cipher = PlayFairCipher()
transposition_cipher = TranspositionCipher()

# ----------------------------------------------------------------
# WEB ROUTES - Dành cho giao diện trình duyệt (HTML Templates)
# ----------------------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/caesar")
def caesar_page():
    return render_template("caesar.html")

@app.route("/vigenere")
def vigenere_page():
    return render_template("vigenere.html")

@app.route("/railfence")
def railfence_page():
    return render_template("railfence.html")

@app.route("/playfair")
def playfair_page():
    return render_template("playfair.html")

@app.route("/transposition")
def transposition_page():
    return render_template("transposition.html")

# --- Xử lý Form từ giao diện Web ---

@app.route("/caesar/encrypt", methods=["POST"])
def caesar_web_encrypt():
    text = request.form.get('inputPlainText')
    key = int(request.form.get('inputKeyPlain', 0))
    result = caesar_cipher.encrypt_text(text, key)
    return jsonify({'result': result})

@app.route("/vigenere/encrypt", methods=["POST"])
def vigenere_web_encrypt():
    text = request.form.get('plain_text')
    key = request.form.get('key')
    result = vigenere_cipher.vigenere_encrypt(text, key)
    return jsonify({'result': result})

@app.route("/railfence/encrypt", methods=["POST"])
def railfence_web_encrypt():
    text = request.form.get('plain_text')
    rails = int(request.form.get('rails', 3))
    result = rail_cipher.encrypt_text(text, rails)
    return jsonify({'result': result})

@app.route("/playfair/encrypt", methods=["POST"])
def playfair_web_encrypt():
    text = request.form.get('plain_text')
    key = request.form.get('key')
    matrix = playfair_cipher.create_playfair_matrix(key)
    result = playfair_cipher.playfair_encrypt(text, matrix)
    return jsonify({'result': result})

@app.route("/transposition/encrypt", methods=["POST"])
def transposition_web_encrypt():
    text = request.form.get('plain_text')
    key = int(request.form.get('key', 1))
    result = transposition_cipher.encrypt(text, key)
    return jsonify({'result': result})

# ----------------------------------------------------------------
# API ROUTES - Dành cho Postman (JSON Payload)
# ----------------------------------------------------------------

@app.route("/api/caesar/encrypt", methods=["POST"])
def caesar_encrypt_api():
    data = request.json
    result = caesar_cipher.encrypt_text(data['plain_text'], int(data['key']))
    return jsonify({'encrypted_message': result})

@app.route("/api/vigenere/encrypt", methods=["POST"])
def vigenere_encrypt_api():
    data = request.json
    result = vigenere_cipher.vigenere_encrypt(data['plain_text'], data['key'])
    return jsonify({'encrypted_message': result})

@app.route("/api/railfence/encrypt", methods=["POST"])
def rail_encrypt_api():
    data = request.json
    result = rail_cipher.encrypt_text(data.get('plain_text'), int(data.get('rails', 3)))
    return jsonify({'encrypted_text': result})

@app.route("/api/playfair/encrypt", methods=["POST"])
def playfair_encrypt_api():
    data = request.json
    matrix = playfair_cipher.create_playfair_matrix(data['key'])
    result = playfair_cipher.playfair_encrypt(data['plain_text'], matrix)
    return jsonify({'encrypted_text': result})

@app.route("/api/transposition/encrypt", methods=["POST"])
def transposition_encrypt_api():
    data = request.json
    result = transposition_cipher.encrypt(data.get('plain_text'), int(data.get('key')))
    return jsonify({'encrypted_text': result})

# ----------------------------------------------------------------

if __name__ == "__main__":
    # Đang chạy trên port 5050 như yêu cầu
    app.run(host="0.0.0.0", port=5050, debug=True)
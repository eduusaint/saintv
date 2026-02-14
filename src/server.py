import mercadopago
from flask import Flask, request, jsonify
from flask_cors import CORS

# Configuração
ACCESS_TOKEN = "APP_USR-1385098751901744-021416-5116cf7873592baf700d6d20b719bed6-1373774521"
app = Flask(__name__, static_folder="web", static_url_path="")
CORS(app) # Permite chamadas do frontend

# Inicializa SDK
sdk = mercadopago.SDK(ACCESS_TOKEN)

@app.route("/")
def home():
    # Serve o index.html quando acessar a raiz
    return app.send_static_file("index.html")

@app.route("/api/create_pix", methods=["POST"])
def create_pix():
    try:
        data = request.json
        amount = float(data.get("price"))
        description = data.get("description")
        email = data.get("email", "eduuusaint@gmail.com") # Email padrão se não vier
        
        payment_data = {
            "transaction_amount": amount,
            "description": description,
            "payment_method_id": "pix",
            "payer": {
                "email": email
            }
        }

        result = sdk.payment().create(payment_data)
        payment = result["response"]
        
        if result["status"] == 201:
            return jsonify({
                "id": payment["id"],
                "qr_code": payment["point_of_interaction"]["transaction_data"]["qr_code"],
                "qr_code_base64": payment["point_of_interaction"]["transaction_data"]["qr_code_base64"],
                "status": payment["status"]
            })
        else:
            return jsonify({"error": "Erro ao criar PIX", "details": payment}), 400

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/check_status/<payment_id>", methods=["GET"])
def check_status(payment_id):
    try:
        result = sdk.payment().get(payment_id)
        payment = result["response"]
        
        return jsonify({
            "id": payment["id"],
            "status": payment["status"], # approved, pending, rejected
            "status_detail": payment["status_detail"]
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    print("Servidor SainTV rodando em http://localhost:5000")
    app.run(port=5000, debug=True)

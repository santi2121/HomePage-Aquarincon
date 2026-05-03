from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import mysql.connector
from gpt4all import GPT4All
import os
import threading
import uuid

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", os.urandom(24))

# ==============================
# CONFIGURACION BASE DE DATOS
# ==============================
db_config = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "acue_db",
}

# ==============================
# CONFIGURACION IA LOCAL GPT4ALL
# ==============================
MODEL_NAME = os.getenv("GPT4ALL_MODEL", "Meta-Llama-3-8B-Instruct.Q4_0.gguf")
LOCAL_MODEL_DIR = os.path.join(app.root_path, "models")
MODEL_PATH = os.getenv("GPT4ALL_MODEL_PATH")
if MODEL_PATH is None and os.path.exists(os.path.join(LOCAL_MODEL_DIR, MODEL_NAME)):
    MODEL_PATH = LOCAL_MODEL_DIR
model = None
model_error = None
model_lock = threading.Lock()

# Historial de conversacion en memoria por sesion.
chat_histories = {}

SYSTEM_PROMPT = (
    "Eres un asistente inteligente del sistema de acueducto comunitario. "
    "Ayudas a los usuarios con consultas sobre facturacion, pagos, estado de cuenta, "
    "reportes de danos, PQRS y gestion de usuarios. "
    "Responde siempre en espanol, de forma clara, amable y concisa. "
    "Si no tienes un dato exacto del usuario o de la base de datos, dilo y orienta el siguiente paso."
)


def get_model():
    """Carga GPT4All una sola vez, cuando el primer usuario usa el chat."""
    global model, model_error

    if model is not None:
        return model

    with model_lock:
        if model is not None:
            return model

        try:
            kwargs = {"allow_download": False, "device": "cpu"}
            if MODEL_PATH:
                kwargs["model_path"] = MODEL_PATH

            print(f"Cargando modelo IA local: {MODEL_NAME}")
            model = GPT4All(MODEL_NAME, **kwargs)
            model_error = None
            print("Modelo IA cargado correctamente.")
            return model
        except Exception as exc:
            model_error = str(exc)
            print(f"[ERROR IA] No se pudo cargar el modelo: {exc}")
            return None


def construir_prompt(mensaje, historial):
    lineas = [SYSTEM_PROMPT, ""]
    for turno in historial[-8:]:
        rol = "Usuario" if turno["rol"] == "usuario" else "Asistente"
        lineas.append(f"{rol}: {turno['texto']}")
    lineas.append(f"Usuario: {mensaje}")
    lineas.append("Asistente:")
    return "\n".join(lineas)


# ==============================
# RUTA PRINCIPAL
# ==============================
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        nombre = request.form.get("nombre")
        apellido = request.form.get("apellido")
        celular = request.form.get("celular")

        try:
            conexion = mysql.connector.connect(**db_config)
            cursor = conexion.cursor()
            sql = "INSERT INTO usuarios (nombre, apellido, celular) VALUES (%s, %s, %s)"
            cursor.execute(sql, (nombre, apellido, celular))
            conexion.commit()
            cursor.close()
            conexion.close()
            return "Datos guardados correctamente <a href='/'>Volver</a>"
        except mysql.connector.Error as err:
            return f"<h1>Error: {err}</h1><a href='/'>Volver</a>"

    return render_template("index.html")


# ==============================
# RUTA LOGIN
# ==============================
@app.route("/login")
def login():
    return render_template("login.html")


# ==============================
# RUTA PAGINA IA
# ==============================
@app.route("/ia")
def ia_page():
    if "chat_id" not in session:
        session["chat_id"] = str(uuid.uuid4())
    return render_template("IA.html")


@app.route("/IA")
def ia_page_legacy():
    return redirect(url_for("ia_page"))


# ==============================
# API CHAT GPT4ALL
# ==============================
@app.route("/api/ia", methods=["POST"])
def chat_api():
    data = request.get_json(silent=True) or {}
    mensaje = data.get("mensaje", "").strip()

    if not mensaje:
        return jsonify({"respuesta": "Por favor escribe un mensaje.", "error": True})

    chat_id = session.get("chat_id")
    if not chat_id:
        chat_id = str(uuid.uuid4())
        session["chat_id"] = chat_id

    historial = chat_histories.setdefault(chat_id, [])
    ia_model = get_model()

    if ia_model is None:
        detalle = f" Detalle: {model_error}" if model_error else ""
        return jsonify({
            "respuesta": (
                "La IA local aun no esta disponible. Verifica que el archivo del modelo "
                f'"{MODEL_NAME}" exista en la carpeta models del proyecto, en la cache local de GPT4All, '
                "o define GPT4ALL_MODEL_PATH."
                + detalle
            ),
            "error": True,
        }), 503

    try:
        prompt = construir_prompt(mensaje, historial)
        with model_lock:
            respuesta = ia_model.generate(
                prompt,
                max_tokens=512,
                temp=0.7,
                top_k=40,
                top_p=0.9,
            )

        respuesta = respuesta.strip()
        historial.append({"rol": "usuario", "texto": mensaje})
        historial.append({"rol": "asistente", "texto": respuesta})

        return jsonify({"respuesta": respuesta, "error": False})
    except Exception as exc:
        print(f"[ERROR IA] {exc}")
        return jsonify({
            "respuesta": "Ocurrio un error al procesar tu consulta. Intenta de nuevo.",
            "error": True,
        }), 500


@app.route("/api/IA", methods=["POST"])
def chat_api_legacy():
    return chat_api()


@app.route("/api/ia/limpiar", methods=["POST"])
def limpiar_chat():
    chat_id = session.get("chat_id")
    if chat_id and chat_id in chat_histories:
        chat_histories[chat_id] = []
    return jsonify({"ok": True})


@app.route("/api/IA/limpiar", methods=["POST"])
def limpiar_chat_legacy():
    return limpiar_chat()


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)

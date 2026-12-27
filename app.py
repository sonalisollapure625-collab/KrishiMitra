from flask import Flask, jsonify, request, render_template
from config import Config
from models import db, ChatMessage
from google import genai

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

client = genai.Client(api_key=app.config["GEMINI_API_KEY"])

with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "database": "connected"
    })


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}

    message = data.get("message", "").strip()
    language = data.get("language", "English")

    if not message:
        return jsonify({"error": "Please enter a question."}), 400

    if len(message) > 2000:
        return jsonify({"error": "Please keep your question under 2000 characters."}), 400

    if language not in ["English", "Kannada", "Hindi"]:
        language = "English"

    prompt = f"""
    You are KrishiMitra, a helpful agricultural assistant for Indian farmers.

    Answer in {language}.
    Use simple language that farmers can understand.
    Give practical and clear agricultural guidance.

    Important:
    - Do not invent pesticide or fertilizer dosages.
    - Ask for missing details when needed.
    - Remind farmers to consult agricultural experts for serious
      crop diseases or chemical treatment decisions.
    - Never claim that an uncertain diagnosis is confirmed.

    Farmer's question:
    {message}
    """

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        answer = response.text or "Sorry, I could not generate an answer."

        return jsonify({"reply": answer})

    except Exception:
        app.logger.exception("Gemini API request failed")
        return jsonify({
            "error": "Sorry, KrishiMitra could not connect to the AI service. Please try again."
        }), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)


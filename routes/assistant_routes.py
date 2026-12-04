"""Browser and API routes."""

from flask import Flask, jsonify, request, send_from_directory

from services.ai_service import AiServiceError
from services.jarvis_service import JarvisService


def register_routes(app: Flask, jarvis_service: JarvisService) -> None:
    @app.get("/")
    def home():
        return send_from_directory(app.root_path, "hud.html")

    @app.get("/style.css")
    def css():
        return send_from_directory(app.root_path, "style.css")

    @app.get("/script.js")
    def javascript():
        return send_from_directory(app.root_path, "script.js")

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"})

    @app.post("/ask")
    def ask():
        data = request.get_json(silent=True) or {}
        question = data.get("question", "").strip()

        if not question:
            return jsonify({"error": "Sawaal likho"}), 400

        try:
            response = jarvis_service.answer(question)
            return jsonify(
                {
                    "answer": response.answer,
                    "realtime": response.realtime,
                    "sources": response.sources,
                }
            )
        except AiServiceError as error:
            return jsonify({"error": str(error)}), 502

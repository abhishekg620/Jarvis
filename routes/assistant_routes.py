"""Browser, authentication, and chat API routes."""

import secrets
import re

from flask import Flask, jsonify, request, send_from_directory, session

from services.ai_service import AiServiceError
from services.account_store import AccountStore
from services.jarvis_service import JarvisService

EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def register_routes(
    app: Flask, jarvis_service: JarvisService, account_store: AccountStore
) -> None:
    settings = app.config["JARVIS_SETTINGS"]

    def guest_id() -> str:
        identifier = session.get("guest_id")
        if not identifier:
            identifier = secrets.token_urlsafe(24)
            session["guest_id"] = identifier
        return identifier

    def access_details(chats_used: int | None = None) -> dict:
        user_id = session.get("user_id")
        if user_id:
            return {"authenticated": True, "email": session.get("email", "")}

        if chats_used is None:
            chats_used = account_store.guest_chats_used(guest_id())
        remaining = max(settings.guest_chat_limit - chats_used, 0)
        return {
            "authenticated": False,
            "guest_chats_remaining": remaining,
            "guest_chat_limit": settings.guest_chat_limit,
            "requires_auth": remaining == 0,
        }

    def valid_credentials(email: str, password: str) -> str | None:
        if not EMAIL_PATTERN.fullmatch(email.strip()):
            return "Valid email address likho"
        if len(password) < 8:
            return "Password kam se kam 8 characters ka hona chahiye"
        return None

    def mission_history(data: dict) -> list[dict[str, str]]:
        """Keep only a short, well-formed client-side role-play transcript."""
        raw_history = data.get("mission_history", [])
        if not isinstance(raw_history, list):
            return []

        history = []
        for turn in raw_history[-12:]:
            if not isinstance(turn, dict):
                continue
            role = turn.get("role")
            content = turn.get("content")
            if role not in {"user", "assistant"} or not isinstance(content, str):
                continue
            cleaned_content = content.strip()[:1200]
            if cleaned_content:
                history.append({"role": role, "content": cleaned_content})
        return history

    @app.get("/")
    def home():
        return send_from_directory(app.root_path, "hud.html")

    @app.get("/style.css")
    def css():
        return send_from_directory(app.root_path, "style.css")

    @app.get("/script.js")
    def javascript():
        return send_from_directory(app.root_path, "script.js")

    @app.get("/manifest.webmanifest")
    def web_manifest():
        return send_from_directory(app.root_path, "manifest.webmanifest")

    @app.get("/service-worker.js")
    def service_worker():
        return send_from_directory(app.root_path, "service-worker.js")

    @app.get("/jarvis-icon.svg")
    def app_icon():
        return send_from_directory(app.root_path, "jarvis-icon.svg")

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"})

    @app.get("/auth/status")
    def auth_status():
        return jsonify({"access": access_details()})

    @app.post("/auth/register")
    def register():
        data = request.get_json(silent=True) or {}
        email = str(data.get("email", ""))
        password = str(data.get("password", ""))
        error = valid_credentials(email, password)
        if error:
            return jsonify({"error": error}), 400

        account = account_store.create_account(email, password)
        if account is None:
            return jsonify({"error": "Is email se account pehle se bana hua hai"}), 409

        session["user_id"] = account.id
        session["email"] = account.email
        return jsonify({"access": access_details()}), 201

    @app.post("/auth/login")
    def login():
        data = request.get_json(silent=True) or {}
        email = str(data.get("email", ""))
        password = str(data.get("password", ""))
        account = account_store.authenticate(email, password)
        if account is None:
            return jsonify({"error": "Email ya password sahi nahi hai"}), 401

        session["user_id"] = account.id
        session["email"] = account.email
        return jsonify({"access": access_details()})

    @app.post("/auth/logout")
    def logout():
        session.clear()
        return jsonify({"access": access_details()})

    @app.post("/ask")
    def ask():
        data = request.get_json(silent=True) or {}
        question = data.get("question", "").strip()
        armor_mission = data.get("armor_mission") is True

        if not question:
            return jsonify({"error": "Sawaal likho"}), 400

        if not session.get("user_id"):
            allowed, chats_used = account_store.consume_guest_chat(
                guest_id(), settings.guest_chat_limit
            )
            if not allowed:
                return (
                    jsonify(
                        {
                            "error": "Aapke 10 free chats complete ho gaye. Aage chat karne ke liye account banao ya login karo.",
                            "requires_auth": True,
                            "access": access_details(chats_used),
                        }
                    ),
                    403,
                )
        else:
            chats_used = None

        try:
            response = jarvis_service.answer(
                question,
                armor_mission=armor_mission,
                mission_history=mission_history(data) if armor_mission else None,
            )
            return jsonify(
                {
                    "answer": response.answer,
                    "realtime": response.realtime,
                    "sources": response.sources,
                    "access": access_details(chats_used),
                }
            )
        except AiServiceError as error:
            return jsonify({"error": str(error)}), 502

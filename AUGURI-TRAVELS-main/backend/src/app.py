from __future__ import annotations

from flask import Flask, jsonify, render_template, request
from flask_cors import CORS

try:
    from .config import Settings
    from .schemas.validation import validate_booking, validate_contact
    from .services.logging import log_jsonl
    from .services.whatsapp import send_whatsapp_twilio
except ImportError:  # allows running this file directly
    from config import Settings
    from schemas.validation import validate_booking, validate_contact
    from services.logging import log_jsonl
    from services.whatsapp import send_whatsapp_twilio

from datetime import datetime
import os
import traceback


def create_app(*, base_dir: str) -> Flask:
    """Create Flask app.

    base_dir should be the path to `backend/` so that templates/static resolve
    correctly and JSONL logs are written to `backend/data/`.
    """

    settings = Settings(base_dir)

    template_dir = os.path.join(base_dir, "templates")
    static_dir = os.path.join(base_dir, "static")

    app = Flask(
        __name__,
        template_folder=template_dir,
        static_folder=static_dir,
    )
    CORS(app)

    @app.get("/")
    def home():
        return render_template("index.html")

    @app.get("/about")
    def about():
        return render_template("about.html")

    @app.get("/contact")
    def contact():
        return render_template("contact.html")

    @app.post("/api/contact")
    def api_contact():
        try:
            if settings.debug_http:
                raw = request.get_data(as_text=True)
                print("[DEBUG] /api/contact raw body:", raw)

            data = request.get_json(silent=True) or {}

            ok, errors, payload = validate_contact(data)
            if not ok:
                return jsonify({"ok": False, "error": "; ".join(errors)}), 400

            log_jsonl(settings.contact_log, payload)

            whatsapp_status = "not_sent"
            try:
                admin_phone = settings.admin_whatsapp_phone
                msg = (
                    f"📬 New Contact Submission from {payload['name']}\n\n"
                    f"📧 Email: {payload['email']}\n"
                    f"📝 Message: {payload['message']}\n\n"
                    f"Received: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                )

                result = send_whatsapp_twilio(phone=admin_phone, message=msg)
                whatsapp_status = "sent" if result else "not_sent"
            except Exception:
                whatsapp_status = "failed"
                if settings.debug_http:
                    traceback.print_exc()

            return jsonify(
                {
                    "ok": True,
                    "message": "Contact message received",
                    "whatsappStatus": whatsapp_status,
                }
            ), 200
        except Exception:
            if settings.debug_http:
                traceback.print_exc()
            return jsonify({"ok": False, "error": "Internal server error"}), 500

    @app.post("/api/booking")
    def api_booking():
        try:
            if settings.debug_http:
                raw = request.get_data(as_text=True)
                print("[DEBUG] /api/booking raw body:", raw)

            data = request.get_json(silent=True) or {}

            ok, errors, payload = validate_booking(data)
            if not ok:
                return jsonify({"ok": False, "error": "; ".join(errors)}), 400

            log_jsonl(settings.booking_log, payload)

            whatsapp_status = "not_sent"
            try:
                admin_phone = settings.admin_whatsapp_phone
                msg = (
                    "✈️ New Booking Request\n\n"
                    f"👤 Name: {payload.get('fullName', 'N/A')}\n"
                    f"📱 Phone: {payload.get('phone', 'N/A')}\n"
                    f"📧 Email: {payload.get('email', 'N/A')}\n"
                    f"🌍 Destination: {payload.get('destination', 'N/A')}\n"
                    f"📅 Departure: {payload.get('departureDate', 'N/A')}\n"
                    f"📅 Return: {payload.get('returnDate', 'N/A')}\n"
                    f"👥 Travelers: {payload.get('travelers', 'N/A')}\n"
                    f"✈️ Class: {payload.get('travelClass', 'N/A')}\n"
                    f"💬 Special Requests: {payload.get('specialRequests', 'None')}\n\n"
                    f"Received: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                )

                result = send_whatsapp_twilio(phone=admin_phone, message=msg)
                whatsapp_status = "sent" if result else "not_sent"
            except Exception:
                whatsapp_status = "failed"
                if settings.debug_http:
                    traceback.print_exc()

            return jsonify(
                {
                    "ok": True,
                    "message": "Booking request received",
                    "whatsappStatus": whatsapp_status,
                }
            ), 200
        except Exception:
            if settings.debug_http:
                traceback.print_exc()
            return jsonify({"ok": False, "error": "Internal server error"}), 500

    @app.post("/api/ai")
    def api_ai():
        """Travel assistant (rules-based).

        Frontend sends: {"message": "..."}
        Returns: {"ok": true, "reply": "...", "intent": "...", "nextSteps": [...]}.
        """
        try:
            data = request.get_json(silent=True) or {}
            message = data.get("message", "")
            if not isinstance(message, str):
                message = str(message)
            user_text = message.strip().lower()

            if not user_text:
                return (
                    jsonify(
                        {
                            "ok": True,
                            "reply": "Hi! I’m the Auguri travel assistant. What do you need help with today—visa, flight booking, tour guide/itinerary, or something else?",
                            "intent": "general",
                            "nextSteps": ["Tell me your destination and travel dates."],
                        }
                    ),
                    200,
                )

            visa_keywords = [
                "visa",
                "schengen",
                "italy",
                "germany",
                "usa",
                "canada",
                "passport",
                "consulate",
            ]
            booking_keywords = [
                "book",
                "booking",
                "flight",
                "ticket",
                "airline",
                "depart",
                "departure",
                "return",
                "itinerary",
                "hotel",
            ]
            human_keywords = [
                "agent",
                "human",
                "call",
                "speak",
                "representative",
                "whatsapp",
                "contact",
            ]

            intent = "general"
            if any(k in user_text for k in human_keywords):
                intent = "human"
            elif any(k in user_text for k in visa_keywords):
                intent = "visa"
            elif any(k in user_text for k in booking_keywords):
                intent = "booking"

            if intent == "visa":
                destination_hint = ""
                for d in ["italy", "germany", "venice", "rome", "schengen", "usa", "canada"]:
                    if d in user_text:
                        destination_hint = d
                        break

                dest_part = f" for {destination_hint.upper()}" if destination_hint else ""
                reply = (
                    f"Visa help received{dest_part}. To guide you properly, tell me:\n"
                    "1) Your destination country/city\n"
                    "2) Your travel start date (departure)\n"
                    "3) Trip type (tourism, business, visiting family)\n"
                    "4) Number of travelers\n\n"
                    "After that, we’ll advise the next steps and what documents you may need."
                )
                next_steps = [
                    "Destination country/city",
                    "Departure date",
                    "Trip purpose",
                    "Number of travelers",
                ]

            elif intent == "booking":
                destination_hint = ""
                for d in ["milan", "rome", "germany", "italy", "venice", "africa", "lagos", "berlin"]:
                    if d in user_text:
                        destination_hint = d
                        break

                reply = (
                    "Booking support—perfect. To start, please share:\n"
                    "1) Destination (city/country)\n"
                    "2) Departure date\n"
                    "3) Return date (if any)\n"
                    "4) Number of travelers\n"
                    "5) Travel class (Economy/Business/First)\n"
                    "Optional: special requests\n\n"
                    "You can fill the Quick Booking form on the Home page, or message us on WhatsApp for faster response."
                )
                if destination_hint:
                    reply = reply.replace(
                        "Destination (city/country)",
                        f"Destination (I think you mean {destination_hint.title()}—confirm city/country)",
                    )

                next_steps = [
                    "Destination",
                    "Departure date",
                    "Return date (optional)",
                    "Travelers count",
                    "Travel class",
                ]

            elif intent == "human":
                reply = (
                    "I can connect you with a human travel expert. Please use:\n"
                    "- The Contact page form (/contact)\n"
                    "- Or WhatsApp link on the website (fastest)\n\n"
                    "Tell me what you want (visa / flights / tour guide), and your destination + dates."
                )
                next_steps = ["Go to /contact or WhatsApp", "Share destination + travel dates"]

            else:
                reply = (
                    "I can help with travel services like:\n"
                    "- Visa support (Schengen, USA, Canada, etc.)\n"
                    "- Flight tickets & travel bookings\n"
                    "- Tour guidance / itineraries\n\n"
                    "What are you looking for today?"
                )
                next_steps = ["Ask about visa, booking, or itinerary"]

            return (
                jsonify(
                    {
                        "ok": True,
                        "reply": reply,
                        "intent": intent,
                        "nextSteps": next_steps,
                    }
                ),
                200,
            )

        except Exception:
            if "settings" in locals() and getattr(settings, "debug_http", False):
                traceback.print_exc()
            return jsonify({"ok": False, "error": "Internal server error"}), 500

    return app



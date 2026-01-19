from flask import Blueprint, request, jsonify

chatbot_bp = Blueprint("chatbot", __name__)

@chatbot_bp.route('/chatbot', methods=['POST'])
def chatbot():
    user_message = request.json['message'].lower()

    if "hello" in user_message:
        reply = "Hello! I am LevelUp AI Assistant 🤖"

    elif "fee" in user_message:
        reply = "Your pending fee is ₹5,000"

    elif "attendance" in user_message:
        reply = "Your attendance is 85%"

    else:
        reply = "Sorry, I didn't understand. Try asking about fees or attendance."

    return jsonify({"reply": reply})

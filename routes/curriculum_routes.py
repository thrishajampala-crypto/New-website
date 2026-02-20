from flask import Blueprint, request, jsonify
from services.ai_service import generate_lesson

curriculum_bp = Blueprint('curriculum', __name__)

@curriculum_bp.route('/generate', methods=['POST'])
def generate():
    data = request.json
    topic = data.get("topic")
    level = data.get("level")

    if not topic or not level:
        return jsonify({"error": "Topic and level required"}), 400

    result = generate_lesson(topic, level)

    return jsonify({
        "topic": topic,
        "level": level,
        "content": result
    })
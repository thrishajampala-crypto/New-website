from flask import Flask
from routes.curriculum_routes import curriculum_bp

app = Flask(__name__)

app.register_blueprint(curriculum_bp, url_prefix="/api")

if __name__ == "__main__":
    app.run(debug=True)
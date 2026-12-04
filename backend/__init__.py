from flask import Flask

from backend.api import api_bp
from backend.config import config
from backend.extensions import db
from backend.models import init_models


def create_app(config_name="default"):
    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static",
    )
    app.config.from_object(config[config_name])

    db.init_app(app)

    @app.before_request
    def load_user():
        from backend.auth import load_current_user
        load_current_user()

    with app.app_context():
        init_models()
        db.create_all()

    app.register_blueprint(api_bp)

    from backend.web import web_bp

    app.register_blueprint(web_bp)

    @app.context_processor
    def inject_g():
        from flask import g
        from backend.auth import load_current_user
        load_current_user()
        return {"g": g}

    @app.route("/")
    def index():
        from flask import render_template

        return render_template("index.html")

    @app.errorhandler(404)
    def not_found(e):
        from flask import jsonify
        return jsonify({"error": "не найдено"}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        from flask import jsonify
        return jsonify({"error": "метод не разрешён"}), 405

    @app.errorhandler(500)
    def internal_error(e):
        from flask import jsonify
        return jsonify({"error": "внутренняя ошибка сервера"}), 500

    return app

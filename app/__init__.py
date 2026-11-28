from flask import Flask
from config import Config, DevelopmentConfig, TestingConfig, ProductionConfig
import click
from werkzeug.security import generate_password_hash

def create_app(config_name):
    app = Flask(__name__)

    config_map = {
        "development": DevelopmentConfig,
        "testing": TestingConfig,
        "production": ProductionConfig
    }

    if config_name not in config_map:
        raise ValueError(f"Unknown configuration: {config_name}")

    app.config.from_object(config_map[config_name])

    from app.extensions import db, migrate
    from app import models

    db.init_app(app)
    migrate.init_app(app, db)

    from app.main import bp
    app.register_blueprint(bp)

    @app.errorhandler(400)
    def bad_request(error):
        return {
            "code": "VALIDATION_ERROR",
            "field": "request",
            "message": "Invalid request."
        }, 400

    @app.errorhandler(401)
    def unauthorized(error):
        return {
            "code": "UNAUTHORIZED",
            "field": "request",
            "message": "Authentication is required."
        }, 401

    @app.errorhandler(403)
    def forbidden(error):
        return {
            "code": "FORBIDDEN",
            "field": "request",
            "message": "Access is forbidden."
        }, 403

    @app.errorhandler(404)
    def not_found(error):
        return {
            "code": "NOT_FOUND",
            "field": "route",
            "message": "Resource not found."
        }, 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return {
            "code": "METHOD_NOT_ALLOWED",
            "field": "route",
            "message": "Method not allowed for this endpoint."
        }, 405

    @app.errorhandler(500)
    def internal_server_error(error):
        return {
            "code": "INTERNAL_SERVER_ERROR",
            "field": "server",
            "message": "An unexpected error occurred."
        }, 500

    @app.cli.command("create-admin")
    @click.argument("username")
    @click.password_option()
    def create_admin(username, password):
        user = models.User.query.filter_by(username=username).first()

        if user is None:
            user = models.User(
                username=username,
                password_hash=generate_password_hash(password),
                role="admin"
            )
            db.session.add(user)
            message = "Administrator created."
        else:
            user.role = "admin"
            message = "Existing user promoted to administrator."

        db.session.commit()
        click.echo(message)

    return app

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

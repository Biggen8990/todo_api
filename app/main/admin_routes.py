from flask import g
from app.extensions import db
from app.models import User
from . import bp
from .auth import jwt_required
@bp.route("/admin/ping", methods=["GET"])
@jwt_required
def admin_ping():
    user = db.session.get(User, g.current_user_id)

    if user is None:
        return {"message": "User not found."}, 401

    if user.role != "admin":
        return {"error": "admin only"}, 403

    return {"message": "Admin access granted."}, 200


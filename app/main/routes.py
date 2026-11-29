from . import bp
from flask import request, current_app, g
from app.models import User, Task
from app.extensions import db
from werkzeug.security import generate_password_hash
import jwt
from datetime import datetime, timezone, timedelta
from .auth import jwt_required




@bp.route("/health", methods=["GET"])
def health():
    return {"status": "ok"}, 200

@bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Request body must contain valid JSON.",
            "field": "body"
        }, 400
    
    username = data.get("username")
    password = data.get("password")

    if username is None:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Username is required.",
            "field": "username"
        }, 400
        
    if not isinstance(username, str):
        return {
            "code": "VALIDATION_ERROR",
            "message": "Username must be a string.",
            "field": "username"
        }, 400

    if not username.strip():
        return {
            "code": "VALIDATION_ERROR",
            "message": "Username cannot be empty.",
            "field": "username"
        }, 400

    if len(username) < 3 or len(username) > 80:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Username must be 3-80 characters.",
            "field": "username"
        }, 400

    if password is None:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Password is required.",
            "field": "password"
        }, 400

    if not isinstance(password, str):
        return {
            "code": "VALIDATION_ERROR",
            "message": "Password must be a string.",
            "field": "password"
        }, 400

    if not password.strip():
        return {
            "code": "VALIDATION_ERROR",
            "message": "Password cannot be empty.",
            "field": "password"
        }, 400

    if len(password) < 15 or len(password) > 128:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Password must be 15-128 characters.",
            "field": "password"
        }, 400
    

    existing_user = User.query.filter_by(username=username).first()

    if existing_user:
        return {
            "code": "USERNAME_TAKEN",
            "message": "This username is already in use.",
            "field": "username"
        }, 409

    hashed_password = generate_password_hash(password)

    new_user = User(
        username=username,
        password_hash=hashed_password
    )

    db.session.add(new_user)
    db.session.commit()

    return {
        "id": new_user.id,
        "username": new_user.username,
        "created_at": new_user.created_at.isoformat()
    }, 201


@bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Request body must contain valid JSON.",
            "field": "body"
        }, 400

    username = data.get("username")
    password = data.get("password")

    if not isinstance(username, str) or not username.strip():
        return {
            "code": "VALIDATION_ERROR",
            "message": "A valid username is required.",
            "field": "username"
        }, 400

    if not isinstance(password, str) or not password.strip():
        return {
            "code": "VALIDATION_ERROR",
            "message": "A valid password is required.",
            "field": "password"
        }, 400
    

    user = User.query.filter_by(username=username).first()

    if user is None or not user.check_password(password):
        return {
            "code": "INVALID_CREDENTIALS",
            "message": "Incorrect username or password."
        }, 401


    expiration = datetime.now(timezone.utc) + timedelta(
        minutes=current_app.config["JWT_LIFETIME_MINUTES"]
    )

    payload = {
        "sub": str(user.id),
        "role": "user",
        "exp": expiration
    }

    token = jwt.encode(
        payload,
        current_app.config["JWT_SECRET"],
        algorithm="HS256"
    )

    return {"access_token": token}, 200

@bp.route("/me", methods=["GET"])
@jwt_required
def me():
    user = db.session.get(User, g.current_user_id)

    if user is None:
        return {"message": "User not found."}, 404

    return {
        "id": user.id,
        "username": user.username,
        "created_at": user.created_at.isoformat()
    }, 200

@bp.route("/me", methods=["PATCH"])
@jwt_required
def update_me():
    user = db.session.get(User, g.current_user_id)

    if user is None:
        return {"message": "User not found."}, 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {"message": "A JSON object is required."}, 400

    for field in data:
        if field != "username":
            return {
                "message": f"Field '{field}' cannot be updated."
            }, 400

    username = data.get("username")

    if not isinstance(username, str) or not username.strip():
        return {"message": "A valid username is required."}, 400

    user.username = username.strip()
    db.session.commit()

    return {
        "id": user.id,
        "username": user.username,
        "created_at": user.created_at.isoformat()
    }, 200


@bp.route("/tasks", methods=["POST"])
@jwt_required
def create_task():
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Request body must contain valid JSON.",
            "field": "body"
        }, 400

    title = data.get("title")

    if not isinstance(title, str) or not title.strip():
        return {
            "code": "VALIDATION_ERROR",
            "message": "A valid title is required.",
            "field": "title"
        }, 400

    task = Task(
        title=title.strip(),
        user_id=g.current_user_id
    )

    db.session.add(task)
    db.session.commit()

    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "completed": task.completed,
        "user_id": task.user_id,
        "created_at": task.created_at.isoformat()
    }, 201

@bp.route("/tasks", methods=["GET"])
@jwt_required
def list_tasks():
    try:
        page = int(request.args.get("page", 1))
    except ValueError:
        return {
            "code": "VALIDATION_ERROR",
            "field": "page",
            "message": "Page must be a positive integer."
        }, 400

    try:
        per_page = int(request.args.get("per_page", 10))
    except ValueError:
        return {
            "code": "VALIDATION_ERROR",
            "field": "per_page",
            "message": "Per_page must be a positive integer."
        }, 400

    if page < 1:
        return {
            "code": "VALIDATION_ERROR",
            "field": "page",
            "message": "Page must be a positive integer."
        }, 400

    if per_page < 1 or per_page > 50:
        return {
            "code": "VALIDATION_ERROR",
            "field": "per_page",
            "message": "Per_page must be between 1 and 50."
        }, 400

    pagination = Task.query.filter_by(
        user_id=g.current_user_id
    ).order_by(Task.id.asc()).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    return {
        "tasks": [
            {
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "completed": task.completed,
                "user_id": task.user_id,
                "created_at": task.created_at.isoformat()
            }
            for task in pagination.items
        ],
        "page": pagination.page,
        "per_page": pagination.per_page,
        "total": pagination.total,
        "pages": pagination.pages
    }, 200

@bp.route("/tasks/<int:task_id>", methods=["GET"])
@jwt_required
def get_task(task_id):
    task = db.session.get(Task, task_id)

    if task is None:
        return {
            "code": "NOT_FOUND",
            "field": "task",
            "message": "Task not found."
        }, 404

    if task.user_id != g.current_user_id:
        return {
            "code": "FORBIDDEN",
            "field": "task",
            "message": "You do not have access to this task."
        }, 403

    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "completed": task.completed,
        "user_id": task.user_id,
        "created_at": task.created_at.isoformat()
    }, 200

@bp.route("/tasks/<int:task_id>", methods=["PATCH"])
@jwt_required
def update_task(task_id):
    task = db.session.get(Task, task_id)

    if task is None:
        return {
            "code": "NOT_FOUND",
            "field": "task",
            "message": "Task not found."
        }, 404

    if task.user_id != g.current_user_id:
        return {
            "code": "FORBIDDEN",
            "field": "task",
            "message": "You do not have access to this task."
        }, 403

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Request body must contain valid JSON.",
            "field": "body"
        }, 400

    if "title" in data:
        if not isinstance(data["title"], str) or not data["title"].strip():
            return {
                "code": "VALIDATION_ERROR",
                "field": "title",
                "message": "A valid title is required."
            }, 400

    if "description" in data:
        if data["description"] is not None and not isinstance(data["description"], str):
            return {
                "code": "VALIDATION_ERROR",
                "field": "description",
                "message": "Description must be a string or null."
            }, 400

    if "completed" in data:
        if not isinstance(data["completed"], bool):
            return {
                "code": "VALIDATION_ERROR",
                "field": "completed",
                "message": "Completed must be a boolean."
            }, 400

    if "title" in data:
        task.title = data["title"].strip()

    if "description" in data:
        task.description = data["description"]

    if "completed" in data:
        task.completed = data["completed"]

    db.session.commit()

    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "completed": task.completed,
        "user_id": task.user_id,
        "created_at": task.created_at.isoformat()
    }, 200

@bp.route("/tasks/<int:task_id>", methods=["DELETE"])
@jwt_required
def delete_task(task_id):
    task = db.session.get(Task, task_id)

    if task is None:
        return {
            "code": "NOT_FOUND",
            "field": "task",
            "message": "Task not found."
        }, 404

    if task.user_id != g.current_user_id:
        return {
            "code": "FORBIDDEN",
            "field": "task",
            "message": "You do not have access to this task."
        }, 403

    db.session.delete(task)
    db.session.commit()

    return "", 204
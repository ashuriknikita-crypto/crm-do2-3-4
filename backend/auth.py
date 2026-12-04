from functools import wraps

from flask import abort, g, session

from backend.models import User


def load_current_user():
    """Загружает текущего пользователя из session['user_id'] в g.user."""
    from flask import g, session
    user_id = session.get("user_id")
    if user_id is None:
        g.user = None
        return
    g.user = User.query.get(user_id)


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        from flask import g, jsonify
        load_current_user()
        if g.user is None:
            return jsonify({"error": "Требуется авторизация"}), 401
        return f(*args, **kwargs)

    return wrapper


def role_required(*allowed_roles):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            from flask import g, jsonify
            load_current_user()
            if g.user is None:
                return jsonify({"error": "Требуется авторизация"}), 401
            if g.user.role not in allowed_roles:
                return jsonify({"error": "Недостаточно прав"}), 403
            return f(*args, **kwargs)

        return wrapper

    return decorator


def admin_required(f):
    return role_required("admin")(f)


def manager_required(f):
    return role_required("admin", "manager")(f)


def worker_required(f):
    return role_required("admin", "manager", "worker")(f)

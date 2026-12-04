from flask import Blueprint, jsonify, request, g
from sqlalchemy import func

from backend.api import api_bp
from backend.extensions import db
from backend.models import Project, Task, Comment
from backend.auth import login_required

projects_bp = Blueprint("projects", __name__, url_prefix="/api/projects")
tasks_bp = Blueprint("tasks", __name__, url_prefix="/api/tasks")
comments_bp = Blueprint("comments", __name__, url_prefix="/api/comments")


def _paginate(query):
    """Apply page/per_page from request args and return (items, meta)."""
    try:
        page = int(request.args.get("page", 1))
    except (ValueError, TypeError):
        page = 1
    try:
        per_page = int(request.args.get("per_page", 10))
    except (ValueError, TypeError):
        per_page = 10
    if page < 1:
        page = 1
    if per_page < 1:
        per_page = 10
    if per_page > 100:
        per_page = 100

    total = query.order_by(None).count()
    items = query.limit(per_page).offset((page - 1) * per_page).all()
    pages = max(1, -(-total // per_page))  # ceil division

    meta = {
        "page": page,
        "per_page": per_page,
        "total": total,
        "pages": pages,
    }
    return items, meta


def task_to_json(t):
    return {
        "id": t.id,
        "title": t.title,
        "description": t.description,
        "status": t.status,
        "deadline": t.deadline.isoformat() if t.deadline else None,
        "project_id": t.project_id,
        "assignee_id": t.assignee_id,
    }


def project_to_json(p):
    return {"id": p.id, "title": p.title, "manager_id": p.manager_id}


def _tasks_query():
    """Return base query for tasks, applying worker visibility rule."""
    q = Task.query
    if g.user is not None and g.user.role == "worker":
        q = q.filter(Task.assignee_id == g.user.id)
    return q


@tasks_bp.route("", methods=["GET"])
def list_tasks():
    q = _tasks_query()

    status = request.args.get("status")
    if status:
        q = q.filter(Task.status == status)

    project_id = request.args.get("project_id")
    if project_id:
        try:
            q = q.filter(Task.project_id == int(project_id))
        except (ValueError, TypeError):
            return jsonify({"error": "project_id должен быть целым числом"}), 400

    assignee_id = request.args.get("assignee_id")
    if assignee_id:
        try:
            q = q.filter(Task.assignee_id == int(assignee_id))
        except (ValueError, TypeError):
            return jsonify({"error": "assignee_id должен быть целым числом"}), 400

    items, meta = _paginate(q)
    return jsonify({"tasks": [task_to_json(t) for t in items], "meta": meta})


@tasks_bp.route("/<int:task_id>", methods=["GET"])
def get_task(task_id):
    q = _tasks_query()
    task = q.filter(Task.id == task_id).first()
    if task is None:
        return jsonify({"error": "задача не найдена"}), 404
    return jsonify(task_to_json(task))


@projects_bp.route("", methods=["GET"])
def list_projects():
    q = Project.query

    manager_id = request.args.get("manager_id")
    if manager_id:
        try:
            q = q.filter(Project.manager_id == int(manager_id))
        except (ValueError, TypeError):
            return jsonify({"error": "manager_id должен быть целым числом"}), 400

    items, meta = _paginate(q)
    return jsonify({"projects": [project_to_json(p) for p in items], "meta": meta})


@projects_bp.route("/<int:project_id>/tasks", methods=["GET"])
def project_tasks(project_id):
    q = _tasks_query().filter(Task.project_id == project_id)

    status = request.args.get("status")
    if status:
        q = q.filter(Task.status == status)

    items, meta = _paginate(q)
    return jsonify({"tasks": [task_to_json(t) for t in items], "meta": meta})


@comments_bp.route("/task/<int:task_id>", methods=["GET"])
def task_comments(task_id):
    comments = Comment.query.filter_by(task_id=task_id).all()
    return jsonify([{"id": c.id, "body": c.body, "author_id": c.author_id, "created_at": c.created_at.isoformat()} for c in comments])


api_bp.register_blueprint(projects_bp, url_prefix="/projects")
api_bp.register_blueprint(tasks_bp, url_prefix="/tasks")
api_bp.register_blueprint(comments_bp, url_prefix="/comments")

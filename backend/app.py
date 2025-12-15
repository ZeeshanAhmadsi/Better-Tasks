from datetime import datetime
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

db = SQLAlchemy()


def create_app(test_config=None):
    app = Flask(__name__)
    default_db_uri = "sqlite:///app.db"
    app.config["SQLALCHEMY_DATABASE_URI"] = default_db_uri
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    CORS(app)

    register_routes(app)

    with app.app_context():
        db.create_all()

    return app


class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    comments = db.relationship(
        "Comment", backref="task", cascade="all, delete-orphan", lazy=True
    )

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


class Comment(db.Model):
    __tablename__ = "comments"

    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey("tasks.id"), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    def to_dict(self):
        return {
            "id": self.id,
            "task_id": self.task_id,
            "content": self.content,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


def register_routes(app: Flask):
    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({"status": "ok"}), 200

    # Task endpoints (used by frontend)
    @app.route("/api/tasks", methods=["GET"])
    def list_tasks():
        tasks = Task.query.order_by(Task.created_at.desc()).all()
        return jsonify([task.to_dict() for task in tasks]), 200

    @app.route("/api/tasks", methods=["POST"])
    def create_task():
        payload = request.get_json(force=True, silent=True) or {}
        title = (payload.get("title") or "").strip()
        description = payload.get("description") or ""
        if not title:
            return jsonify({"error": "title is required"}), 400

        task = Task(title=title, description=description)
        db.session.add(task)
        db.session.commit()
        return jsonify(task.to_dict()), 201

    @app.route("/api/tasks/<int:task_id>", methods=["PUT"])
    def update_task(task_id):
        task = Task.query.get_or_404(task_id)
        payload = request.get_json(force=True, silent=True) or {}
        title = payload.get("title")
        description = payload.get("description")

        if title is not None:
            title = title.strip()
            if not title:
                return jsonify({"error": "title cannot be empty"}), 400
            task.title = title
        if description is not None:
            task.description = description

        db.session.commit()
        return jsonify(task.to_dict()), 200

    @app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
    def delete_task(task_id):
        task = Task.query.get_or_404(task_id)
        db.session.delete(task)
        db.session.commit()
        return "", 204

    # Comment endpoints (Task 1)
    @app.route("/api/tasks/<int:task_id>/comments", methods=["GET"])
    def list_comments(task_id):
        Task.query.get_or_404(task_id)
        comments = (
            Comment.query.filter_by(task_id=task_id)
            .order_by(Comment.created_at.asc())
            .all()
        )
        return jsonify([comment.to_dict() for comment in comments]), 200

    @app.route("/api/tasks/<int:task_id>/comments", methods=["POST"])
    def create_comment(task_id):
        Task.query.get_or_404(task_id)
        payload = request.get_json(force=True, silent=True) or {}
        content = (payload.get("content") or "").strip()
        if not content:
            return jsonify({"error": "content is required"}), 400

        comment = Comment(task_id=task_id, content=content)
        db.session.add(comment)
        db.session.commit()
        return jsonify(comment.to_dict()), 201

    @app.route("/api/comments/<int:comment_id>", methods=["PUT"])
    def update_comment(comment_id):
        comment = Comment.query.get_or_404(comment_id)
        payload = request.get_json(force=True, silent=True) or {}
        content = payload.get("content")
        if content is None:
            return jsonify({"error": "content is required"}), 400
        content = content.strip()
        if not content:
            return jsonify({"error": "content cannot be empty"}), 400

        comment.content = content
        db.session.commit()
        return jsonify(comment.to_dict()), 200

    @app.route("/api/comments/<int:comment_id>", methods=["DELETE"])
    def delete_comment(comment_id):
        comment = Comment.query.get_or_404(comment_id)
        db.session.delete(comment)
        db.session.commit()
        return "", 204


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)


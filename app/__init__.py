import json
import logging
import os
import time
from datetime import datetime, timezone

from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

REQUEST_COUNT = Counter(
    "task_manager_http_requests_total",
    "Total number of HTTP requests",
    ["method", "endpoint", "http_status"],
)
REQUEST_LATENCY = Histogram(
    "task_manager_http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "endpoint"],
)


def configure_logging(app):
    class JsonFormatter(logging.Formatter):
        def format(self, record):
            payload = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "level": record.levelname,
                "message": record.getMessage(),
                "logger": record.name,
            }
            return json.dumps(payload)

    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    app.logger.handlers.clear()
    app.logger.addHandler(handler)
    app.logger.setLevel(logging.INFO)
    app.logger.propagate = False


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        TESTING=False,
        APP_OWNER=os.getenv("APP_OWNER", "Student Name - Student ID"),
    )
    if test_config:
        app.config.update(test_config)

    configure_logging(app)
    tasks = []
    next_task_id = 1

    @app.before_request
    def start_timer():
        request.start_time = time.perf_counter()

    @app.after_request
    def record_request(response):
        endpoint = request.endpoint or "unknown"
        elapsed = time.perf_counter() - getattr(request, "start_time", time.perf_counter())
        REQUEST_COUNT.labels(request.method, endpoint, str(response.status_code)).inc()
        REQUEST_LATENCY.labels(request.method, endpoint).observe(elapsed)
        if response.status_code >= 400:
            app.logger.warning(
                "HTTP request completed with an error",
                extra={"status_code": response.status_code, "endpoint": endpoint},
            )
        else:
            app.logger.info(
                "HTTP request completed",
                extra={"status_code": response.status_code, "endpoint": endpoint},
            )
        return response

    @app.get("/health")
    def health():
        return jsonify({"status": "healthy", "owner": app.config["APP_OWNER"]}), 200

    @app.get("/tasks")
    def get_tasks():
        return jsonify({"tasks": tasks, "count": len(tasks)}), 200

    @app.post("/tasks")
    def create_task():
        nonlocal next_task_id
        data = request.get_json(silent=True)
        if not isinstance(data, dict) or not isinstance(data.get("title"), str) or not data["title"].strip():
            app.logger.warning("Task creation rejected because title is missing")
            return jsonify({"error": "A non-empty title is required"}), 400

        task = {"id": next_task_id, "title": data["title"].strip(), "completed": False}
        tasks.append(task)
        next_task_id += 1
        app.logger.info("Task created", extra={"task_id": task["id"]})
        return jsonify({"task": task}), 201

    @app.delete("/tasks/<int:task_id>")
    def delete_task(task_id):
        for index, task in enumerate(tasks):
            if task["id"] == task_id:
                deleted = tasks.pop(index)
                app.logger.info("Task deleted", extra={"task_id": task_id})
                return jsonify({"deleted": deleted}), 200
        app.logger.warning("Task deletion requested for an unknown id", extra={"task_id": task_id})
        return jsonify({"error": "Task not found"}), 404

    @app.get("/metrics")
    def metrics():
        return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        if isinstance(error, HTTPException):
            return jsonify({"error": error.description}), error.code
        if app.config.get("TESTING"):
            raise error
        app.logger.error("Unhandled application error: %s", str(error))
        return jsonify({"error": "Internal server error"}), 500

    return app

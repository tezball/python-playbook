"""
Page Routes

HTTP endpoints for serving HTML pages.
"""

from flask import Blueprint, render_template

pages_bp = Blueprint("pages", __name__)


@pages_bp.route("/")
def home_page():
    """
    GET / - Render home page
    """
    return render_template("home.html", active_page="home")


@pages_bp.route("/lesson")
def lesson_page():
    """
    GET /lesson - Render HTTP methods lesson
    """
    return render_template("lesson.html", active_page="lesson")


@pages_bp.route("/api-explorer")
def api_explorer_page():
    """
    GET /api-explorer - Render API explorer
    """
    return render_template("api_explorer.html", active_page="api-explorer")

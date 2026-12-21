from flask import Blueprint, render_template

landing_bp = Blueprint("landing", __name__)


@landing_bp.route("/")
def home():
    context = {
        "title": "Smart Study Planner",
        "subtitle": "AI-Powered Study Planning with Risk & Readiness Radar",
        "modules": [
            {
                "name": "Smart Prioritization",
                "desc": "Calculates task urgency and cognitive load automatically.",
                "icon": "bi-sort-numeric-down",
                "status": "Live",
                "badge": "bg-success",
            },
            {
                "name": "Study Calendar",
                "desc": "Dynamic daily and weekly study session schedules.",
                "icon": "bi-calendar-check",
                "status": "Live",
                "badge": "bg-success",
            },
            {
                "name": "Risk & Readiness Radar",
                "desc": "Flagship module estimating exam readiness and risk factors.",
                "icon": "bi-shield-exclamation",
                "status": "Live",
                "badge": "bg-success",
            },
            {
                "name": "Recovery Plans",
                "desc": "Actionable rescheduling to recover from missed study sessions.",
                "icon": "bi-arrow-repeat",
                "status": "Live",
                "badge": "bg-success",
            },
        ],
    }
    return render_template("landing/index.html", **context)

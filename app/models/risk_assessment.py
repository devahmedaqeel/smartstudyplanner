"""
RiskAssessment Model
--------------------
Handles AI Study Risk & Readiness Radar evaluations,
storing readiness scores (0-100%), risk levels (LOW, MEDIUM, HIGH),
and explainable factor attributions using raw SQL queries.
"""

import json
from datetime import datetime
from core import query, query_one, execute


class RiskAssessment:
    """RiskAssessment Model - Direct Raw SQL Operations."""

    RISK_LEVELS = ["LOW", "MEDIUM", "HIGH"]

    RISK_META = {
        "LOW": {
            "label": "Low Risk",
            "badge": "bg-success",
            "text_color": "text-success",
            "border": "border-success",
            "icon": "bi-shield-check",
            "description": "On track for exam targets. Maintain consistent study habits."
        },
        "MEDIUM": {
            "label": "Medium Risk",
            "badge": "bg-warning text-dark",
            "text_color": "text-warning",
            "border": "border-warning",
            "icon": "bi-shield-exclamation",
            "description": "Moderate backlog or missed blocks. Minor pace adjustment recommended."
        },
        "HIGH": {
            "label": "High Risk",
            "badge": "bg-danger",
            "text_color": "text-danger",
            "border": "border-danger",
            "icon": "bi-shield-slash-fill",
            "description": "Critical velocity deficit or hard topic bottlenecks. Urgent recovery required."
        }
    }

    @staticmethod
    def get_by_exam(exam_id, user_id=None):
        """Fetch latest risk assessment for an exam with parsed JSON factors."""
        sql = """
            SELECT r.*, e.title AS exam_title, e.exam_date, e.exam_type, e.target_score_percentage,
                   s.name AS subject_name, s.code AS subject_code, s.color_accent
            FROM risk_assessments r
            JOIN exams e ON r.exam_id = e.id
            JOIN subjects s ON e.subject_id = s.id
            WHERE r.exam_id = :exam_id AND r.status = 1
        """
        params = {"exam_id": exam_id}
        if user_id:
            sql += " AND r.user_id = :user_id"
            params["user_id"] = user_id

        sql += " ORDER BY r.assessment_date DESC, r.id DESC LIMIT 1"
        res = query_one(sql, params)
        if res:
            res["meta"] = RiskAssessment.RISK_META.get(res["risk_level"], RiskAssessment.RISK_META["MEDIUM"])
            res["parsed_factors"] = RiskAssessment._parse_factors(res.get("risk_factors"))
        return res

    @staticmethod
    def find_by_id(assessment_id, user_id=None):
        """Find a specific assessment by ID."""
        sql = """
            SELECT r.*, e.title AS exam_title, e.exam_date, e.exam_type, e.target_score_percentage,
                   s.name AS subject_name, s.code AS subject_code, s.color_accent
            FROM risk_assessments r
            JOIN exams e ON r.exam_id = e.id
            JOIN subjects s ON e.subject_id = s.id
            WHERE r.id = :id AND r.status = 1
        """
        params = {"id": assessment_id}
        if user_id:
            sql += " AND r.user_id = :user_id"
            params["user_id"] = user_id

        res = query_one(sql, params)
        if res:
            res["meta"] = RiskAssessment.RISK_META.get(res["risk_level"], RiskAssessment.RISK_META["MEDIUM"])
            res["parsed_factors"] = RiskAssessment._parse_factors(res.get("risk_factors"))
        return res

    @staticmethod
    def get_by_user(user_id):
        """Fetch all latest risk assessments for a student's exams."""
        sql = """
            SELECT r.*, e.title AS exam_title, e.exam_date, e.exam_type,
                   s.name AS subject_name, s.code AS subject_code, s.color_accent
            FROM risk_assessments r
            JOIN exams e ON r.exam_id = e.id
            JOIN subjects s ON e.subject_id = s.id
            WHERE r.user_id = :user_id AND r.status = 1
            ORDER BY r.assessment_date DESC, r.id DESC
        """
        assessments = query(sql, {"user_id": user_id})
        for a in assessments:
            a["meta"] = RiskAssessment.RISK_META.get(a["risk_level"], RiskAssessment.RISK_META["MEDIUM"])
            a["parsed_factors"] = RiskAssessment._parse_factors(a.get("risk_factors"))
        return assessments

    @staticmethod
    def create(user_id, exam_id, readiness_score, risk_level, risk_factors=None, velocity_deficit_hours=0.0, uncovered_hard_topics_count=0, confidence_average=0.0):
        """Insert a newly computed risk assessment with deep explainability metrics."""
        factors_str = None
        if isinstance(risk_factors, (list, dict)):
            factors_str = json.dumps(risk_factors)
        elif isinstance(risk_factors, str):
            factors_str = risk_factors

        sql = """
            INSERT INTO risk_assessments (
                user_id, exam_id, readiness_score, risk_level,
                risk_factors, velocity_deficit_hours,
                uncovered_hard_topics_count, confidence_average,
                assessment_date, status
            )
            VALUES (
                :user_id, :exam_id, :score, :level,
                :factors, :deficit,
                :hard_topics, :conf_avg,
                CURRENT_TIMESTAMP, 1
            )
        """
        return execute(sql, {
            "user_id": user_id,
            "exam_id": exam_id,
            "score": round(float(readiness_score), 1),
            "level": risk_level.upper(),
            "factors": factors_str,
            "deficit": round(float(velocity_deficit_hours), 1),
            "hard_topics": int(uncovered_hard_topics_count),
            "conf_avg": round(float(confidence_average), 1)
        })

    @staticmethod
    def delete(assessment_id, user_id):
        """Delete a risk assessment."""
        return execute(
            "DELETE FROM risk_assessments WHERE id = :id AND user_id = :user_id",
            {"id": assessment_id, "user_id": user_id}
        )

    @staticmethod
    def _parse_factors(factors_raw):
        """Safely parse JSON or text factors into structured list."""
        if not factors_raw:
            return []
        try:
            parsed = json.loads(factors_raw)
            if isinstance(parsed, list):
                return parsed
            elif isinstance(parsed, dict):
                return [f"{k}: {v}" for k, v in parsed.items()]
            return [str(parsed)]
        except (ValueError, TypeError):
            return [factors_raw]

"""
AppRadarController
------------------
Controller for the AI Study Risk & Readiness Radar.
Coordinates real-time risk evaluations, causal explainability views,
and actionable recovery plan generation & adoption.
"""

from flask import render_template, request, redirect, url_for, flash, g
from app.models.exam import Exam
from app.models.risk_assessment import RiskAssessment
from app.models.recovery_plan import RecoveryPlan
from app.services.app.radar_service import RadarService


class AppRadarController:
    """Controller handling AI Study Risk & Readiness Radar workflows."""

    @staticmethod
    def index():
        """
        Radar Command Dashboard.
        Evaluates and displays all upcoming assessments with their readiness scores,
        risk classifications, and active recovery proposals.
        """
        student_id = g.current_student["id"]
        exams = Exam.get_by_user(student_id, status=1)

        radar_cards = []
        low_risk_count = 0
        med_risk_count = 0
        high_risk_count = 0
        total_score_sum = 0.0

        for ex in exams:
            # Fetch latest assessment or compute fresh one
            assessment = RiskAssessment.get_by_exam(ex["id"], student_id)
            if not assessment:
                assessment = RadarService.evaluate_exam(student_id, ex["id"], save_to_db=True)

            active_plan = RecoveryPlan.get_by_exam(ex["id"], student_id)

            if assessment:
                level = assessment["risk_level"]
                if level == "LOW":
                    low_risk_count += 1
                elif level == "MEDIUM":
                    med_risk_count += 1
                elif level == "HIGH":
                    high_risk_count += 1
                total_score_sum += assessment["readiness_score"]

            radar_cards.append({
                "exam": ex,
                "assessment": assessment,
                "active_plan": active_plan
            })

        evaluated_count = len(radar_cards)
        avg_readiness = round(total_score_sum / evaluated_count, 1) if evaluated_count > 0 else 0.0

        # Determine aggregate system risk status
        if high_risk_count > 0:
            system_risk_status = {"level": "HIGH RISK", "badge": "bg-danger", "icon": "bi-exclamation-octagon-fill"}
        elif med_risk_count > 0:
            system_risk_status = {"level": "MODERATE RISK", "badge": "bg-warning text-dark", "icon": "bi-exclamation-triangle-fill"}
        elif evaluated_count > 0:
            system_risk_status = {"level": "OPTIMAL", "badge": "bg-success", "icon": "bi-shield-check"}
        else:
            system_risk_status = {"level": "NO ASSESSMENTS", "badge": "bg-secondary", "icon": "bi-info-circle"}

        return render_template(
            "app/radar/index.html",
            radar_cards=radar_cards,
            avg_readiness=avg_readiness,
            evaluated_count=evaluated_count,
            low_risk_count=low_risk_count,
            med_risk_count=med_risk_count,
            high_risk_count=high_risk_count,
            system_risk_status=system_risk_status
        )

    @staticmethod
    def evaluate(exam_id):
        """Trigger an instant re-evaluation of exam readiness and risk factors."""
        student_id = g.current_student["id"]
        exam = Exam.find_by_id(exam_id, student_id)

        if not exam:
            flash("Assessment milestone not found.", "danger")
            return redirect(url_for("app.radar_index"))

        assessment_data = RadarService.evaluate_exam(student_id, exam_id, save_to_db=True)
        flash(f"AI Risk Radar evaluation completed for {exam['title']}.", "success")
        return redirect(url_for("app.radar_show", assessment_id=assessment_data.get("id")))

    @staticmethod
    def show(assessment_id):
        """
        Deep-dive assessment diagnosis view showing circular gauge,
        root-cause explainability cards, and recovery options.
        """
        student_id = g.current_student["id"]
        assessment = RiskAssessment.find_by_id(assessment_id, student_id)

        if not assessment:
            flash("Risk assessment report not found.", "danger")
            return redirect(url_for("app.radar_index"))

        exam = Exam.find_by_id(assessment["exam_id"], student_id)
        active_plan = RecoveryPlan.get_by_exam(assessment["exam_id"], student_id)

        return render_template(
            "app/radar/show.html",
            assessment=assessment,
            exam=exam,
            active_plan=active_plan
        )

    @staticmethod
    def generate_recovery(exam_id):
        """Synthesize an actionable, prioritized recovery plan."""
        student_id = g.current_student["id"]
        exam = Exam.find_by_id(exam_id, student_id)

        if not exam:
            flash("Assessment not found.", "danger")
            return redirect(url_for("app.radar_index"))

        plan_data = RadarService.generate_recovery_plan(student_id, exam_id, save_to_db=True)
        flash("Actionable Recovery Plan generated! Review prioritized steps below.", "success")
        return redirect(url_for("app.radar_plan_show", plan_id=plan_data.get("id")))

    @staticmethod
    def plan_show(plan_id):
        """Display recovery plan action roadmap with 1-click calendar adoption button."""
        student_id = g.current_student["id"]
        plan = RecoveryPlan.find_by_id(plan_id, student_id)

        if not plan:
            flash("Recovery plan not found.", "danger")
            return redirect(url_for("app.radar_index"))

        return render_template(
            "app/radar/plan.html",
            plan=plan
        )

    @staticmethod
    def adopt_plan(plan_id):
        """1-Click Adoption: Schedules recovery blocks into study calendar."""
        student_id = g.current_student["id"]
        plan = RecoveryPlan.find_by_id(plan_id, student_id)

        if not plan:
            flash("Recovery plan not found.", "danger")
            return redirect(url_for("app.radar_index"))

        scheduled_count = RecoveryPlan.adopt_plan(plan_id, student_id)
        flash(f"Recovery Plan adopted! Successfully scheduled {scheduled_count} catch-up study sessions into your agenda.", "success")
        return redirect(url_for("app.sessions_index"))

    @staticmethod
    def reject_plan(plan_id):
        """Dismiss a proposed recovery plan."""
        student_id = g.current_student["id"]
        plan = RecoveryPlan.find_by_id(plan_id, student_id)

        if not plan:
            flash("Recovery plan not found.", "danger")
            return redirect(url_for("app.radar_index"))

        RecoveryPlan.update_status(plan_id, student_id, "DISMISSED")
        flash("Recovery Plan dismissed.", "info")
        return redirect(url_for("app.radar_index"))

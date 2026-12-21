from datetime import datetime
from flask import render_template, g
from core import query, query_one
from app.models.exam import Exam
from app.models.subject import Subject
from app.models.task import Task
from app.models.study_session import StudySession
from app.models.risk_assessment import RiskAssessment
from app.models.recovery_plan import RecoveryPlan
from app.services.app.radar_service import RadarService
from app.services.common.ai_service import AIService


class AppDashboardController:

    @staticmethod
    def index():
        student = g.current_student
        student_id = student["id"]

        StudySession.auto_detect_missed(student_id)

        preferred_daily_hours = float(student.get("preferred_daily_hours") or 3.0)
        weekly_target_hours = round(preferred_daily_hours * 7.0, 1)

        session_stats = StudySession.get_summary_stats(student_id)
        streak = StudySession.get_study_streak(student_id)
        burnout_status = StudySession.get_burnout_risk(student_id)
        week_logged_hours = session_stats.get("week_logged_hours", 0.0)
        weekly_velocity_pct = min(100.0, round((week_logged_hours / weekly_target_hours) * 100.0, 1)) if weekly_target_hours > 0 else 0.0

        today_str = datetime.now().strftime("%Y-%m-%d")
        today_sessions = query("""
            SELECT ss.*,
                   s.name AS subject_name,
                   s.code AS subject_code,
                   s.color_accent,
                   t.title AS task_title
            FROM study_sessions ss
            JOIN subjects s ON ss.subject_id = s.id
            LEFT JOIN tasks t ON ss.task_id = t.id
            WHERE ss.user_id = :uid
              AND (date(ss.start_time) = :today OR substr(ss.start_time, 1, 10) = :today)
              AND ss.status = 1
            ORDER BY ss.start_time ASC
        """, {"uid": student_id, "today": today_str})

        for ts in today_sessions:
            ts["status_meta"] = StudySession.SESSION_STATUS_MAP.get(
                ts.get("session_status", "SCHEDULED"),
                {"label": ts.get("session_status"), "badge": "bg-secondary", "icon": "bi-calendar"}
            )

        today_planned_minutes = sum(ts.get("duration_minutes", 45) for ts in today_sessions if ts.get("session_status") == "SCHEDULED")
        today_planned_hours = round(today_planned_minutes / 60.0, 1)

        exams = Exam.get_by_user(student_id, status=1)
        high_risk_exam = None
        high_risk_plan = None
        upcoming_14_days_count = 0
        total_readiness_sum = 0.0
        evaluated_exams_count = 0

        for ex in exams:
            days = ex.get("days_remaining", 999)
            if 0 <= days <= 14:
                upcoming_14_days_count += 1

            assessment = RiskAssessment.get_by_exam(ex["id"], student_id)
            if not assessment:
                assessment = RadarService.evaluate_exam(student_id, ex["id"], save_to_db=True)

            if assessment and "meta" not in assessment:
                assessment["meta"] = RiskAssessment.RISK_META.get(
                    assessment.get("risk_level", "MEDIUM"),
                    RiskAssessment.RISK_META["MEDIUM"]
                )

            ex["assessment"] = assessment
            if assessment:
                total_readiness_sum += assessment["readiness_score"]
                evaluated_exams_count += 1
                if assessment["risk_level"] == "HIGH" and not high_risk_exam:
                    high_risk_exam = ex
                    high_risk_plan = RecoveryPlan.get_by_exam(ex["id"], student_id)

        avg_readiness = round(total_readiness_sum / evaluated_exams_count, 1) if evaluated_exams_count > 0 else 0.0

        subjects = Subject.get_by_user(student_id, status=1)
        total_all_tasks = 0
        total_all_completed = 0

        for sub in subjects:
            sub_tasks = query("""
                SELECT COUNT(*) as total,
                       SUM(CASE WHEN task_status = 'COMPLETED' THEN 1 ELSE 0 END) as completed
                FROM tasks
                WHERE user_id = :uid AND subject_id = :sid AND status = 1
            """, {"uid": student_id, "sid": sub["id"]})

            t_cnt = sub_tasks[0]["total"] if sub_tasks and sub_tasks[0]["total"] else 0
            c_cnt = sub_tasks[0]["completed"] if sub_tasks and sub_tasks[0]["completed"] else 0
            sub["task_total"] = t_cnt
            sub["task_completed"] = c_cnt
            sub["progress_pct"] = round((c_cnt / t_cnt) * 100.0, 1) if t_cnt > 0 else 0.0

            total_all_tasks += t_cnt
            total_all_completed += c_cnt

            sub_exam = next((ex for ex in exams if ex.get("subject_id") == sub["id"]), None)
            sub["latest_exam"] = sub_exam

        global_syllabus_completion = round((total_all_completed / total_all_tasks) * 100.0, 1) if total_all_tasks > 0 else 0.0

        # AI Recommendation (Dual-Engine: OpenAI when key present, deterministic heuristic fallback)
        ai_recommendation = None
        is_ai_powered = False

        top_pending_tasks = query("""
            SELECT t.*, s.name as subject_name, s.code as subject_code
            FROM tasks t
            JOIN subjects s ON t.subject_id = s.id
            WHERE t.user_id = :uid AND t.status = 1 AND t.task_status != 'COMPLETED'
            ORDER BY 
                CASE t.priority WHEN 'HIGH' THEN 1 WHEN 'MEDIUM' THEN 2 ELSE 3 END ASC,
                t.deadline ASC
            LIMIT 3
        """, {"uid": student_id})

        if AIService.is_available():
            try:
                ai_recommendation = AIService.generate_dashboard_recommendation(
                    student_profile=student,
                    high_risk_exam=high_risk_exam,
                    today_sessions=today_sessions,
                    pending_tasks=top_pending_tasks
                )
                if ai_recommendation:
                    is_ai_powered = True
            except Exception as e:
                print(f"[DashboardController] AI recommendation failed: {e}")
                ai_recommendation = None

        if not ai_recommendation:
            # Deterministic heuristic recommendation
            if high_risk_exam:
                ai_recommendation = (
                    f"Urgent Focus: Your {high_risk_exam['title']} exam is in {high_risk_exam['days_remaining']} days with a "
                    f"{high_risk_exam['assessment']['velocity_deficit_hours']}h velocity backlog. Prioritize your recovery plan actions today."
                )
            elif session_stats.get("missed_count", 0) > 0:
                ai_recommendation = (
                    f"Momentum Check: You have {session_stats['missed_count']} unlogged study session(s). Dedicate a 45-minute focused block today to recover your study pace."
                )
            elif top_pending_tasks:
                first_t = top_pending_tasks[0]
                ai_recommendation = (
                    f"Recommended Target: Focus on '{first_t['title']}' ({first_t['subject_code']}) today — ranked as {first_t['priority']} priority."
                )
            else:
                ai_recommendation = "You're in great shape! Review your covered topics with active recall or plan your next learning sprint."

        return render_template(
            "app/dashboard/index.html",
            student=student,
            session_stats=session_stats,
            week_logged_hours=week_logged_hours,
            weekly_target_hours=weekly_target_hours,
            weekly_velocity_pct=weekly_velocity_pct,
            today_sessions=today_sessions,
            today_planned_hours=today_planned_hours,
            exams=exams[:5],
            upcoming_14_days_count=upcoming_14_days_count,
            avg_readiness=avg_readiness,
            high_risk_exam=high_risk_exam,
            high_risk_plan=high_risk_plan,
            subjects=subjects,
            global_syllabus_completion=global_syllabus_completion,
            total_all_tasks=total_all_tasks,
            total_all_completed=total_all_completed,
            streak=streak,
            burnout_status=burnout_status,
            ai_recommendation=ai_recommendation,
            is_ai_powered=is_ai_powered,
            ai_available=AIService.is_available()
        )

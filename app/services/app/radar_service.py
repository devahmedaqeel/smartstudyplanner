"""
RadarService
------------
Flagship Offline Intelligence Engine for the AI Study Risk & Readiness Radar.
Executes multi-factor readiness scoring, transparent root-cause explainability,
and synthesizes actionable 1-click recovery plans without external cloud API dependencies.
"""

import math
from datetime import datetime
from core import query, query_one, execute
from app.models.exam import Exam
from app.models.task import Task
from app.models.study_session import StudySession
from app.models.user import User
from app.models.risk_assessment import RiskAssessment
from app.models.recovery_plan import RecoveryPlan
from app.services.common.ai_service import AIService


class RadarService:
    """Offline Deterministic Intelligence Service for Exam Risk & Readiness Radar."""

    @staticmethod
    def evaluate_exam(user_id, exam_id, save_to_db=True):
        """
        Evaluate real-time exam readiness score (0-100%), classify risk level,
        and generate explainable causal factors.
        """
        exam = Exam.find_by_id(exam_id, user_id)
        if not exam:
            return None

        user_profile = User.find_by_id(user_id) or {}
        preferred_daily_hours = float(user_profile.get("preferred_daily_hours") or 3.0)
        max_daily_capacity = float(user_profile.get("max_daily_capacity_hours") or 6.0)

        # 1. Lead Time Calculation
        now = datetime.now()
        exam_dt = datetime.strptime(str(exam["exam_date"])[:19], "%Y-%m-%d %H:%M:%S")
        days_remaining = max(0, (exam_dt - now).days)
        hours_remaining = max(0.0, (exam_dt - now).total_seconds() / 3600.0)

        # 2. Syllabus Topics Analysis (linked to exam or under same subject)
        exam_tasks = query("""
            SELECT * FROM tasks
            WHERE user_id = :uid AND (exam_id = :eid OR (exam_id IS NULL AND subject_id = :sid))
              AND status = 1
        """, {"uid": user_id, "eid": exam_id, "sid": exam["subject_id"]})

        total_topics = len(exam_tasks)
        completed_topics = [t for t in exam_tasks if t.get("task_status") == "COMPLETED"]
        pending_topics = [t for t in exam_tasks if t.get("task_status") != "COMPLETED"]

        # Difficulty distribution of pending topics
        hard_pending = [t for t in pending_topics if t.get("difficulty") == "HARD"]
        medium_pending = [t for t in pending_topics if t.get("difficulty") == "MEDIUM"]
        easy_pending = [t for t in pending_topics if t.get("difficulty") == "EASY"]

        # Estimated hours remaining for incomplete material
        est_minutes_needed = sum(t.get("estimated_duration_minutes") or 60 for t in pending_topics)
        est_hours_needed = round(est_minutes_needed / 60.0, 1)

        # Average confidence rating
        conf_ratings = [t.get("confidence_rating", 3) for t in exam_tasks if t.get("confidence_rating")]
        avg_confidence = round(sum(conf_ratings) / len(conf_ratings), 1) if conf_ratings else 3.0

        # Topic completion ratio C (0.0 to 1.0)
        if total_topics > 0:
            raw_coverage = len(completed_topics) / total_topics
        else:
            raw_coverage = 0.5  # Neutral default if no syllabus topics defined yet

        # 3. Session Adherence & Missed Blocks
        recent_sessions = query("""
            SELECT * FROM study_sessions
            WHERE user_id = :uid AND subject_id = :sid AND status = 1
        """, {"uid": user_id, "sid": exam["subject_id"]})

        completed_sessions = [s for s in recent_sessions if s.get("session_status") == "COMPLETED"]
        missed_sessions = [s for s in recent_sessions if s.get("session_status") == "MISSED"]
        total_decided_sessions = len(completed_sessions) + len(missed_sessions)

        if total_decided_sessions > 0:
            adherence_rate = len(completed_sessions) / total_decided_sessions
        else:
            adherence_rate = 1.0  # Perfect adherence if no missed history

        # Recent missed sessions in last 7 days
        recent_missed = [
            s for s in missed_sessions
            if (now - datetime.strptime(str(s["start_time"])[:19], "%Y-%m-%d %H:%M:%S")).days <= 7
        ]
        recent_missed_count = len(recent_missed)

        # 4. Workload Velocity Deficit Calculation
        total_study_capacity_before_exam = days_remaining * preferred_daily_hours
        velocity_deficit_hours = max(0.0, round(est_hours_needed - total_study_capacity_before_exam, 1))

        # 5. Composite Readiness Score Formula
        # Baseline components:
        # - Coverage weight: 50%
        # - Session adherence: 25%
        # - Confidence baseline: 15%
        # - Time availability ratio: 10%
        time_ratio = min(1.0, total_study_capacity_before_exam / max(0.1, est_hours_needed)) if est_hours_needed > 0 else 1.0
        normalized_confidence = min(1.0, max(0.2, avg_confidence / 5.0))

        base_score = (
            (0.50 * raw_coverage) +
            (0.25 * adherence_rate) +
            (0.15 * normalized_confidence) +
            (0.10 * time_ratio)
        ) * 100.0

        # Penalties & Modifiers:
        penalties = 0.0

        # a. Urgency Penalty: <= 3 days left and coverage < 60%
        if days_remaining <= 3 and raw_coverage < 0.60:
            penalties += 15.0

        # b. Hard Topic Clustering Penalty: > 50% of remaining topics are HARD
        if pending_topics and (len(hard_pending) / len(pending_topics)) > 0.50:
            penalties += 10.0

        # c. Recent Missed Sessions Penalty: >= 2 missed blocks recently
        if recent_missed_count >= 2:
            penalties += 10.0
        elif recent_missed_count == 1:
            penalties += 5.0

        # Final clamped score
        readiness_score = round(max(5.0, min(98.0, base_score - penalties)), 1)

        # 6. Risk Level Classification
        if readiness_score >= 75.0:
            risk_level = "LOW"
        elif readiness_score >= 50.0:
            risk_level = "MEDIUM"
        else:
            risk_level = "HIGH"

        # 7. Explainability Generator (Evidence-based causal factors)
        explainable_factors = RadarService._generate_explainability(
            exam=exam,
            days_remaining=days_remaining,
            raw_coverage=raw_coverage,
            total_topics=total_topics,
            pending_count=len(pending_topics),
            hard_pending_count=len(hard_pending),
            recent_missed_count=recent_missed_count,
            est_hours_needed=est_hours_needed,
            velocity_deficit_hours=velocity_deficit_hours,
            preferred_daily_hours=preferred_daily_hours,
            avg_confidence=avg_confidence,
            risk_level=risk_level
        )

        assessment_data = {
            "user_id": user_id,
            "exam_id": exam_id,
            "readiness_score": readiness_score,
            "risk_level": risk_level,
            "risk_factors": explainable_factors,
            "velocity_deficit_hours": velocity_deficit_hours,
            "uncovered_hard_topics_count": len(hard_pending),
            "confidence_average": avg_confidence,
            "days_remaining": days_remaining,
            "raw_coverage": round(raw_coverage * 100, 1),
            "est_hours_needed": est_hours_needed,
            "adherence_rate": round(adherence_rate * 100, 1),
            "recent_missed_count": recent_missed_count,
            "meta": RiskAssessment.RISK_META.get(risk_level, RiskAssessment.RISK_META["MEDIUM"])
        }

        if save_to_db:
            RiskAssessment.create(
                user_id=user_id,
                exam_id=exam_id,
                readiness_score=readiness_score,
                risk_level=risk_level,
                risk_factors=explainable_factors,
                velocity_deficit_hours=velocity_deficit_hours,
                uncovered_hard_topics_count=len(hard_pending),
                confidence_average=avg_confidence
            )
            saved_record = RiskAssessment.get_by_exam(exam_id, user_id)
            if saved_record:
                assessment_data["id"] = saved_record["id"]
                assessment_data["created_at"] = saved_record["created_at"]

        return assessment_data

    @staticmethod
    def generate_recovery_plan(user_id, exam_id, assessment_id=None, save_to_db=True):
        """
        Synthesize an actionable, prioritized recovery plan with concrete study steps
        and extra hours calculation using deterministic offline heuristics.
        """
        # Ensure fresh assessment
        assessment = None
        if assessment_id:
            assessment = RiskAssessment.find_by_id(assessment_id, user_id)
        if not assessment:
            assessment = RiskAssessment.get_by_exam(exam_id, user_id)
        if not assessment:
            assessment = RadarService.evaluate_exam(user_id, exam_id, save_to_db=True)

        exam = Exam.find_by_id(exam_id, user_id)
        user_profile = User.find_by_id(user_id) or {}
        preferred_daily_hours = float(user_profile.get("preferred_daily_hours") or 3.0)

        # Fetch incomplete topics for triage
        pending_topics = query("""
            SELECT * FROM tasks
            WHERE user_id = :uid AND (exam_id = :eid OR (exam_id IS NULL AND subject_id = :sid))
              AND status = 1 AND task_status != 'COMPLETED'
            ORDER BY 
                CASE difficulty WHEN 'HARD' THEN 1 WHEN 'MEDIUM' THEN 2 ELSE 3 END ASC,
                confidence_rating ASC
        """, {"uid": user_id, "eid": exam_id, "sid": exam["subject_id"]})

        days_left = max(1, exam.get("days_remaining", 7))
        deficit_hours = float(assessment.get("velocity_deficit_hours", 0.0))

        # Daily extra hours calculation
        if deficit_hours > 0:
            daily_extra = round(deficit_hours / float(days_left), 1)
        elif assessment.get("risk_level") in ["MEDIUM", "HIGH"]:
            daily_extra = 1.0
        else:
            daily_extra = 0.5

        # 1. Dual-Engine Intelligence: Try OpenAI LLM if configured and available
        ai_generated = 0
        actions = []
        strategy_summary = None

        if AIService.is_available():
            try:
                ai_result = AIService.generate_recovery_plan(
                    exam_data=exam,
                    pending_topics=pending_topics,
                    assessment_data=assessment,
                    user_profile=user_profile
                )
                if ai_result and ai_result.get("strategy_summary") and ai_result.get("recovery_actions"):
                    strategy_summary = ai_result["strategy_summary"].strip()
                    actions = ai_result["recovery_actions"]
                    daily_extra = ai_result.get("daily_extra_hours_needed", daily_extra)
                    ai_generated = 1
                    print(f"[RadarService] Successfully synthesized OpenAI-powered recovery plan for exam #{exam_id}")
            except Exception as ai_err:
                print(f"[RadarService] OpenAI generation failed ({ai_err}), engaging deterministic heuristic fallback.")
                ai_generated = 0

        # 2. Fallback to Deterministic Heuristic Engine if AI is unconfigured or failed
        if not actions or not strategy_summary:
            ai_generated = 0
            step_num = 1

            # Action 1: Hard Topics Triage
            hard_topics = [t for t in pending_topics if t.get("difficulty") == "HARD"]
            if hard_topics:
                t_sample = hard_topics[0]
                actions.append({
                    "step": step_num,
                    "title": f"Priority Triage: {t_sample['title']}",
                    "detail": f"Focus on this high-yield, complex chapter first. Break it into an initial 60-minute conceptual drill before attempting problem sets.",
                    "task_id": t_sample["id"],
                    "duration_minutes": 60,
                    "priority": "HIGH",
                    "badge": "bg-danger text-white",
                    "icon": "bi-exclamation-octagon"
                })
                step_num += 1

            # Action 2: Medium Topics or Next Chapter
            medium_topics = [t for t in pending_topics if t.get("difficulty") == "MEDIUM"]
            if medium_topics:
                t_med = medium_topics[0]
                actions.append({
                    "step": step_num,
                    "title": f"Core Practice: {t_med['title']}",
                    "detail": f"Schedule a 45-minute focused session to work through standard textbook examples and verify key formulas.",
                    "task_id": t_med["id"],
                    "duration_minutes": 45,
                    "priority": "MEDIUM",
                    "badge": "bg-warning text-dark",
                    "icon": "bi-lightning-charge"
                })
                step_num += 1

            # Action 3: Weekend Buffer Block / Deficit Catch-Up
            actions.append({
                "step": step_num,
                "title": "Weekend Intensive Catch-Up Block",
                "detail": f"Add an extra {daily_extra} hrs/day block during the upcoming weekend to eliminate the current {deficit_hours}h preparation backlog.",
                "task_id": None,
                "duration_minutes": int(daily_extra * 60) if daily_extra > 0 else 60,
                "priority": "HIGH" if deficit_hours > 2.0 else "MEDIUM",
                "badge": "bg-primary text-white",
                "icon": "bi-calendar-plus"
            })
            step_num += 1

            # Action 4: Active Recall & Mock Self-Assessment
            actions.append({
                "step": step_num,
                "title": "Active Recall & Formula Verification Sprint",
                "detail": "Conduct a 30-minute closed-book self-quiz on core definitions, formulas, and edge cases to test memory retention.",
                "task_id": None,
                "duration_minutes": 30,
                "priority": "LOW",
                "badge": "bg-info text-dark",
                "icon": "bi-patch-check"
            })

            # Strategic Summary
            if assessment["risk_level"] == "HIGH":
                strategy_summary = (
                    f"High Risk Intervention Plan: With {days_left} day(s) until your {exam['title']}, "
                    f"you currently have a {deficit_hours}h study velocity deficit. Execute the prioritized triage steps "
                    f"below and commit an additional {daily_extra} hour(s) daily to safeguard your target grade."
                )
            elif assessment["risk_level"] == "MEDIUM":
                strategy_summary = (
                    f"Moderate Adjustment Plan: You are within striking distance of readiness. "
                    f"Allocating {daily_extra} extra hour(s) per day and reviewing uncovered hard topics "
                    f"will bring your exam readiness score safely into the Low Risk green zone."
                )
            else:
                strategy_summary = (
                    f"Maintenance & Polish Strategy: You are on track for {exam['title']}. "
                    f"Focus on active recall, summary formula sheets, and mock problems to maintain peak retention."
                )

        plan_data = {
            "user_id": user_id,
            "risk_assessment_id": assessment["id"],
            "exam_id": exam_id,
            "strategy_summary": strategy_summary,
            "recovery_actions": actions,
            "daily_extra_hours_needed": daily_extra,
            "ai_generated": ai_generated,
            "plan_status": "ACTIVE"
        }

        if save_to_db:
            # Dismiss any prior active plans for this exam so only the latest is active
            execute(
                "UPDATE recovery_plans SET plan_status = 'DISMISSED' WHERE user_id = :uid AND exam_id = :eid AND plan_status = 'ACTIVE'",
                {"uid": user_id, "eid": exam_id}
            )

            RecoveryPlan.create(
                user_id=user_id,
                risk_assessment_id=assessment["id"],
                exam_id=exam_id,
                strategy_summary=strategy_summary,
                recovery_actions=actions,
                daily_extra_hours_needed=daily_extra,
                ai_generated=ai_generated,
                plan_status="ACTIVE"
            )
            saved_plan = RecoveryPlan.get_by_exam(exam_id, user_id)
            if saved_plan:
                plan_data["id"] = saved_plan["id"]

        return plan_data

    @staticmethod
    def _generate_explainability(exam, days_remaining, raw_coverage, total_topics, pending_count, hard_pending_count, recent_missed_count, est_hours_needed, velocity_deficit_hours, preferred_daily_hours, avg_confidence, risk_level):
        """Synthesize plain-language, evidence-based explainability factors."""
        factors = []

        # 1. Timeline & Syllabus Coverage
        if days_remaining <= 3 and raw_coverage < 0.60:
            factors.append({
                "type": "URGENCY",
                "severity": "DANGER",
                "icon": "bi-alarm-fill",
                "title": "Acute Cramming Danger",
                "message": f"Only {days_remaining} day(s) remain with {round((1.0 - raw_coverage) * 100)}% of the syllabus still incomplete."
            })
        elif raw_coverage < 0.40:
            factors.append({
                "type": "COVERAGE",
                "severity": "WARNING",
                "icon": "bi-pie-chart-fill",
                "title": "Low Syllabus Coverage",
                "message": f"Only {round(raw_coverage * 100)}% of syllabus topics have been completed ({total_topics - pending_count}/{total_topics} topics)."
            })
        else:
            factors.append({
                "type": "COVERAGE",
                "severity": "SUCCESS",
                "icon": "bi-check-circle-fill",
                "title": "Steady Syllabus Coverage",
                "message": f"{round(raw_coverage * 100)}% of syllabus chapters completed."
            })

        # 2. Hard Topic Bottlenecks
        if hard_pending_count > 0:
            factors.append({
                "type": "DIFFICULTY",
                "severity": "DANGER" if hard_pending_count >= 2 else "WARNING",
                "icon": "bi-fire",
                "title": f"{hard_pending_count} Uncovered Hard Topic(s)",
                "message": f"High cognitive load chapters remain incomplete. These topics demand 1.5x more practice buffer."
            })

        # 3. Velocity Deficit
        if velocity_deficit_hours > 0:
            factors.append({
                "type": "VELOCITY",
                "severity": "DANGER",
                "icon": "bi-speedometer",
                "title": f"Velocity Deficit: {velocity_deficit_hours}h Backlog",
                "message": f"Estimated material requires {est_hours_needed} hours, exceeding your scheduled study pace of {preferred_daily_hours}h/day."
            })

        # 4. Missed Study Sessions
        if recent_missed_count >= 2:
            factors.append({
                "type": "ADHERENCE",
                "severity": "DANGER",
                "icon": "bi-calendar-x-fill",
                "title": f"{recent_missed_count} Missed Study Sessions",
                "message": f"Unlogged or missed study blocks in the last 7 days have reduced preparation momentum."
            })
        elif recent_missed_count == 1:
            factors.append({
                "type": "ADHERENCE",
                "severity": "WARNING",
                "icon": "bi-exclamation-triangle-fill",
                "title": "1 Missed Study Session",
                "message": "A missed study session accumulated minor preparation backlog."
            })

        # 5. Topic Confidence Ratings
        if avg_confidence < 3.0:
            factors.append({
                "type": "CONFIDENCE",
                "severity": "WARNING",
                "icon": "bi-star-half",
                "title": f"Low Self-Assessed Confidence ({avg_confidence}/5)",
                "message": "Self-rated topic understanding indicates conceptual uncertainty in key syllabus chapters."
            })
        elif avg_confidence >= 4.0:
            factors.append({
                "type": "CONFIDENCE",
                "severity": "SUCCESS",
                "icon": "bi-star-fill",
                "title": f"High Topic Confidence ({avg_confidence}/5)",
                "message": "Strong self-assessed comprehension across covered syllabus topics."
            })

        return factors

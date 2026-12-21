"""
Flashcard Model
---------------
Manages active recall spaced-repetition flashcards.
Directly links recall performance to task confidence ratings
and AI Risk Radar calibration.
"""

from core import query, query_one, execute


class Flashcard:
    """Flashcard Model using raw SQL queries."""

    MASTERY_LEVELS = ["NEW", "LEARNING", "REVIEW", "MASTERED"]

    MASTERY_MAP = {
        "NEW": {"label": "New Card", "badge": "bg-secondary text-white", "icon": "bi-sparkles"},
        "LEARNING": {"label": "Needs Practice", "badge": "bg-danger text-white", "icon": "bi-exclamation-circle"},
        "REVIEW": {"label": "Reviewing", "badge": "bg-warning text-dark", "icon": "bi-arrow-repeat"},
        "MASTERED": {"label": "Mastered", "badge": "bg-success text-white", "icon": "bi-check-circle-fill"},
    }

    @staticmethod
    def get_by_user(user_id, subject_id=None, mastery_level=None):
        """Fetch all active flashcards for a student with course details."""
        sql = """
            SELECT fc.*,
                   s.name AS subject_name, s.code AS subject_code, s.color_accent,
                   t.title AS task_title, t.difficulty AS task_difficulty, t.confidence_rating AS task_confidence
            FROM flashcards fc
            JOIN subjects s ON fc.subject_id = s.id
            LEFT JOIN tasks t ON fc.task_id = t.id
            WHERE fc.user_id = :uid AND fc.status = 1
        """
        params = {"uid": user_id}

        if subject_id:
            sql += " AND fc.subject_id = :sid"
            params["sid"] = subject_id

        if mastery_level and mastery_level != "ALL":
            sql += " AND fc.mastery_level = :mlevel"
            params["mlevel"] = mastery_level

        sql += " ORDER BY fc.created_at DESC"
        cards = query(sql, params)
        for c in cards:
            c["mastery_meta"] = Flashcard.MASTERY_MAP.get(c.get("mastery_level"), Flashcard.MASTERY_MAP["NEW"])
        return cards

    @staticmethod
    def find_by_id(card_id, user_id):
        """Find a single flashcard scoped to the student."""
        sql = """
            SELECT fc.*, s.name AS subject_name, s.code AS subject_code
            FROM flashcards fc
            JOIN subjects s ON fc.subject_id = s.id
            WHERE fc.id = :id AND fc.user_id = :uid AND fc.status = 1
        """
        res = query_one(sql, {"id": card_id, "uid": user_id})
        if res:
            res["mastery_meta"] = Flashcard.MASTERY_MAP.get(res.get("mastery_level"), Flashcard.MASTERY_MAP["NEW"])
        return res

    @staticmethod
    def create(user_id, subject_id, question, answer, task_id=None):
        """Insert a new flashcard."""
        sql = """
            INSERT INTO flashcards (
                user_id, subject_id, task_id,
                question, answer, mastery_level,
                review_count, status, created_at, updated_at
            )
            VALUES (
                :uid, :sid, :tid,
                :q, :a, 'NEW',
                0, 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
            )
        """
        return execute(sql, {
            "uid": user_id,
            "sid": subject_id,
            "tid": task_id if task_id else None,
            "q": question.strip(),
            "a": answer.strip()
        })

    @staticmethod
    def record_review(card_id, user_id, rating):
        """
        Record self-assessment result:
        rating in ('EASY', 'MEDIUM', 'HARD')
        Updates flashcard mastery and recalibrates linked task confidence rating!
        """
        card = Flashcard.find_by_id(card_id, user_id)
        if not card:
            return False

        if rating == "EASY":
            new_mastery = "MASTERED"
            conf_delta = +1
        elif rating == "MEDIUM":
            new_mastery = "REVIEW"
            conf_delta = 0
        else:  # HARD
            new_mastery = "LEARNING"
            conf_delta = -1

        execute("""
            UPDATE flashcards
            SET mastery_level = :mlevel,
                review_count = review_count + 1,
                last_reviewed_at = CURRENT_TIMESTAMP,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = :id AND user_id = :uid
        """, {"id": card_id, "uid": user_id, "mlevel": new_mastery})

        # Recalibrate linked Task confidence if applicable
        if card.get("task_id"):
            task_id = card["task_id"]
            t_row = query_one("SELECT confidence_rating, revision_count FROM tasks WHERE id = :tid AND user_id = :uid", {"tid": task_id, "uid": user_id})
            if t_row:
                curr_conf = t_row.get("confidence_rating") or 3
                new_conf = max(1, min(5, curr_conf + conf_delta))
                execute("""
                    UPDATE tasks
                    SET confidence_rating = :nconf,
                        revision_count = revision_count + 1,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = :tid AND user_id = :uid
                """, {"tid": task_id, "uid": user_id, "nconf": new_conf})

        return new_mastery

    @staticmethod
    def generate_from_topics(user_id, subject_id=None):
        """
        Auto-generates flashcards from syllabus topics that don't have flashcards yet.
        High-yield feature for immediate exam preparation.
        """
        sql = """
            SELECT t.*, s.name as subject_name, s.code as subject_code
            FROM tasks t
            JOIN subjects s ON t.subject_id = s.id
            WHERE t.user_id = :uid AND t.status = 1
              AND t.id NOT IN (SELECT task_id FROM flashcards WHERE user_id = :uid AND task_id IS NOT NULL)
        """
        params = {"uid": user_id}
        if subject_id:
            sql += " AND t.subject_id = :sid"
            params["sid"] = subject_id

        topics = query(sql, params)
        count = 0
        for t in topics:
            q = f"Key Concept: {t['title']}"
            a = (
                f"Course: {t['subject_code']} ({t['subject_name']})\n\n"
                f"Syllabus Scope: {t.get('description') or 'Core topic definitions, formulas, and edge cases.'}\n"
                f"Difficulty: {t.get('difficulty')} | Mastery Target: Level 4+"
            )
            Flashcard.create(user_id, t["subject_id"], q, a, task_id=t["id"])
            count += 1
        return count

    @staticmethod
    def delete(card_id, user_id):
        """Soft delete a flashcard."""
        return execute(
            "UPDATE flashcards SET status = 0, updated_at = CURRENT_TIMESTAMP WHERE id = :id AND user_id = :uid",
            {"id": card_id, "uid": user_id}
        )

    @staticmethod
    def get_summary_stats(user_id):
        """Calculate aggregate mastery counts."""
        res = query_one("""
            SELECT
                COUNT(*) as total_cards,
                SUM(CASE WHEN mastery_level = 'MASTERED' THEN 1 ELSE 0 END) as mastered_count,
                SUM(CASE WHEN mastery_level = 'REVIEW' THEN 1 ELSE 0 END) as review_count,
                SUM(CASE WHEN mastery_level = 'LEARNING' THEN 1 ELSE 0 END) as learning_count,
                SUM(CASE WHEN mastery_level = 'NEW' THEN 1 ELSE 0 END) as new_count
            FROM flashcards
            WHERE user_id = :uid AND status = 1
        """, {"uid": user_id})

        total = res["total_cards"] if res and res["total_cards"] else 0
        mastered = res["mastered_count"] if res and res["mastered_count"] else 0
        mastery_rate = round((mastered / total) * 100, 1) if total > 0 else 0.0

        return {
            "total_cards": total,
            "mastered_count": mastered,
            "review_count": res["review_count"] if res and res["review_count"] else 0,
            "learning_count": res["learning_count"] if res and res["learning_count"] else 0,
            "new_count": res["new_count"] if res and res["new_count"] else 0,
            "mastery_rate": mastery_rate
        }


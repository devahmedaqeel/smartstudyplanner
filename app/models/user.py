from werkzeug.security import generate_password_hash, check_password_hash
from core import query, query_one, execute


class User:

    @staticmethod
    def get_all():
        return query("SELECT * FROM users ORDER BY id DESC")

    @staticmethod
    def find_by_id(user_id):
        return query_one("SELECT * FROM users WHERE id = :id", {"id": user_id})

    @staticmethod
    def find_by_username(username):
        return query_one("SELECT * FROM users WHERE username = :username", {"username": username})

    @staticmethod
    def find_by_email(email):
        return query_one("SELECT * FROM users WHERE email = :email", {"email": email})

    @staticmethod
    def check_password(password_hash, password):
        return check_password_hash(password_hash, password)

    @staticmethod
    def authenticate(identity, password):
        user = User.find_by_email(identity)
        if not user:
            user = User.find_by_username(identity)
        if not user and identity in ("demo_student", "demo_student@planner.local"):
            user = User.find_by_username("shahzaib") or User.find_by_email("shahzaib@planner.local")
        if not user and identity in ("ahsan_faryad", "student", "student@smartstudy.com", "student@planner.local"):
            user = User.find_by_username("ahsan") or User.find_by_email("ahsan@planner.local")
        if user and User.check_password(user["password_hash"], password):
            return user
        return None

    @staticmethod
    def create(username, email, password, full_name, role="student", preferred_daily_hours=3.0, preferred_timeslot="Evening", session_duration_minutes=45, pace_factor=1.0, max_daily_capacity_hours=6.0):
        password_hash = generate_password_hash(password)
        sql = """
            INSERT INTO users (username, email, password_hash, full_name, role, preferred_daily_hours, preferred_timeslot, session_duration_minutes, pace_factor, max_daily_capacity_hours, status)
            VALUES (:username, :email, :password_hash, :full_name, :role, :hours, :timeslot, :duration, :pace_factor, :max_capacity, 1)
        """
        return execute(sql, {
            "username": username,
            "email": email,
            "password_hash": password_hash,
            "full_name": full_name,
            "role": role,
            "hours": preferred_daily_hours,
            "timeslot": preferred_timeslot,
            "duration": session_duration_minutes,
            "pace_factor": pace_factor,
            "max_capacity": max_daily_capacity_hours
        })

    @staticmethod
    def update_preferences(user_id, preferred_daily_hours, preferred_timeslot, session_duration_minutes, pace_factor=1.0, max_daily_capacity_hours=6.0):
        sql = """
            UPDATE users 
            SET preferred_daily_hours = :hours, preferred_timeslot = :timeslot, 
                session_duration_minutes = :duration, pace_factor = :pace_factor, 
                max_daily_capacity_hours = :max_capacity, updated_at = CURRENT_TIMESTAMP
            WHERE id = :id
        """
        return execute(sql, {
            "id": user_id,
            "hours": preferred_daily_hours,
            "timeslot": preferred_timeslot,
            "duration": session_duration_minutes,
            "pace_factor": pace_factor,
            "max_capacity": max_daily_capacity_hours
        })

    @staticmethod
    def update_profile(user_id, full_name, email, username):
        sql = """
            UPDATE users
            SET full_name = :full_name, email = :email, username = :username, updated_at = CURRENT_TIMESTAMP
            WHERE id = :id
        """
        return execute(sql, {
            "id": user_id,
            "full_name": full_name,
            "email": email,
            "username": username
        })

    @staticmethod
    def update_password(user_id, new_password):
        password_hash = generate_password_hash(new_password)
        sql = """
            UPDATE users
            SET password_hash = :password_hash, updated_at = CURRENT_TIMESTAMP
            WHERE id = :id
        """
        return execute(sql, {
            "id": user_id,
            "password_hash": password_hash
        })

    @staticmethod
    def count_all():
        res = query_one("SELECT COUNT(*) as total FROM users")
        return res["total"] if res else 0

    @staticmethod
    def count_by_role(role="student"):
        res = query_one("SELECT COUNT(*) as total FROM users WHERE role = :role", {"role": role})
        return res["total"] if res else 0

    @staticmethod
    def count_students_stats():
        res = query_one("""
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN status = 1 THEN 1 ELSE 0 END) as active,
                SUM(CASE WHEN status = 0 THEN 1 ELSE 0 END) as inactive
            FROM users 
            WHERE role = 'student'
        """)
        if not res:
            return {"total": 0, "active": 0, "inactive": 0}
        return {
            "total": res["total"] or 0,
            "active": res["active"] or 0,
            "inactive": res["inactive"] or 0
        }

    @staticmethod
    def get_students(search=None, status=None):
        conditions = ["role = 'student'"]
        params = {}

        if search:
            conditions.append("(full_name LIKE :search OR email LIKE :search OR username LIKE :search)")
            params["search"] = f"%{search}%"

        if status is not None and status != "":
            conditions.append("status = :status")
            params["status"] = int(status)

        where_clause = " WHERE " + " AND ".join(conditions)
        sql = f"SELECT * FROM users {where_clause} ORDER BY id DESC"
        return query(sql, params)

    @staticmethod
    def toggle_status(user_id):
        user = User.find_by_id(user_id)
        if not user:
            return None
        new_status = 0 if user.get("status") == 1 else 1
        sql = "UPDATE users SET status = :status, updated_at = CURRENT_TIMESTAMP WHERE id = :id"
        execute(sql, {"id": user_id, "status": new_status})
        return new_status

    @staticmethod
    def admin_update_student(user_id, full_name, email, username, preferred_daily_hours, preferred_timeslot, session_duration_minutes, pace_factor=1.0, max_daily_capacity_hours=6.0, status=1):
        sql = """
            UPDATE users
            SET full_name = :full_name, email = :email, username = :username,
                preferred_daily_hours = :hours, preferred_timeslot = :timeslot,
                session_duration_minutes = :duration, pace_factor = :pace_factor,
                max_daily_capacity_hours = :max_capacity, status = :status,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = :id
        """
        return execute(sql, {
            "id": user_id,
            "full_name": full_name,
            "email": email,
            "username": username,
            "hours": float(preferred_daily_hours),
            "timeslot": preferred_timeslot,
            "duration": int(session_duration_minutes),
            "pace_factor": float(pace_factor),
            "max_capacity": float(max_daily_capacity_hours),
            "status": int(status)
        })

    @staticmethod
    def get_student_academic_summary(user_id):
        subjects_count = query_one("SELECT COUNT(*) as c FROM subjects WHERE user_id = :uid", {"uid": user_id})
        exams_count = query_one("SELECT COUNT(*) as c FROM exams WHERE user_id = :uid", {"uid": user_id})
        tasks_count = query_one("SELECT COUNT(*) as c FROM tasks WHERE user_id = :uid", {"uid": user_id})
        sessions_count = query_one("SELECT COUNT(*) as c FROM study_sessions WHERE user_id = :uid", {"uid": user_id})
        assessments = query("SELECT * FROM risk_assessments WHERE user_id = :uid ORDER BY id DESC LIMIT 5", {"uid": user_id})

        return {
            "total_subjects": subjects_count["c"] if subjects_count else 0,
            "total_exams": exams_count["c"] if exams_count else 0,
            "total_tasks": tasks_count["c"] if tasks_count else 0,
            "total_sessions": sessions_count["c"] if sessions_count else 0,
            "recent_assessments": assessments
        }

    @staticmethod
    def delete(user_id):
        return execute("DELETE FROM users WHERE id = :id", {"id": user_id})

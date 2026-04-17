import sqlite3
from database.models import DB_PATH

# ---------- Заявки ----------
def save_application(project: str, user_id: int, username: str, full_name: str, text: str):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO applications (project, user_id, username, full_name, text, is_processed)
        VALUES (?, ?, ?, ?, ?, 0)
    """, (project, user_id, username, full_name, text))
    conn.commit()
    app_id = cur.lastrowid
    conn.close()
    return app_id

def get_applications(project: str = None, limit: int = 10, offset: int = 0):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    if project:
        cur.execute("""
            SELECT id, project, user_id, username, full_name, text, created_at, is_processed
            FROM applications WHERE project = ?
            ORDER BY created_at DESC LIMIT ? OFFSET ?
        """, (project, limit, offset))
    else:
        cur.execute("""
            SELECT id, project, user_id, username, full_name, text, created_at, is_processed
            FROM applications
            ORDER BY created_at DESC LIMIT ? OFFSET ?
        """, (limit, offset))
    rows = cur.fetchall()
    conn.close()
    return rows

def get_applications_count(project: str = None):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    if project:
        cur.execute("SELECT COUNT(*) FROM applications WHERE project = ?", (project,))
    else:
        cur.execute("SELECT COUNT(*) FROM applications")
    count = cur.fetchone()[0]
    conn.close()
    return count

def get_application_by_id(app_id: int):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        SELECT id, project, user_id, username, full_name, text, created_at, is_processed
        FROM applications WHERE id = ?
    """, (app_id,))
    row = cur.fetchone()
    conn.close()
    return row

def delete_application(app_id: int):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DELETE FROM applications WHERE id = ?", (app_id,))
    conn.commit()
    conn.close()

def mark_application_processed(app_id: int):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("UPDATE applications SET is_processed = 1 WHERE id = ?", (app_id,))
    conn.commit()
    conn.close()

def get_unprocessed_count():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM applications WHERE is_processed = 0")
    count = cur.fetchone()[0]
    conn.close()
    return count

def get_all_applications():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT id, project, user_id, username, full_name, text, created_at, is_processed FROM applications ORDER BY created_at DESC")
    rows = cur.fetchall()
    conn.close()
    return rows

# ---------- Отзывы ----------
def save_feedback(user_id: int, username: str, full_name: str, rating: int, text: str):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO feedback (user_id, username, full_name, rating, text, is_published)
        VALUES (?, ?, ?, ?, ?, 0)
    """, (user_id, username, full_name, rating, text))
    conn.commit()
    fid = cur.lastrowid
    conn.close()
    return fid

def get_feedback(only_published: bool = True, limit: int = 10):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    query = "SELECT id, user_id, username, full_name, rating, text, created_at, is_published FROM feedback"
    if only_published:
        query += " WHERE is_published = 1"
    query += " ORDER BY created_at DESC LIMIT ?"
    cur.execute(query, (limit,))
    rows = cur.fetchall()
    conn.close()
    return rows

def publish_feedback(feedback_id: int):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("UPDATE feedback SET is_published = 1 WHERE id = ?", (feedback_id,))
    conn.commit()
    conn.close()

def delete_feedback(feedback_id: int):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DELETE FROM feedback WHERE id = ?", (feedback_id,))
    conn.commit()
    conn.close()

# ---------- Новости (с фото) ----------
def add_news(title: str, content: str, photo_id: str = None):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("INSERT INTO news (title, content, photo_id) VALUES (?, ?, ?)", (title, content, photo_id))
    conn.commit()
    nid = cur.lastrowid
    conn.close()
    return nid

def get_news(news_id: int = None, limit: int = 5):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    if news_id:
        cur.execute("SELECT id, title, content, photo_id, created_at, updated_at FROM news WHERE id = ?", (news_id,))
        row = cur.fetchone()
    else:
        cur.execute("SELECT id, title, content, photo_id, created_at, updated_at FROM news ORDER BY created_at DESC LIMIT ?", (limit,))
        row = cur.fetchall()
    conn.close()
    return row

def update_news(news_id: int, title: str, content: str, photo_id: str = None):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("UPDATE news SET title = ?, content = ?, photo_id = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (title, content, photo_id, news_id))
    conn.commit()
    conn.close()

def delete_news(news_id: int):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DELETE FROM news WHERE id = ?", (news_id,))
    conn.commit()
    conn.close()

# ---------- Пользователи ----------
def upsert_user(user_id: int, username: str = None, full_name: str = None):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO users (user_id, username, full_name, last_activity)
        VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(user_id) DO UPDATE SET
            username = excluded.username,
            full_name = excluded.full_name,
            last_activity = CURRENT_TIMESTAMP
    """, (user_id, username, full_name))
    conn.commit()
    conn.close()

def get_all_users():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT user_id, username, full_name FROM users")
    rows = cur.fetchall()
    conn.close()
    return rows

# ---------- Платежи (касса) ----------
def add_payment(user_id: int, username: str, amount: float, description: str):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("INSERT INTO payments (user_id, username, amount, description) VALUES (?, ?, ?, ?)",
                (user_id, username, amount, description))
    conn.commit()
    conn.close()

def get_total_revenue():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT SUM(amount) FROM payments")
    total = cur.fetchone()[0] or 0.0
    conn.close()
    return total

def get_payments(limit: int = 20):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT id, user_id, username, amount, description, created_at FROM payments ORDER BY created_at DESC LIMIT ?", (limit,))
    rows = cur.fetchall()
    conn.close()
    return rows
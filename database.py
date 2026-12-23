import json
import logging
import sqlite3


def initialize_db(db_name: str) -> bool:
    try:
        with sqlite3.connect(db_name) as conn:
            cursor = conn.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY,
                    title TEXT,
                    done BOOL NOT NULL DEFAULT 0
                )
                """)

            row_count = cursor.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]

            if row_count <= 0:
                tasks = [
                (1, 'Create weekly progress reports for my group thesis', 0),
                (2, 'Check my email and Indeed inbox', 1),
                (3, 'Search for tech-related internships', 0)
                ]
                cursor.executemany(
                    "INSERT INTO tasks (id, title, done) VALUES (?, ?, ?)", tasks
                )
            conn.commit()
            conn.close()
        print(f"Successfully initialized {db_name}")
        return True
    except sqlite3.Error:
        print(f"problem intializing database: {db_name}")
        return False


def fetch_all(db_name: str):
    try:
        with sqlite3.connect(db_name) as conn:
            cursor = conn.cursor()
            rows = cursor.execute("SELECT * FROM tasks").fetchall()[:]
            return rows
    except sqlite3.Error:
        print(f"unsuccessful fetch all: {db_name}")


def fetch_task(db_name: str, task_id: int):
    try:
        with sqlite3.connect(db_name) as conn:
            cursor = conn.cursor()
            rows = cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
            return rows
    except sqlite3.Error:
        print(f"unsuccessful ID fetch: {db_name, task_id}")


def insert_task(db_name: str, task_title: str):
    try:
        with sqlite3.connect(db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO tasks (title, done) VALUES (?, 0)", (task_title,))
            conn.commit()

            new_id = cursor.lastrowid
        return new_id
    except sqlite3.Error:
        print(f"Unsuccessful insertion {db_name, task_title}")
        return None


def put_task(db_name: str, task_id: int, task_title: str | None, task_done: bool | None):
    try:
        with sqlite3.connect(db_name) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            existing_task = cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()

            if existing_task:
                task_title = task_title if (task_title is not None) else existing_task["title"]
                task_done = task_done if (task_done is not None) else existing_task["done"]
                cursor.execute("""
                    UPDATE tasks
                    SET title = ?, done = ?
                    WHERE id = ?
                    """, (task_title, task_done, task_id))
                conn.commit()
                return {"id": task_id, "title": task_title, "done": task_done}

            return None

    except sqlite3.Error:
        print("Unsuccessful insertion for %r", task_title)
        return None



def remove_task(db_name: str, task_id):
    try:
        with sqlite3.connect(db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            return True
    except sqlite3.Error:
        print(f"Unsuccessful deletion for {task_id}")
        return None

import json
import logging
import psycopg
import os
from dotenv import load_dotenv

load_dotenv()

db_url = os.environ["DATABASE_URL"]

def initialize_db(db_url: str) -> bool:
    try:
        with psycopg.connect(db_url) as conn:
            cursor = conn.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id SERIAL PRIMARY KEY,
                    title TEXT,
                    done BOOL NOT NULL DEFAULT FALSE
                )
                """)

            row_count = cursor.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]

            if row_count <= 0:
                tasks = [
                (1, 'Create weekly progress reports for my group thesis', True),
                (2, 'Check my email and Indeed inbox', True),
                (3, 'Search for tech-related internships', False)
                ]
                cursor.executemany(
                    "INSERT INTO tasks (id, title, done) VALUES (%s, %s, %s)", tasks
                )
            conn.commit()
            conn.close()
        print(f"Successfully initialized {db_url}")
        return True
    except psycopg.Error:
        print(f"problem intializing database: {db_url}")
        return False


def fetch_all(db_url: str):
    try:
        with psycopg.connect(db_url) as conn:
            cursor = conn.cursor()
            rows = cursor.execute("SELECT * FROM tasks").fetchall()[:]
            return rows
    except psycopg.Error:
        print(f"unsuccessful fetch all: {db_url}")


def fetch_task(db_url: str, task_id: int):
    try:
        with psycopg.connect(db_url) as conn:
            cursor = conn.cursor()
            rows = cursor.execute("SELECT * FROM tasks WHERE id = %s", (task_id,)).fetchone()
            return rows
    except psycopg.Error:
        print(f"unsuccessful ID fetch: {db_url, task_id}")


def insert_task(db_url: str, task_title: str):
    try:
        with psycopg.connect(db_url) as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO tasks (title, done) VALUES (%s, False)", (task_title,))
            conn.commit()

            new_id = cursor.lastrowid
        return new_id
    except psycopg.Error:
        print(f"Unsuccessful insertion {db_url, task_title}")
        return None


def put_task(db_url: str, task_id: int, task_title: str | None, task_done: bool | None):
    try:
        with psycopg.connect(db_url) as conn:
            conn.row_factory = psycopg.Row
            cursor = conn.cursor()
            existing_task = cursor.execute("SELECT * FROM tasks WHERE id = %s", (task_id,)).fetchone()

            if existing_task:
                task_title = task_title if (task_title is not None) else existing_task["title"]
                task_done = task_done if (task_done is not None) else existing_task["done"]
                cursor.execute("""
                    UPDATE tasks
                    SET title = %s, done = %s
                    WHERE id = %s
                    """, (task_title, task_done, task_id))
                conn.commit()
                return {"id": task_id, "title": task_title, "done": task_done}

            return None

    except psycopg.Error:
        print("Unsuccessful insertion for %r", task_title)
        return None



def remove_task(db_url: str, task_id):
    try:
        with psycopg.connect(db_url) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
            conn.commit()
            return True
    except psycopg.Error:
        print(f"Unsuccessful deletion for {task_id}")
        return None

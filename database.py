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
                (2, 'Check my email inbox', 1),
                (3, 'Search for tech-related internships', 0)
                ]
                cursor.executemany(
                    "INSERT INTO tasks (id, title, done) VALUES (?, ?, ?)", tasks
                )
            conn.commit()

        print(f"Successfully initialized {db_name}")
        return True
    except sqlite3.Error:
        print(f"problem intializing database: {db_name}")
        return False

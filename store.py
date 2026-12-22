"""练习进度存储（SQLite，标准库）"""
import os
import sqlite3
import threading


class Store:
    def __init__(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self._lock = threading.Lock()
        self._db = sqlite3.connect(path, check_same_thread=False)
        self._db.execute(
            """CREATE TABLE IF NOT EXISTS progress (
                user_id INTEGER NOT NULL,
                mode TEXT NOT NULL,
                total INTEGER NOT NULL DEFAULT 0,
                correct INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (user_id, mode)
            )"""
        )
        self._db.commit()

    def record(self, user_id, mode, ok):
        with self._lock:
            self._db.execute(
                """INSERT INTO progress (user_id, mode, total, correct)
                   VALUES (?, ?, 1, ?)
                   ON CONFLICT(user_id, mode) DO UPDATE SET
                     total = total + 1,
                     correct = correct + ?""",
                (user_id, mode, 1 if ok else 0, 1 if ok else 0),
            )
            self._db.commit()

    def stats(self, user_id):
        with self._lock:
            rows = self._db.execute(
                "SELECT mode, total, correct FROM progress WHERE user_id = ?",
                (user_id,),
            ).fetchall()
        return {mode: {"total": total, "correct": correct} for mode, total, correct in rows}

    def reset(self, user_id):
        with self._lock:
            self._db.execute("DELETE FROM progress WHERE user_id = ?", (user_id,))
            self._db.commit()

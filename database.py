import sqlite3


class Database:
    def __init__(self, db_path: str = "shopping.db"):
        self.conn = sqlite3.connect(db_path)
        self.conn.execute("PRAGMA journal_mode=WAL")
        self._create_table()

    def _create_table(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                qty INTEGER NOT NULL DEFAULT 1,
                category TEXT NOT NULL DEFAULT 'Другое',
                bought INTEGER NOT NULL DEFAULT 0
            )
        """)
        self.conn.commit()

    def add_item(self, name: str, qty: int, category: str) -> int:
        cur = self.conn.execute(
            "INSERT INTO items (name, qty, category, bought) VALUES (?, ?, ?, 0)",
            (name, qty, category),
        )
        self.conn.commit()
        return cur.lastrowid

    def delete_item(self, item_id: int):
        self.conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
        self.conn.commit()

    def toggle_bought(self, item_id: int):
        cur = self.conn.execute("SELECT bought FROM items WHERE id = ?", (item_id,))
        row = cur.fetchone()
        if row:
            new_bought = 0 if row[0] else 1
            self.conn.execute(
                "UPDATE items SET bought = ? WHERE id = ?", (new_bought, item_id)
            )
            self.conn.commit()

    def all_items(self) -> list:
        cur = self.conn.execute(
            "SELECT id, name, qty, category, bought FROM items ORDER BY bought ASC, id ASC"
        )
        return cur.fetchall()

    def close(self):
        self.conn.close()

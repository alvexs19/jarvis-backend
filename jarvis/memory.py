import sqlite3
from contextlib import closing
from pathlib import Path


class MemoryStore:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, timeout=5)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as connection:
            with connection:
                connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS memoria (
                        id INTEGER PRIMARY KEY,
                        chave TEXT,
                        valor TEXT
                    )
                    """
                )

    def save(self, key: str, value: str) -> None:
        with closing(self._connect()) as connection:
            with connection:
                updated = connection.execute(
                    "UPDATE memoria SET valor = ? WHERE chave = ?",
                    (value, key),
                )
                if updated.rowcount == 0:
                    connection.execute(
                        "INSERT INTO memoria (chave, valor) VALUES (?, ?)",
                        (key, value),
                    )

    def list_all(self) -> list[dict[str, str]]:
        with closing(self._connect()) as connection:
            rows = connection.execute(
                "SELECT chave, valor FROM memoria ORDER BY id"
            ).fetchall()
        return [{"key": row["chave"], "value": row["valor"]} for row in rows]

    def delete(self, key: str) -> bool:
        with closing(self._connect()) as connection:
            with connection:
                cursor = connection.execute(
                    "DELETE FROM memoria WHERE chave = ?",
                    (key,),
                )
        return cursor.rowcount > 0

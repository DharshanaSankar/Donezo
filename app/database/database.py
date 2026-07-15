"""
app/database/database.py
-------------------------
Generic SQLite database access layer.

Responsibilities of this file ONLY:
    - Manage the SQLite connection
    - Provide generic, reusable CRUD operations
    - Provide a table-creation helper

NOTE:
    This class is intentionally generic (table-agnostic).
    Domain-specific models (app/models/*.py) will use this class
    internally instead of talking to sqlite3 directly.
"""

import sqlite3
import logging
from pathlib import Path
from typing import Any, Iterable, Optional


logger = logging.getLogger(__name__)


class Database:
    """Handles SQLite connection lifecycle and generic CRUD operations."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self._connection: Optional[sqlite3.Connection] = None

    # ------------------------------------------------------------------
    # Connection management
    # ------------------------------------------------------------------
    def connect(self) -> None:
        """Open the database connection (creates the file if missing)."""
        if self._connection is not None:
            return

        self._connection = sqlite3.connect(str(self.db_path))
        self._connection.row_factory = sqlite3.Row
        self._connection.execute("PRAGMA foreign_keys = ON;")
        logger.info("Connected to database: %s", self.db_path)

    def close(self) -> None:
        """Close the database connection if open."""
        if self._connection is not None:
            self._connection.close()
            self._connection = None
            logger.info("Database connection closed.")

    def _get_connection(self) -> sqlite3.Connection:
        if self._connection is None:
            self.connect()
        return self._connection  # type: ignore[return-value]

    # ------------------------------------------------------------------
    # Schema helper
    # ------------------------------------------------------------------
    def create_table(self, table_name: str, columns_sql: str) -> None:
        """
        Create a table if it doesn't exist.

        Example:
            db.create_table(
                "tasks",
                "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "title TEXT NOT NULL, "
                "is_done INTEGER DEFAULT 0"
            )
        """
        conn = self._get_connection()
        query = f"CREATE TABLE IF NOT EXISTS {table_name} ({columns_sql});"
        conn.execute(query)
        conn.commit()
        logger.info("Ensured table exists: %s", table_name)

    # ------------------------------------------------------------------
    # CREATE
    # ------------------------------------------------------------------
    def insert(self, table_name: str, data: dict[str, Any]) -> int:
        """
        Insert a row into the given table.
        Returns the new row's id (lastrowid).
        """
        conn = self._get_connection()
        columns = ", ".join(data.keys())
        placeholders = ", ".join("?" for _ in data)
        values = tuple(data.values())

        query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders});"
        cursor = conn.execute(query, values)
        conn.commit()
        return cursor.lastrowid

    # ------------------------------------------------------------------
    # READ
    # ------------------------------------------------------------------
    def fetch_all(
        self,
        table_name: str,
        where: Optional[str] = None,
        params: Iterable[Any] = (),
    ) -> list[sqlite3.Row]:
        """Fetch all rows from a table, optionally filtered by a WHERE clause."""
        conn = self._get_connection()
        query = f"SELECT * FROM {table_name}"
        if where:
            query += f" WHERE {where}"
        cursor = conn.execute(query, tuple(params))
        return cursor.fetchall()

    def fetch_one(
        self,
        table_name: str,
        where: str,
        params: Iterable[Any] = (),
    ) -> Optional[sqlite3.Row]:
        """Fetch a single row matching a WHERE clause."""
        conn = self._get_connection()
        query = f"SELECT * FROM {table_name} WHERE {where} LIMIT 1"
        cursor = conn.execute(query, tuple(params))
        return cursor.fetchone()

    # ------------------------------------------------------------------
    # UPDATE
    # ------------------------------------------------------------------
    def update(
        self,
        table_name: str,
        data: dict[str, Any],
        where: str,
        params: Iterable[Any] = (),
    ) -> int:
        """
        Update rows matching a WHERE clause.
        Returns the number of affected rows.
        """
        conn = self._get_connection()
        set_clause = ", ".join(f"{col} = ?" for col in data.keys())
        query = f"UPDATE {table_name} SET {set_clause} WHERE {where};"
        values = tuple(data.values()) + tuple(params)

        cursor = conn.execute(query, values)
        conn.commit()
        return cursor.rowcount

    # ------------------------------------------------------------------
    # DELETE
    # ------------------------------------------------------------------
    def delete(
        self,
        table_name: str,
        where: str,
        params: Iterable[Any] = (),
    ) -> int:
        """
        Delete rows matching a WHERE clause.
        Returns the number of affected rows.
        """
        conn = self._get_connection()
        query = f"DELETE FROM {table_name} WHERE {where};"
        cursor = conn.execute(query, tuple(params))
        conn.commit()
        return cursor.rowcount
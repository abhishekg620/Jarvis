"""SQLite-backed accounts and guest-chat counters."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
import sqlite3

from werkzeug.security import check_password_hash, generate_password_hash


@dataclass(frozen=True)
class Account:
    """The safe account details stored in a browser session."""

    id: int
    email: str


class AccountStore:
    """Keep credentials hashed and enforce one guest counter per session ID."""

    def __init__(self, database_path: str) -> None:
        self.database_path = database_path

    def initialize(self) -> None:
        database_file = Path(self.database_path)
        database_file.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS accounts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS guest_usage (
                    guest_id TEXT PRIMARY KEY,
                    chat_count INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                """
            )

    def create_account(self, email: str, password: str) -> Account | None:
        normalized_email = self._normalize_email(email)
        now = self._now()

        try:
            with self._connect() as connection:
                cursor = connection.execute(
                    """
                    INSERT INTO accounts (email, password_hash, created_at)
                    VALUES (?, ?, ?)
                    """,
                    (normalized_email, generate_password_hash(password), now),
                )
        except sqlite3.IntegrityError:
            return None

        return Account(id=cursor.lastrowid, email=normalized_email)

    def authenticate(self, email: str, password: str) -> Account | None:
        normalized_email = self._normalize_email(email)
        with self._connect() as connection:
            row = connection.execute(
                "SELECT id, email, password_hash FROM accounts WHERE email = ?",
                (normalized_email,),
            ).fetchone()

        if row is None or not check_password_hash(row["password_hash"], password):
            return None

        return Account(id=row["id"], email=row["email"])

    def guest_chats_used(self, guest_id: str) -> int:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT chat_count FROM guest_usage WHERE guest_id = ?",
                (guest_id,),
            ).fetchone()

        return int(row["chat_count"]) if row is not None else 0

    def consume_guest_chat(self, guest_id: str, limit: int) -> tuple[bool, int]:
        """Atomically consume a guest chat and return (allowed, chats_used)."""
        now = self._now()
        connection = self._connect()
        try:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT chat_count FROM guest_usage WHERE guest_id = ?",
                (guest_id,),
            ).fetchone()
            chats_used = int(row["chat_count"]) if row is not None else 0

            if chats_used >= limit:
                connection.rollback()
                return False, chats_used

            chats_used += 1
            if row is None:
                connection.execute(
                    """
                    INSERT INTO guest_usage (guest_id, chat_count, created_at, updated_at)
                    VALUES (?, ?, ?, ?)
                    """,
                    (guest_id, chats_used, now, now),
                )
            else:
                connection.execute(
                    """
                    UPDATE guest_usage
                    SET chat_count = ?, updated_at = ?
                    WHERE guest_id = ?
                    """,
                    (chats_used, now, guest_id),
                )
            connection.commit()
            return True, chats_used
        finally:
            connection.close()

    @staticmethod
    def _normalize_email(email: str) -> str:
        return email.strip().casefold()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, isolation_level=None)
        connection.row_factory = sqlite3.Row
        return connection

    @staticmethod
    def _now() -> str:
        return datetime.now(timezone.utc).isoformat()

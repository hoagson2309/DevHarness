
import json

from datetime import datetime, timezone

from harness.core.state import AgentState


def utc_now():
    return datetime.now(timezone.utc).isoformat()


class SessionRepository:

    def __init__(self, database):
        self.database = database

    def save(self, state):

        with self.database.connect() as connection:

            connection.execute("""
                INSERT INTO sessions (
                    id,
                    task,
                    status,
                    state_json,
                    created_at,
                    updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?)

                ON CONFLICT(id) DO UPDATE SET
                    task = excluded.task,
                    status = excluded.status,
                    state_json = excluded.state_json,
                    updated_at = excluded.updated_at
            """, (
                state.session_id,
                state.task,
                state.status.value,
                json.dumps(state.to_dict()),
                state.created_at,
                utc_now(),
            ))

    def get(self, session_id):

        with self.database.connect() as connection:

            row = connection.execute("""
                SELECT state_json
                FROM sessions
                WHERE id = ?
            """, (session_id,)).fetchone()

        if row is None:
            return None

        return AgentState.from_dict(
            json.loads(row["state_json"])
        )

    def list(self, limit=20):

        with self.database.connect() as connection:

            rows = connection.execute("""
                SELECT
                    id,
                    task,
                    status,
                    created_at,
                    updated_at
                FROM sessions
                ORDER BY updated_at DESC
                LIMIT ?
            """, (limit,)).fetchall()

        return [dict(row) for row in rows]

    def delete(self, session_id):

        with self.database.connect() as connection:

            cursor = connection.execute("""
                DELETE FROM sessions
                WHERE id = ?
            """, (session_id,))

            return cursor.rowcount > 0

import sqlite3
import hashlib
import json
import os
from datetime import datetime
from pathlib import Path
from contextlib import closing
# Configuration de la base de donnees
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = Path(
    os.getenv("ALERT_DB_PATH", str(BASE_DIR / "alerts.db"))
)

DB_PATH.parent.mkdir(parents=True, exist_ok=True)


# Initialisation de la base
def init_db():
    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject TEXT NOT NULL,
                message TEXT NOT NULL,
                total_incidents INTEGER NOT NULL,
                status TEXT NOT NULL,
                date TEXT NOT NULL,
                state TEXT DEFAULT 'OPEN',
                fingerprint TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS alert_incidents (
                alert_id INTEGER NOT NULL,
                fingerprint TEXT NOT NULL,
                incident TEXT NOT NULL,
                PRIMARY KEY (alert_id, fingerprint),
                FOREIGN KEY (alert_id) REFERENCES alerts(id)
            )
        """)
        # Suivi de la lecture des logs
        conn.execute("""
            CREATE TABLE IF NOT EXISTS log_checkpoint (
                file_path TEXT PRIMARY KEY,
                last_offset INTEGER NOT NULL DEFAULT 0,
                updated_at TEXT
            )
        """)
        columns = [
            row[1] for row in
            conn.execute("PRAGMA table_info(alerts)")
        ]

        if "fingerprint" not in columns:
            conn.execute("""
                ALTER TABLE alerts
                ADD COLUMN fingerprint TEXT
            """)
        # Migration des colonnes temporelles
        for column in (
            "created_at",
            "acknowledged_at",
            "resolved_at"
        ):
            if column not in columns:
                conn.execute(
                    f"ALTER TABLE alerts ADD COLUMN {column} TEXT"
                )
        conn.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_open_fingerprint
            ON alerts(fingerprint)
            WHERE state = 'OPEN'
        """)
        # Migration pour la rotation des logs
        log_columns = [
            row[1] for row in
            conn.execute("PRAGMA table_info(log_checkpoint)")
        ]

        for column in ("file_inode", "file_device"):
            if column not in log_columns:
                conn.execute(
                    f"ALTER TABLE log_checkpoint ADD COLUMN {column} INTEGER"
                )
        conn.commit()
# Generation du fingerprint
def generate_fingerprint(incidents):

    normalized = sorted({
        " ".join(incident.lower().split())
        for incident in incidents
    })

    content = json.dumps(normalized, ensure_ascii=False)

    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()
def generate_incident_fingerprint(incident):
    normalized = " ".join(incident.lower().split())

    return hashlib.sha256(
        normalized.encode("utf-8")
    ).hexdigest()
# Verification preventive des doublons
def check_duplicate(incidents):
    init_db()

    if not incidents:
        return False

    fingerprint = generate_fingerprint(incidents)

    with closing(sqlite3.connect(DB_PATH)) as conn:
        existing = conn.execute("""
            SELECT id FROM alerts
            WHERE fingerprint = ?
            AND state IN ('OPEN', 'ACKNOWLEDGED', 'IN_PROGRESS')
        """, (fingerprint,)).fetchone()

        return existing is not None
# Enregistrement d'une alerte
def save_alert(subject, message, total_incidents,
               status, date, incidents=None):

    init_db()

    fingerprint = (
        generate_fingerprint(incidents)
        if incidents else None
    )
    print("DEBUG incidents :", incidents)
    print("DEBUG fingerprint :", fingerprint)
    with closing(sqlite3.connect(DB_PATH)) as conn:

        conn.execute("BEGIN IMMEDIATE")

        if fingerprint:
            existing = conn.execute("""
                SELECT id FROM alerts
                WHERE fingerprint = ?
                AND state IN ('OPEN', 'ACKNOWLEDGED', 'IN_PROGRESS')
            """, (fingerprint,)).fetchone()

            if existing:
                return existing[0]
        cursor = conn.execute("""
            INSERT INTO alerts (
                subject,
                message,
                total_incidents,
                status,
                date,
                state,
                fingerprint,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, 'OPEN', ?,
                    strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
        """, (
            subject,
            message,
            total_incidents,
            status,
            date,
            fingerprint
        ))

        alert_id = cursor.lastrowid

        if incidents:
            for incident in incidents:
                incident_fp = generate_incident_fingerprint(incident)

                conn.execute("""
                    INSERT INTO alert_incidents (
                        alert_id,
                        fingerprint,
                        incident
                    )
                    VALUES (?, ?, ?)
                    ON CONFLICT(alert_id, fingerprint) DO NOTHING
                """, (alert_id, incident_fp, incident))

        conn.commit()

        return alert_id


# Recuperation des alertes
def get_alerts():
    init_db()

    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT * FROM alerts
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]

def update_alert_state(alert_id, new_state):

    transitions = {
        "OPEN": ["ACKNOWLEDGED", "RESOLVED"],
        "ACKNOWLEDGED": ["IN_PROGRESS", "RESOLVED"],
        "IN_PROGRESS": ["RESOLVED"],
        "RESOLVED": []
    }

    with closing(sqlite3.connect(DB_PATH)) as conn:

        conn.execute("BEGIN IMMEDIATE")

        row = conn.execute(
            "SELECT state FROM alerts WHERE id = ?",
            (alert_id,)
        ).fetchone()

        if not row:
            return False

        current_state = row[0]

        if new_state not in transitions.get(current_state, []):
            return False

        cursor = conn.execute("""
            UPDATE alerts
            SET state = ?,
                acknowledged_at = CASE
                    WHEN ? = 'ACKNOWLEDGED'
                    THEN COALESCE(
                        acknowledged_at,
                        strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
                    )
                    ELSE acknowledged_at
                END,
                resolved_at = CASE
                    WHEN ? = 'RESOLVED'
                    THEN strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
                    ELSE resolved_at
                END
            WHERE id = ?
        """, (new_state, new_state, new_state, alert_id))

        conn.commit()

        return cursor.rowcount > 0


def resolve_alert(alert_id):
    return update_alert_state(alert_id, "RESOLVED")


# Initialisation manuelle
if __name__ == "__main__":
    init_db()
    print("SQLite database ready")
    print(f"Database: {DB_PATH}")

def get_incident_metrics():
    alerts = get_alerts()

    mtta_values = []
    mttr_values = []

    for alert in alerts:
        if not alert.get("created_at"):
            continue

        created = datetime.fromisoformat(
            alert["created_at"].replace("Z", "+00:00")
        )

        if alert.get("acknowledged_at"):
            acknowledged = datetime.fromisoformat(
                alert["acknowledged_at"].replace("Z", "+00:00")
            )

            duration = (acknowledged - created).total_seconds()
            if duration >= 0:
                mtta_values.append(duration)

        if alert.get("resolved_at"):
            resolved = datetime.fromisoformat(
                alert["resolved_at"].replace("Z", "+00:00")
            )

            duration = (resolved - created).total_seconds()
            if duration >= 0:
                mttr_values.append(duration)


    return {
        "mtta_seconds": round(
            sum(mtta_values) / len(mtta_values), 2
        ) if mtta_values else None,

        "mttr_seconds": round(
            sum(mttr_values) / len(mttr_values), 2
        ) if mttr_values else None,

        "acknowledged_count": len(mtta_values),
        "resolved_count": len(mttr_values)
    }
def get_log_checkpoint(file_path):
    init_db()

    with closing(sqlite3.connect(DB_PATH)) as conn:
        row = conn.execute(
            """
            SELECT last_offset, file_inode, file_device
            FROM log_checkpoint
            WHERE file_path = ?
            """,
            (str(file_path),)
        ).fetchone()

        return row if row else (0, None, None)
def save_log_checkpoint(file_path, last_offset,
                        file_inode=None, file_device=None):
    init_db()

    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.execute("""
            INSERT INTO log_checkpoint (
                file_path,
                last_offset,
                file_inode,
                file_device,
                updated_at
            )
            VALUES (?, ?, ?, ?, datetime('now'))
            ON CONFLICT(file_path) DO UPDATE SET
                last_offset = excluded.last_offset,
                file_inode = excluded.file_inode,
                file_device = excluded.file_device,
                updated_at = excluded.updated_at
        """, (
            str(file_path),
            last_offset,
            file_inode,
            file_device
        ))

        conn.commit()
def filter_new_incidents(incidents):
    init_db()

    new_incidents = []
    seen = set()

    with closing(sqlite3.connect(DB_PATH)) as conn:
        for incident in incidents:
            fingerprint = generate_incident_fingerprint(incident)

            if fingerprint in seen:
                continue

            seen.add(fingerprint)

            existing = conn.execute("""
                SELECT 1
                FROM alert_incidents ai
                JOIN alerts a ON a.id = ai.alert_id
                WHERE ai.fingerprint = ?
                AND a.state IN (
                    'OPEN',
                    'ACKNOWLEDGED',
                    'IN_PROGRESS'
                )
            """, (fingerprint,)).fetchone()

            if not existing:
                new_incidents.append(incident)

    return new_incidents        

import sqlite3
import os

#database dosyasının tam yolu
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "qa_runner.db")


#burda dosya açılır, oluşturulur. 
def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row #sorgu sonuclarını dict olarak erisileblr yapar
    return conn


def init_db() -> None:
    """tabla yoksa olustur"""
    with get_conn() as conn:
        # One row per pytest invocation (a "session")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS run_sessions (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                file_name   TEXT    NOT NULL,
                started_at  TEXT    NOT NULL,
                duration_s  REAL    NOT NULL DEFAULT 0,
                total       INTEGER NOT NULL DEFAULT 0,
                passed      INTEGER NOT NULL DEFAULT 0,
                failed      INTEGER NOT NULL DEFAULT 0,
                errors      INTEGER NOT NULL DEFAULT 0
            )
        """)
        # One row per individual test case inside a session
        conn.execute("""
            CREATE TABLE IF NOT EXISTS test_runs (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id  INTEGER NOT NULL REFERENCES run_sessions(id),
                test_name   TEXT    NOT NULL,
                node_id     TEXT    NOT NULL,
                tool        TEXT    NOT NULL DEFAULT 'pytest',
                status      TEXT    NOT NULL,
                duration_s  REAL    NOT NULL DEFAULT 0,
                log_output  TEXT    NOT NULL DEFAULT '',
                started_at  TEXT    NOT NULL
            )
        """)
        conn.commit()


# ── Sessions ──────────────────────────────────────────────────────────────────

#yeni bir session kaydeder, eklenen satirin id'sini doner
def insert_session(file_name: str, started_at: str, duration_s: float,
                   total: int, passed: int, failed: int, errors: int) -> int:
    with get_conn() as conn: #get_conn ile veritabanı baglantisi acilir with sayesinde de islem bitince baglanti otomatik olarak kapanır
        cur = conn.execute(
            """INSERT INTO run_sessions
               (file_name, started_at, duration_s, total, passed, failed, errors)
               VALUES (?,?,?,?,?,?,?)""", #her ? bir yer tutucudur.
            (file_name, started_at, duration_s, total, passed, failed, errors),
        )
        conn.commit() #insert islemini kalıcı olarak diske yazar
        return cur.lastrowid 
    #cur, cursor= sorgu sınıcı nesnesi, az once eklenen satırın otomatik atanan id'sini tutar. 


def fetch_sessions(limit: int = 50) -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM run_sessions ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(r) for r in rows]


# ── Individual test runs ──────────────────────────────────────────────────────

def insert_test_run(session_id: int, test_name: str, node_id: str,
                    tool: str, status: str, duration_s: float,
                    log_output: str, started_at: str) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            """INSERT INTO test_runs
               (session_id, test_name, node_id, tool, status, duration_s, log_output, started_at)
               VALUES (?,?,?,?,?,?,?,?)""",
            (session_id, test_name, node_id, tool, status,
             duration_s, log_output, started_at),
        )
        conn.commit()
        return cur.lastrowid


def fetch_runs(session_id: int | None = None,
               tool_filter: str = "All",
               status_filter: str = "All",
               limit: int = 200) -> list[dict]:
    clauses, params = [], []
    if session_id is not None:
        clauses.append("session_id = ?"); params.append(session_id)
    if tool_filter != "All":
        clauses.append("tool = ?"); params.append(tool_filter)
    if status_filter != "All":
        clauses.append("status = ?"); params.append(status_filter)
    where = ("WHERE " + " AND ".join(clauses)) if clauses else ""
    params.append(limit)
    with get_conn() as conn:
        rows = conn.execute(
            f"SELECT * FROM test_runs {where} ORDER BY id DESC LIMIT ?", params
        ).fetchall()
    return [dict(r) for r in rows]


def fetch_stats(tool_filter: str = "All") -> dict: #dinamik FILTRELEME sorgusu
    """Overall pass/fail/error counts across all runs."""
    params = []
    where = ""
    if tool_filter != "All":
        where = "WHERE tool = ?"
        params.append(tool_filter)
    with get_conn() as conn:
        rows = conn.execute(
            f"SELECT status, COUNT(*) AS cnt FROM test_runs {where} GROUP BY status",
            params,
        ).fetchall()
    counts = {r["status"]: r["cnt"] for r in rows}
    passed = counts.get("PASSED", 0)
    failed = counts.get("FAILED", 0)
    errors = counts.get("ERROR",  0)
    total  = passed + failed + errors
    rate   = round(passed / total * 100, 1) if total else 0.0
    return {"total": total, "passed": passed, "failed": failed,
            "errors": errors, "pass_rate": rate}


def fetch_tool_list() -> list[str]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT DISTINCT tool FROM test_runs ORDER BY tool"
        ).fetchall()
    return [r["tool"] for r in rows]


def clear_all() -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM test_runs")
        conn.execute("DELETE FROM run_sessions")
        conn.commit()

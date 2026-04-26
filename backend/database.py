import sqlite3
from datetime import datetime, timedelta
from backend.config import SQLITE_PATH, RETENTION_DAYS

def get_db():
    conn = sqlite3.connect(SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            metric_name TEXT,
            value REAL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS wait_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            event_name TEXT,
            total_waits INTEGER,
            time_waited_micro INTEGER
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS top_sql (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            sql_id TEXT,
            sql_text TEXT,
            elapsed_time INTEGER,
            cpu_time INTEGER,
            disk_reads INTEGER,
            executions INTEGER
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            sid INTEGER,
            serial INTEGER,
            username TEXT,
            status TEXT,
            sql_id TEXT,
            wait_event TEXT,
            wait_class TEXT,
            last_call_et INTEGER
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dict_objects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner TEXT,
            object_name TEXT,
            object_type TEXT,
            created TEXT,
            last_ddl_time TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dict_columns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner TEXT,
            table_name TEXT,
            column_name TEXT,
            data_type TEXT,
            nullable TEXT,
            comments TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS annotations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner TEXT,
            object_name TEXT,
            object_type TEXT,
            annotation TEXT,
            tags TEXT,
            created_at TEXT,
            updated_at TEXT
        )
    """)
    # 索引
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_metrics_time ON metrics(timestamp)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_wait_time ON wait_events(timestamp)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_sql_time ON top_sql(timestamp)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_sessions_time ON sessions(timestamp)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_dict_objects ON dict_objects(owner, object_name)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_dict_columns ON dict_columns(owner, table_name)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_annotations_obj ON annotations(owner, object_name)")
    conn.commit()
    conn.close()

def cleanup_old_data():
    """清理超过保留天数的数据"""
    conn = get_db()
    cursor = conn.cursor()
    threshold = (datetime.now() - timedelta(days=RETENTION_DAYS)).isoformat()
    cursor.execute("DELETE FROM metrics WHERE timestamp < ?", (threshold,))
    cursor.execute("DELETE FROM wait_events WHERE timestamp < ?", (threshold,))
    cursor.execute("DELETE FROM top_sql WHERE timestamp < ?", (threshold,))
    cursor.execute("DELETE FROM sessions WHERE timestamp < ?", (threshold,))
    conn.commit()
    conn.close()

# ------ 公共查询函数 ------
def get_recent_metrics(limit=1):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT timestamp, metric_name, value 
        FROM metrics 
        WHERE timestamp = (SELECT MAX(timestamp) FROM metrics)
    """)
    rows = cursor.fetchall()
    conn.close()
    result = {}
    # 映射前端期望的字段名
    mapping = {
        'Database CPU Time Ratio': 'cpu_ratio',
        'Database Wait Time Ratio': 'wait_ratio',
        'User Transaction Per Sec': 'tps',
        'SQL Service Response Time': 'response_time',
        'Current OS Load': 'load',
        'Physical Reads Per Sec': 'phys_reads',
        'Physical Writes Per Sec': 'phys_writes',
    }
    for row in rows:
        key = mapping.get(row["metric_name"], row["metric_name"])
        result[key] = row["value"]
    if rows:
        result["timestamp"] = rows[0]["timestamp"]
    return result

def get_metric_time_series(metric_name, minutes=10):
    conn = get_db()
    cursor = conn.cursor()
    since = (datetime.now() - timedelta(minutes=minutes)).isoformat()
    cursor.execute("""
        SELECT timestamp, value FROM metrics 
        WHERE metric_name = ? AND timestamp >= ?
        ORDER BY timestamp ASC
    """, (metric_name, since))
    rows = cursor.fetchall()
    conn.close()
    return [(row["timestamp"], row["value"]) for row in rows]

def get_wait_events_latest():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT event_name, SUM(time_waited_micro) as total_time
        FROM wait_events
        WHERE timestamp = (SELECT MAX(timestamp) FROM wait_events)
        GROUP BY event_name
        ORDER BY total_time DESC
        LIMIT 5
    """)
    rows = cursor.fetchall()
    conn.close()
    return [(row["event_name"], row["total_time"]) for row in rows]

def get_top_sql(limit=20):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT timestamp, sql_id, sql_text, elapsed_time, cpu_time, disk_reads, executions
        FROM top_sql
        WHERE timestamp = (SELECT MAX(timestamp) FROM top_sql)
        ORDER BY elapsed_time DESC
        LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_active_sessions():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT timestamp, sid, serial, username, status, sql_id, wait_event, wait_class, last_call_et
        FROM sessions
        WHERE timestamp = (SELECT MAX(timestamp) FROM sessions)
        ORDER BY last_call_et DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

# 数据字典相关
def search_objects(q):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT owner, object_name, object_type
        FROM dict_objects
        WHERE object_name LIKE ? OR owner LIKE ?
        ORDER BY owner, object_name
        LIMIT 50
    """, (f"%{q}%", f"%{q}%"))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_object_columns(owner, table_name):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT column_name, data_type, nullable, comments
        FROM dict_columns
        WHERE owner = ? AND table_name = ?
        ORDER BY column_id
    """, (owner, table_name))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_annotations(owner, object_name):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, annotation, tags, created_at, updated_at
        FROM annotations
        WHERE owner = ? AND object_name = ?
        ORDER BY updated_at DESC
    """, (owner, object_name))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def add_annotation(data):
    conn = get_db()
    cursor = conn.cursor()
    now = datetime.now().isoformat()
    cursor.execute("""
        INSERT INTO annotations (owner, object_name, object_type, annotation, tags, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (data["owner"], data["object_name"], data["object_type"], data["annotation"], data.get("tags",""), now, now))
    conn.commit()
    conn.close()

def update_annotation(annotation_id, data):
    conn = get_db()
    cursor = conn.cursor()
    now = datetime.now().isoformat()
    cursor.execute("""
        UPDATE annotations SET annotation=?, tags=?, updated_at=?
        WHERE id=?
    """, (data["annotation"], data.get("tags",""), now, annotation_id))
    conn.commit()
    conn.close()
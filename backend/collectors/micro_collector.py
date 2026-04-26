from datetime import datetime
from backend.utils.oracle_conn import get_connection, release_connection
from backend.database import get_db

def collect_micro():
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().isoformat()
    sql_data = []
    session_data = []
    try:
        # 1. TOP SQL（按 elapsed_time 降序前20）
        cursor.execute("""
            SELECT sql_id, sql_text, elapsed_time, cpu_time, disk_reads, executions
            FROM v$sqlstats
            ORDER BY elapsed_time DESC
            FETCH FIRST 20 ROWS ONLY
        """)
        for row in cursor.fetchall():
            sql_data.append((now, row[0], row[1], row[2], row[3], row[4], row[5]))

        # 2. 活动会话（状态为 ACTIVE 或 处于非空闲等待）
        cursor.execute("""
            SELECT sid, serial#, username, status, sql_id, wait_class, event, last_call_et
            FROM v$session
            WHERE username IS NOT NULL
              AND status = 'ACTIVE'
              AND wait_class != 'Idle'
        """)
        for row in cursor.fetchall():
            session_data.append((now, row[0], row[1], row[2], row[3], row[4], row[6], row[5], row[7]))
    finally:
        cursor.close()
        release_connection(conn)

    # 写入本地 SQLite
    db_conn = get_db()
    db_cursor = db_conn.cursor()
    db_cursor.executemany(
        "INSERT INTO top_sql (timestamp, sql_id, sql_text, elapsed_time, cpu_time, disk_reads, executions) VALUES (?, ?, ?, ?, ?, ?, ?)",
        sql_data
    )
    db_cursor.executemany(
        "INSERT INTO sessions (timestamp, sid, serial, username, status, sql_id, wait_event, wait_class, last_call_et) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        session_data
    )
    db_conn.commit()
    db_conn.close()
    print(f"[{now}] 微观指标采集完成，SQL={len(sql_data)}, 会话={len(session_data)}")
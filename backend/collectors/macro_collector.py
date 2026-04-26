from datetime import datetime
from backend.utils.oracle_conn import get_connection, release_connection
from backend.database import get_db

def collect_macro():
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().isoformat()
    metrics_data = []
    wait_data = []
    try:
        # 1. 宏观指标（最近1分钟平均值）
        cursor.execute("""
            SELECT metric_name, value 
            FROM v$sysmetric
            WHERE metric_name IN (
                'Database CPU Time Ratio',
                'Database Wait Time Ratio',
                'Current OS Load',
                'Physical Reads Per Sec',
                'Physical Writes Per Sec',
                'User Transaction Per Sec',
                'SQL Service Response Time'
            )
        """)
        for row in cursor.fetchall():
            metrics_data.append((now, row[0], row[1]))

        # 2. 等待事件（前10个非空闲等待）
        cursor.execute("""
            SELECT event, total_waits, time_waited_micro
            FROM v$system_event
            WHERE wait_class != 'Idle'
            ORDER BY time_waited_micro DESC
            FETCH FIRST 10 ROWS ONLY
        """)
        for row in cursor.fetchall():
            wait_data.append((now, row[0], row[1], row[2]))

    finally:
        cursor.close()
        release_connection(conn)

    # 写入本地 SQLite
    db_conn = get_db()
    db_cursor = db_conn.cursor()
    db_cursor.executemany(
        "INSERT INTO metrics (timestamp, metric_name, value) VALUES (?, ?, ?)",
        metrics_data
    )
    db_cursor.executemany(
        "INSERT INTO wait_events (timestamp, event_name, total_waits, time_waited_micro) VALUES (?, ?, ?, ?)",
        wait_data
    )
    db_conn.commit()
    db_conn.close()
    print(f"[{now}] 宏观指标采集完成，指标数={len(metrics_data)}, 等待事件数={len(wait_data)}")
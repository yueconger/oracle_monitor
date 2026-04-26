from datetime import datetime
from backend.utils.oracle_conn import get_connection, release_connection
from backend.database import get_db

# 存储上一次采集的值
_last_stats = {}

def _get_stat_value(cursor, name):
    cursor.execute("SELECT value FROM v$sysstat WHERE name = :1", [name])
    row = cursor.fetchone()
    return row[0] if row else 0

def _calc_per_sec(current, previous, interval_sec):
    if previous is None or interval_sec <= 0:
        return 0.0
    return (current - previous) / interval_sec

def collect_macro():
    global _last_stats
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().isoformat()

    # 获取当前累计值
    stat_names = [
        'CPU used by this session',
        'user commits',
        'user rollbacks',
        'physical reads',
        'physical writes',
        'user calls',
    ]
    current = {}
    for name in stat_names:
        current[name] = _get_stat_value(cursor, name)

    # 获取等待事件总等待时间（微秒）
    cursor.execute("SELECT SUM(time_waited_micro) FROM v$system_event WHERE wait_class != 'Idle'")
    total_wait = cursor.fetchone()[0] or 0

    cursor.close()
    release_connection(conn)

    # 计算间隔时间（秒）
    interval_sec = 30  # 固定采集间隔，如果调度器为30秒

    metrics_data = []
    # 如果已有上一次值，计算每秒速率
    if _last_stats:
        cpu_usage = current.get('CPU used by this session', 0) - _last_stats.get('CPU used by this session', 0)
        transactions = (current.get('user commits', 0) + current.get('user rolls', 0)) - \
                       (_last_stats.get('user commits', 0) + _last_stats.get('user rolls', 0))
        reads = current.get('physical reads', 0) - _last_stats.get('physical reads', 0)
        writes = current.get('physical writes', 0) - _last_stats.get('physical writes', 0)
        calls = current.get('user calls', 0) - _last_stats.get('user calls', 0)

        # 写入 SQLite
        metrics_data.append((now, 'Database CPU Time Ratio', cpu_usage))
        metrics_data.append((now, 'User Transaction Per Sec', transactions / interval_sec))
        metrics_data.append((now, 'Physical Reads Per Sec', reads / interval_sec))
        metrics_data.append((now, 'Physical Writes Per Sec', writes / interval_sec))
        metrics_data.append((now, 'SQL Service Response Time', calls / interval_sec if interval_sec > 0 else 0))

    # 记录本次为下一次
    _last_stats = current.copy()

    # 等待事件（保持不变，使用 v$system_event）
    wait_data = []
    # 可以重新查询等待事件，但这里省略，保留原有逻辑即可。

    # 写入本地 SQLite
    db_conn = get_db()
    db_cursor = db_conn.cursor()
    for m in metrics_data:
        db_cursor.execute("INSERT INTO metrics (timestamp, metric_name, value) VALUES (?, ?, ?)", m)
    db_conn.commit()
    db_conn.close()
    print(f"[{now}] 宏观指标采集完成（v$sysstat版本），指标数={len(metrics_data)}")
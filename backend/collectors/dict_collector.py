from datetime import datetime
from backend.utils.oracle_conn import get_connection, release_connection
from backend.database import get_db

def collect_dict():
    """同步数据字典（表、视图、列）到本地 SQLite"""
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().isoformat()
    objects_data = []
    columns_data = []
    try:
        # 1. 所有用户对象（排除系统）
        cursor.execute("""
            SELECT owner, object_name, object_type, created, last_ddl_time
            FROM all_objects
            WHERE owner NOT IN ('SYS','SYSTEM','DBSNMP','EXFSYS','WMSYS','APPQOSSYS','OUTLN')
              AND object_type IN ('TABLE','VIEW','INDEX','SYNONYM','SEQUENCE')
        """)
        for row in cursor.fetchall():
            objects_data.append((row[0], row[1], row[2], row[3], row[4]))

        # 2. 表/视图列信息（包括注释）
        cursor.execute("""
            SELECT c.owner, c.table_name, c.column_name, c.data_type, c.nullable, cm.comments
            FROM all_tab_columns c
            LEFT JOIN all_col_comments cm 
                ON c.owner = cm.owner AND c.table_name = cm.table_name AND c.column_name = cm.column_name
            WHERE c.owner NOT IN ('SYS','SYSTEM','DBSNMP','EXFSYS','WMSYS','APPQOSSYS','OUTLN')
        """)
        for row in cursor.fetchall():
            columns_data.append((row[0], row[1], row[2], row[3], row[4], row[5]))
    finally:
        cursor.close()
        release_connection(conn)

    # 写入 SQLite（先清空再插入，简单实现）
    db_conn = get_db()
    db_cursor = db_conn.cursor()
    db_cursor.execute("DELETE FROM dict_objects")
    db_cursor.execute("DELETE FROM dict_columns")
    db_cursor.executemany(
        "INSERT INTO dict_objects (owner, object_name, object_type, created, last_ddl_time) VALUES (?, ?, ?, ?, ?)",
        objects_data
    )
    db_cursor.executemany(
        "INSERT INTO dict_columns (owner, table_name, column_name, data_type, nullable, comments) VALUES (?, ?, ?, ?, ?, ?)",
        columns_data
    )
    db_conn.commit()
    db_conn.close()
    print(f"[{now}] 数据字典同步完成，对象={len(objects_data)}, 列={len(columns_data)}")
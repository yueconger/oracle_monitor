

import oracledb
conn = oracledb.connect(user='monitor', password='monitor_password', dsn='localhost:1521/orcl')
cursor = conn.cursor()
cursor.execute("""
SELECT metric_name, value 
    FROM v$sysmetric 
    WHERE metric_name IN (
        'Database CPU Time Ratio',
        'Database Wait Time Ratio',
        'Physical Reads Per Sec',
        'Physical Writes Per Sec',
        'User Transaction Per Sec',
        'SQL Service Response Time',
        'Current OS Load'
    )"""
    )
rows = cursor.fetchall()
print(f'返回行数: {len(rows)}')
for r in rows:
    print(r)
cursor.close()
conn.close()

from collectors.dict_collector import collect_dict
collect_dict()
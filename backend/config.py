# -*- coding: utf-8 -*-
import os

# Oracle 监控用户连接信息
ORACLE_USER = "monitor"
ORACLE_PASSWORD = "your_password"
ORACLE_DSN = "192.168.1.100:1521/ORCLPDB1"  # host:port/service_name

# 本地 SQLite 数据库路径（存储采集数据和标注）
SQLITE_PATH = "./monitor_data.db"

# 采集间隔（秒）
COLLECT_INTERVAL = 30

# 数据保留天数（自动清理旧数据）
RETENTION_DAYS = 21
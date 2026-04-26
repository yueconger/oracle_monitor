# -*- coding: utf-8 -*-
import os

# Oracle 监控用户连接信息
ORACLE_USER = "monitor"
ORACLE_PASSWORD = "monitor_password"
ORACLE_DSN = "localhost:1521/orcl"  # host:port/service_name

# 本地 SQLite 数据库路径（存储采集数据和标注）
# 使用绝对路径，确保无论从哪个目录启动，数据库都在 backend 目录下
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SQLITE_PATH = os.path.join(BASE_DIR, "monitor_data.db")

# 采集间隔（秒）
COLLECT_INTERVAL = 30

# 数据保留天数（自动清理旧数据）
RETENTION_DAYS = 21
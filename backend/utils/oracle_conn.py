import oracledb
from backend.config import ORACLE_USER, ORACLE_PASSWORD, ORACLE_DSN

pool = oracledb.create_pool(
    user=ORACLE_USER,
    password=ORACLE_PASSWORD,
    dsn=ORACLE_DSN,
    min=1,
    max=10,
    increment=1,
    timeout=30,
)

def get_connection() -> oracledb.Connection:
    """获取一个数据库连接"""
    return pool.acquire()

def release_connection(conn: oracledb.Connection):
    """释放连接回池"""
    pool.release(conn)
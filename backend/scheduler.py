from apscheduler.schedulers.asyncio import AsyncIOScheduler
from backend.collectors.macro_collector import collect_macro
from backend.collectors.micro_collector import collect_micro
from backend.collectors.dict_collector import collect_dict
from backend.database import cleanup_old_data
from backend.config import COLLECT_INTERVAL

scheduler = AsyncIOScheduler()

def start_scheduler():
    # 每30秒采集一次宏观+微观
    scheduler.add_job(collect_macro, 'interval', seconds=COLLECT_INTERVAL, id='macro')
    scheduler.add_job(collect_micro, 'interval', seconds=COLLECT_INTERVAL, id='micro')
    # 数据字典每天同步一次（每小时一次以确保更新，也可根据需要调整）
    scheduler.add_job(collect_dict, 'interval', hours=1, id='dict_sync')
    # 每天凌晨清理旧数据
    scheduler.add_job(cleanup_old_data, 'cron', hour=2, id='cleanup')
    scheduler.start()
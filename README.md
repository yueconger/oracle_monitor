# 一、Oracle 性能监控的核心分析维度

性能的本质是 “在资源约束下，系统响应请求的速度与吞吐量”。因此重点应围绕 响应时间、吞吐量、资源利用率、瓶颈识别 四个方向展开。Oracle 提供了丰富的动态性能视图（V$ 开头）和历史视图（DBA_HIST_*）来支撑这些分析。

# 二、宏观指标：把握数据库整体健康状态

宏观指标用于快速判断数据库是“忙”还是“病”，是否需要深入调查。

| 指标/类别 | 具体指标 | 来源视图 | 含义与用途 |
|-----------|----------|----------|------------|
| **负载** | DB Time（数据库时间） | `V$SYSMETRIC` | 数据库花费在处理用户请求上的总时间，反映整体负载 |
| | Active Sessions（活跃会话数） | `V$SESSION` 按状态统计 | 当前正在执行 SQL 或等待非空闲事件的会话数 |
| | Executions per sec / Transactions per sec | `V$SYSMETRIC` | 吞吐量指标，突然下降可能意味着阻塞或资源瓶颈 |
| **等待事件** | Top 5 Wait Events（按等待时间排序） | `V$SYSTEM_EVENT` | 最能暴露瓶颈的宏观入口，如 `log file sync` 表示重做日志写慢 |
| | Wait Class（等待类别）分布 | `V$SYSTEM_EVENT` + `V$EVENT_NAME` | 将等待事件归类（User I/O、System I/O、Concurrency 等），定位问题大类 |
| **命中率** | Buffer Cache Hit Ratio | `V$SYSMETRIC` / `V$SGASTAT` | 逻辑读命中缓存的百分比，过高可能表示共享池或 SQL 问题，过低可能需增加 buffer cache |
| | Library Cache Hit Ratio | `V$LIBRARYCACHE` | 软解析 vs 硬解析，比值过低表示应用未使用绑定变量 |
| | Redo Log Space Wait Ratio | `V$SYSTEM_EVENT` | 等待日志切换或写入的百分比，影响数据变更性能 |
| **资源使用** | CPU Usage % (DB time / elapsed time) | 计算 `V$SYSMETRIC` 中的 CPU 使用量 | 是否 CPU 绑定 |
| | Physical Reads / Physical Writes per sec | `V$SYSMETRIC` | I/O 吞吐量，对比存储极限 |
| | Temp Space Usage | `V$TEMPSEG_USAGE` / `DBA_TEMP_FREE_SPACE` | 临时表空间膨胀可能导致 SQL 应排序 |
| **整体响应** | Average Active Sessions (AAS) | `V$METRIC` 中或通过时间段计算 | 类似 Oracle EM 中的“平均活跃会话”曲线，基线偏差即异常 |

 建议采集频率：每 10~30 秒采集一次宏观指标，形成时间序列，便于告警和趋势分析。

# 三、微观指标：定位具体问题与对象

在宏观层面发现问题后，微观指标用于“钻取”到某一时刻的根因。

## 1. 会话级（Session Level）
| 指标 | 来源 | 用途 |
|------|------|------|
| 当前活动 SQL（SQL_ID & SQL_TEXT） | `V$SESSION` + `V$SQL` | 定位造成负载的 SQL |
| 会话等待事件 & 等待时间 | `V$SESSION_WAIT` | 某个会话具体在等什么 |
| 阻塞者 & 被阻塞者 | `V$LOCK`, `V$SESSION_BLOCKERS` | 死锁或行锁阻塞链 |
| 正在执行的对象（表名、索引） | `V$SESSION` 中的 `ROW_WAIT_OBJ#` / `ROW_WAIT_FILE#` | 定位被锁定的对象 |
| 会话剩余运行时间 / 逻辑读/物理读 | `V$SQL_MONITOR`（需启用监控） | 长查询实时进度 |

## 2. SQL 级（SQL Tuning）
| 指标 | 来源 | 用途 |
|------|------|------|
| Elapsed Time（总耗时） | `V$SQLSTATS` 或 `V$SQL` | 最耗时的 SQL |
| CPU Time / IO Waits / Application Waits | `V$SQLSTATS` 分解 | 判断是计算慢还是 IO 慢 |
| 执行次数 | `V$SQLSTATS` | 高频低效 SQL |
| 磁盘读取量（Disk Reads/Physical Reads） | `V$SQLSTATS` | 缺少索引或全表扫描 |
| 解析次数 | `V$SQL` 中的 `PARSE_CALLS` | 未使用绑定变量 |
| 绑定变量值（历史） | `V$SQL_BIND_CAPTURE` | 重现问题场景 |

## 3. 对象级（Object Level）
| 指标 | 来源 | 用途 |
|------|------|------|
| 段空间使用率（段大小、已用空间、碎片） | `DBA_SEGMENTS`, `DBA_TABLES` | 发现表或索引膨胀 |
| 数据文件 I/O（每秒读/写次数、延迟） | `V$FILESTAT` / `DBA_HIST_FILESTATXS` | 定位热点文件 |
| 索引使用统计（唯一扫描、范围扫描等） | `V$SEGMENT_STATISTICS` | 索引是否被有效利用 |
| Table / Index 碎片（如 `DBA_INDEXES` 中的 `BLEVEL`，`DBA_TABLES` 的 `CHAIN_CNT`） | 数据字典 | 判断是否需要重建 |

## 4. 系统级（SGA / PGA / Redo）
- SGA：各池大小（V$SGAINFO），共享池库缓存命中率。
- PGA：排序区溢出到临时表空间的比率（V$PGASTAT 中的 workarea_executions_on_disk）。
- Redo：redo 生成速率、redo 日志切换频率、redo log file sync 等待。


# 四、纯python技术栈
```angular2html
+-------------------+        +-------------+       +---------------+ 
|  Oracle 数据库     | <----> | Python 采集器| ----> | 本地存储       |
|  (V$ / DBA_* )    |        | (APScheduler|       | (SQLite/PG)   |
+-------------------+        |  + oracledb)|       +-------+-------+
                              +-------------+               |
                                                            v
+-------------------+        +----------------------+
| 前端 Web (Vue.js) | <----> | Python 后端 (Flask)  |
| 图表 (ECharts)    |        | REST API             |
| 标注界面           |        | + SQL/时间序列查询    |
+-------------------+        +----------------------+
```

- 后端：Flask 或 FastAPI，提供数据查询、标注增删改接口。
- 前端：Vue3 + Element Plus + ECharts，展示宏观仪表盘（折线图显示活跃会话、等待类别）和微观列表（Top SQL、会话快照）。
- 告警：Python 内判断阈值（如等待时间超过 2 秒），通过邮件或者飞书 Webhook（如果内网有）推送。

----

# 项目目录结构
```angular2html
oracle_monitor/
├── backend/
│   ├── main.py                 # FastAPI 入口
│   ├── config.py               # 配置文件
│   ├── database.py             # 本地 SQLite 存储
│   ├── scheduler.py            # 定时采集任务
│   ├── utils/
│   │   └── oracle_conn.py      # Oracle 连接池
│   ├── collectors/
│   │   ├── macro_collector.py  # 宏观指标采集
│   │   ├── micro_collector.py  # 微观指标采集 (SQL & 会话)
│   │   └── dict_collector.py   # 数据字典同步
│   ├── routers/
│   │   ├── dashboard.py        # 仪表盘 API
│   │   ├── sql_analysis.py     # SQL 分析 API
│   │   ├── sessions.py         # 会话 API
│   │   └── data_dict.py        # 数据字典与标注 API
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── main.js
│   │   ├── App.vue
│   │   ├── router/index.js
│   │   ├── api/index.js        # axios 封装
│   │   ├── views/
│   │   │   ├── Dashboard.vue
│   │   │   ├── SQLList.vue
│   │   │   ├── SessionList.vue
│   │   │   └── DataDict.vue
│   │   └── components/         # (可选) 公共组件
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
└── README.md
```
-------

# 前端启动
```angular2html
cd frontend
npm install
npm run dev
```

# 后端启动
```angular2html
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8008
```

![img.png](img.png)

![img_1.png](img_1.png)

![img_2.png](img_2.png)

![img_3.png](img_3.png)

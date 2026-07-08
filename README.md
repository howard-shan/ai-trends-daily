# AI 真实需求趋势日报

一个轻量 Python agent，用于每天生成中文《AI 真实需求趋势日报》。第一版从 Hacker News、GitHub、Reddit 和 RSS 源抓取公开内容，识别真实需求信号，聚类成趋势，保存到 SQLite，生成 Markdown 报告，并通过 Gmail SMTP 发送邮件。

## 已实现范围

- 中文 Markdown 日报
- Hacker News / GitHub / Reddit / RSS 数据源
- OpenAI 摘要生成，缺少 `OPENAI_API_KEY` 时可降级生成基础报告
- SQLite 历史记录
- Gmail SMTP 邮件发送
- CLI 手动运行
- cron / systemd timer 定时运行说明
- 最小单元测试

## 目录结构

```text
src/ai_trends_daily/
  collectors/     数据源采集
  llm/            OpenAI 调用和 prompt
  pipeline/       清洗、去重、信号识别、聚类、评分
  storage/        SQLite 初始化和仓储
  report/         Markdown 报告生成
  notifier/       邮件发送
  scheduler/      每日任务编排
  cli.py          命令入口
tests/            最小测试
```

## 本地开发（mac + Codex）

推荐使用 `uv`：

```bash
uv venv
uv pip install -e ".[dev]"
uv run ai-trends-daily init-db
uv run ai-trends-daily run --no-email
uv run pytest
```

如果不用 `uv`：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
ai-trends-daily init-db
ai-trends-daily run --no-email
python -m pytest
```

当前项目没有强制运行依赖；采集、SQLite、邮件和 OpenAI 调用都使用 Python 标准库实现。

## 环境变量

复制示例文件后按需填写：

```bash
cp .env.example .env
```

不要提交真实 `.env`。生产环境建议使用 shell、systemd `EnvironmentFile` 或部署平台的环境变量管理。

关键配置：

```text
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini
OPENAI_BASE_URL=https://api.openai.com/v1

GITHUB_TOKEN=

REDDIT_CLIENT_ID=
REDDIT_CLIENT_SECRET=
REDDIT_USER_AGENT=ai-trends-daily/0.1

SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=
SMTP_PASSWORD=
EMAIL_FROM=
EMAIL_TO=shanwenhao668@gmail.com

SQLITE_PATH=data/trends.sqlite3
REPORT_OUTPUT_DIR=reports
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
TIMEZONE=Asia/Shanghai
DAILY_RUN_TIME=08:00
MAX_ITEMS_PER_SOURCE=30
LOOKBACK_HOURS=24
RSS_FEEDS=
```

Gmail 发送邮件通常需要 App Password，不建议使用普通 Gmail 密码。

## Reddit 凭据

第一版即使没有 Reddit API 凭据，也会尝试使用 Reddit 公开 JSON 端点。该方式可能被限流或失败；失败时会写入日志，并继续处理其他数据源。

## 手动运行

初始化数据库：

```bash
ai-trends-daily init-db
```

生成报告但不发送邮件：

```bash
ai-trends-daily run --no-email
```

生成报告并发送邮件：

```bash
ai-trends-daily run
```

输出文件默认在：

```text
reports/ai-trends-daily-YYYY-MM-DD.md
```

SQLite 默认在：

```text
data/trends.sqlite3
```

## Linux 部署

建议目录：

```text
/opt/ai-trends-daily/
  app/       GitHub clone 的代码
  data/      SQLite 数据库
  reports/   Markdown 日报
  logs/      日志
  .env       仅 Linux 本机保存，不提交
```

示例：

```bash
cd /opt/ai-trends-daily
git clone <your-repo-url> app
cd app
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
ai-trends-daily init-db
```

## cron 定时任务

每天 `Asia/Shanghai` 早上 8 点运行。请确认 Linux 机器时区，或在 crontab 中显式设置：

```cron
TZ=Asia/Shanghai
0 8 * * * cd /opt/ai-trends-daily/app && . .venv/bin/activate && set -a && . /opt/ai-trends-daily/.env && set +a && ai-trends-daily run
```

## systemd timer（推荐）

`/etc/systemd/system/ai-trends-daily.service`：

```ini
[Unit]
Description=AI real-demand trends daily report

[Service]
Type=oneshot
WorkingDirectory=/opt/ai-trends-daily/app
EnvironmentFile=/opt/ai-trends-daily/.env
ExecStart=/opt/ai-trends-daily/app/.venv/bin/ai-trends-daily run
```

`/etc/systemd/system/ai-trends-daily.timer`：

```ini
[Unit]
Description=Run AI trends daily report at 08:00 Asia/Shanghai

[Timer]
OnCalendar=*-*-* 08:00:00
Persistent=true
Unit=ai-trends-daily.service

[Install]
WantedBy=timers.target
```

启用：

```bash
sudo timedatectl set-timezone Asia/Shanghai
sudo systemctl daemon-reload
sudo systemctl enable --now ai-trends-daily.timer
sudo systemctl list-timers ai-trends-daily.timer
```

## 测试

使用 `pytest`：

```bash
python -m pytest
```

没有安装 `pytest` 时，也可以用标准库测试：

```bash
PYTHONPATH=src python -m unittest discover -s tests
```

## GitHub 管理

建议提交：

- `src/`
- `tests/`
- `README.md`
- `pyproject.toml`
- `.env.example`
- `.gitignore`

不要提交：

- `.env`
- `data/`
- `logs/`
- `reports/`
- `.venv/`

## 当前风险

- Reddit 公开端点不稳定，生产建议后续补正式 API OAuth。
- RSS 源质量会影响趋势质量，需要根据实际报告持续调优。
- 第一版聚类是轻量启发式方法，适合发现候选趋势，不适合直接替代人工判断。
- OpenAI 和 Gmail 均依赖外部网络，失败时会保留本地报告和数据库记录。
- SQLite 适合单机每日任务，后续多进程或多人使用时再考虑迁移数据库。


# 📡 财经舆情监控分析

定时爬取东方财富、同花顺、雪球等财经网站的重大新闻，AI自动分析利多/利空行业与个股，生成舆情分析报告并发送飞书通知。支持自定义关键词监控。

## ✨ 功能特性

- 📰 **多源新闻** — 东方财富、同花顺、雪球多平台实时抓取
- 🤖 **AI情感判断** — 利好 / 利空 / 中性自动分类
- 🏭 **行业影响矩阵** — 利好行业 / 利空行业一目了然
- 📈 **个股机会提示** — 相关概念股智能推荐
- 💬 **社区情绪汇总** — 雪球/股吧热门讨论热度
- 📱 **飞书推送** — 卡片消息，分区块展示重大新闻/行业影响/投资机会
- ⏰ **定时监控** — 可配置检查间隔，默认每3小时

## 📖 报告示例

```
📡 3月30日财经舆情日报

🔥 今日重大新闻 Top5
1. 华为发布新一代AI芯片 → [利好] 半导体/AI算力
2. 美联储加息预期升温 → [利空] 全球股市
...

🏭 行业影响矩阵
| 行业 | 情绪 | 相关个股 |
|------|------|---------|
| 半导体 | 利好 | 北方华创、中芯国际 |
| 新能源车 | 中性 | 比亚迪、宁德时代 |
...

📈 投资机会提示
- AI算力：华为产业链概念股
- 半导体：国产替代加速
```

## ⚙️ 配置

### 环境变量

| 变量 | 必填 | 说明 |
|------|------|------|
| `FEISHU_APP_ID` | ✅ | 飞书应用 App ID |
| `FEISHU_APP_SECRET` | ✅ | 飞书应用 Secret |
| `FEISHU_CHAT_ID` | ✅ | 飞书群/用户 ID |
| `SENTIMENT_KEYWORDS` | 否 | 重点关注关键词（如：华为,AI,芯片）|
| `NEWS_SOURCES` | 否 | 新闻源（eastmoney,tonghuashun,xueqiu）|
| `CHECK_INTERVAL` | 否 | 检查间隔（小时），默认3 |

### 飞书应用权限

- `im:message:send_as_bot` — 发送消息

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install requests beautifulsoup4 pandas feedparser
```

### 2. 配置飞书机器人

参考 [飞书开放平台文档](https://open.feishu.cn/) 创建应用并获取 App ID / Secret

### 3. 运行

```bash
cd scripts
export FEISHU_APP_ID=cli_xxx
export FEISHU_APP_SECRET=xxx
export FEISHU_CHAT_ID=oc_xxx
export SENTIMENT_KEYWORDS=华为,AI,芯片
python3 sentiment_monitor.py
```

### 4. 定时任务（crontab）

```bash
0 */3 * * * /path/to/run.sh
```

## 📁 目录结构

```
ffagen-sentiment-monitor/
├── SKILL.md                # OpenClaw Skill 定义
├── README.md               # 本文件
├── scripts/
│   ├── sentiment_monitor.py   # 主脚本：爬取+分析+推送
│   ├── news_fetcher.py        # 多源新闻抓取器
│   ├── sentiment_analyzer.py   # 情感分析模块
│   ├── feishu_client.py       # 飞书发消息客户端
│   ├── config.py              # 配置读取
│   └── run.sh                 # 一键运行脚本
```

## 🔧 数据来源

| 网站 | 说明 |
|------|------|
| 东方财富 | 实时财经资讯 |
| 同花顺 | 个股新闻 |
| 雪球 | 社区讨论热度 |
| RSS订阅 | 宏观/行业新闻 |

## 📌 依赖

- Python 3.8+
- requests
- beautifulsoup4
- pandas
- feedparser

## ⚠️ 免责声明

- 数据来源于公开网络接口，不保证完整性、准确性和及时性
- 本工具仅供参考学习，不构成任何投资建议
- 投资者据此操作，风险自担

## 📄 开源协议

MIT License

## 🙏 致谢

本项目为个人学习研究用途，基于开源社区精神开发

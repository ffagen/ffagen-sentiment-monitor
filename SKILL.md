---
id: xiao-zhua/ffagen-sentiment-monitor
owner_id: xiao-zhua
name: 舆情监控分析
description: 定时爬取东方财富、同花顺、雪球等财经网站的重大新闻，AI分析利空/利好行业与个股，生成舆情分析报告并发送飞书通知。支持自定义关键词监控。
version: 1.0.0
icon: "\U0001F4E2"
author: investor
metadata:
  clawdbot:
    emoji: "\U0001F4E2"
    requires:
      bins:
        - python3
        - curl
      env:
        - FEISHU_APP_ID
        - FEISHU_APP_SECRET
        - FEISHU_CHAT_ID
        - SENTIMENT_KEYWORDS
    primaryEnv: FEISHU_APP_ID
    install:
      - id: python-deps
        kind: pip
        packages:
          - requests
          - beautifulsoup4
          - pandas
          - feedparser
        label: Install Python dependencies
---

# 📡 舆情监控分析

定时爬取各大财经网站最新新闻，AI自动分析利多/利空行业与个股，生成深度舆情报告推送到飞书。

## ⚙️ 配置

### 环境变量

| 变量 | 必填 | 说明 | 示例 |
|------|------|------|------|
| `FEISHU_APP_ID` | ✅ | 飞书应用 App ID | cli_xxx |
| `FEISHU_APP_SECRET` | ✅ | 飞书应用 Secret | xxx |
| `FEISHU_CHAT_ID` | ✅ | 飞书群/用户 ID | oc_xxx |
| `SENTIMENT_KEYWORDS` | 否 | 重点关注关键词 | 华为,AI,芯片 |
| `NEWS_SOURCES` | 否 | 新闻源列表（逗号分隔） | eastmoney,tonghuashun,xueqiu |
| `CHECK_INTERVAL` | 否 | 检查间隔（小时） | 3（默认3） |

### 飞书应用权限

- `im:message:send_as_bot` — 发送消息

## 🚀 使用方式

```
"帮我分析一下今天的财经舆情"
"运行舆情监控"
"生成今天的新闻汇总"
```

## 📋 功能说明

### 1. 数据来源
- **东方财富财经新闻**：实时财经资讯
- **同花顺**：个股新闻
- **雪球**：社区讨论热度
- **RSS订阅源**：宏观/行业新闻

### 2. 分析维度
- 📰 **重大新闻筛选**：浏览量、评论数加权排序
- 🤖 **AI情感判断**：利好 / 利空 / 中性
- 🏭 **行业影响**：利好行业 / 利空行业
- 📈 **个股机会**：相关概念股提示
- 💬 **社区情绪**：雪球/股吧热门讨论汇总

### 3. 输出内容
- 🔥 今日重大新闻 Top5
- 📊 各新闻深度分析（30-50字简评）
- 🏭 行业影响矩阵
- 📈 投资机会提示
- ⏰ 重要事件预告（如华为发布会等）

### 4. 报告格式
发送飞书卡片消息：
- 标题：📡 X月X日财经舆情日报
- 分区块：重大新闻 / 行业影响 / 投资机会 / 事件提醒
- 每个新闻块：标题 + 来源 + 简评 + 利好/利空标签

## 📁 脚本结构

```
scripts/
├── sentiment_monitor.py    # 主脚本：爬取+分析+推送
├── news_fetcher.py         # 多源新闻抓取器
├── sentiment_analyzer.py   # 情感分析模块
├── feishu_client.py        # 飞书发消息客户端
├── config.py               # 配置读取
└── run.sh                  # 一键运行脚本
```

## 🔧 本地调试

```bash
cd ~/.openclaw/skills/investor__sentiment-monitor/scripts
python3 sentiment_monitor.py

# 或设置定时任务
0 */3 * * * /path/to/run.sh
```

## 📌 依赖

- Python 3.8+
- requests
- beautifulsoup4
- pandas
- feedparser

---
id: xiao-zhua/sentiment-monitor
owner_id: xiao-zhua
name: 舆情监控分析
description: 定时爬取东方财富、同花顺、雪球等财经网站的重大新闻，AI分析利空/利好行业与个股，生成舆情分析报告并发送飞书通知。支持自定义关键词监控。
version: 1.0.0
icon: "📰"
author: ffagen
metadata:
  clawdbot:
    emoji: "📰"
    requires:
      bins:
        - python3
        - curl
      env:
        - FEISHU_APP_ID
        - FEISHU_APP_SECRET
        - FEISHU_CHAT_ID
        - OUT_DIR
        - SENTIMENT_KEYWORDS
    primaryEnv: FEISHU_APP_ID
    install:
      - id: python-deps
        kind: pip
        packages:
          - requests
          - beautifulsoup4
        label: Install Python dependencies
---

# 📡 舆情监控分析

定时爬取各大财经网站最新新闻，AI自动分析利多/利空行业与个股，生成深度舆情报告推送到飞书。

## ⚠️ 免责声明

**本工具仅供个人学习与信息参考，不构成任何投资建议。**

- 本工具数据来源于公开网络爬取，不保证数据完整性、准确性和及时性
- AI情感分析基于关键词规则判断，**不能替代专业投资判断**
- 市场新闻与实际行情走势可能存在背离，**投资风险自担**
- 本项目基于开源社区精神开发，作者不对任何因使用本工具造成的直接或间接损失负责
- 如有侵权，请联系删除

## 环境变量

| 变量 | 必填 | 说明 | 示例 |
|------|------|------|------|
| `FEISHU_APP_ID` | ✅ | 飞书应用 App ID | cli_xxx |
| `FEISHU_APP_SECRET` | ✅ | 飞书应用 Secret | xxx |
| `FEISHU_CHAT_ID` | ✅ | 飞书群/用户 ID | oc_xxx |
| `OUT_DIR` | 否 | 报告输出目录 | ~/Documents/财经信息 |
| `SENTIMENT_KEYWORDS` | 否 | 重点关注关键词 | 华为,AI,芯片 |

### 飞书应用权限

- `im:message:send_as_bot` — 发送消息

## 使用方式

```bash
# 设置环境变量
export FEISHU_APP_ID="cli_xxx"
export FEISHU_APP_SECRET="xxx"
export FEISHU_CHAT_ID="oc_xxx"

# 运行
python3 ~/.openclaw/skills/ffagen__sentiment-monitor/scripts/sentiment_monitor.py

# 定时任务示例（crontab）
0 */3 * * * /usr/bin/python3 ~/.openclaw/skills/ffagen__sentiment-monitor/scripts/sentiment_monitor.py
```

## 功能说明

### 数据来源
- **同花顺财经快讯**：实时财经资讯

### 分析维度
- 📰 **重大新闻筛选**：浏览量、评论数加权排序
- 🤖 **AI情感判断**：利好 / 利空 / 中性（基于关键词规则）
- 🏭 **行业影响**：利好行业 / 利空行业
- 💡 **投资提示**：自动生成参考建议

## 文件结构

```
ffagen__sentiment-monitor/
├── SKILL.md                    # 本文件
└── scripts/
    └── sentiment_monitor.py    # 主脚本
```

## 依赖

- Python 3.8+
- requests
- beautifulsoup4

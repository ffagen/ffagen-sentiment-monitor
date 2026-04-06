# 📰 Sentiment Monitor - 舆情监控分析

> 爬取财经新闻 | AI 情感分析 | 飞书推送

## ⚠️ Disclaimer / 免责声明

**本工具仅供个人学习与信息参考，不构成任何投资建议。**

**This tool is for educational and informational purposes only. It does not constitute any investment advice.**

- 数据来源于公开网络爬取，不保证准确性 | Data sourced from public web scraping — no accuracy guarantee
- AI 情感分析基于关键词规则判断，不能替代专业投资判断 | AI sentiment is keyword-based and cannot replace professional judgment
- **投资风险自担 | Investment decisions are made at your own risk**
- 本项目基于开源社区精神开发 | Developed in the spirit of the open-source community
- 如有侵权请联系删除 | For any copyright concerns, please contact for removal

## ✨ Features

- 📰 **多源新闻** — 同花顺财经快讯
- 🤖 **AI 情感分析** — 利好 / 利空 / 中性自动判断
- 🏭 **行业影响** — 梳理受影响的行业板块
- 💡 **投资提示** — 自动生成参考建议
- 🔔 **飞书推送** — 每日定时推送舆情日报

## 📦 Installation

### Environment Variables / 环境变量

```bash
export FEISHU_APP_ID="cli_xxx"           # 必填 | Required
export FEISHU_APP_SECRET="xxx"            # 必填 | Required
export FEISHU_CHAT_ID="oc_xxx"           # 必填 | Required
export OUT_DIR="~/Documents/财经信息"      # 可选 | Optional
```

### Install Dependencies / 安装依赖

```bash
pip install requests beautifulsoup4
```

### Run / 运行

```bash
python3 ~/.openclaw/skills/ffagen__sentiment-monitor/scripts/sentiment_monitor.py
```

### Cron Example / 定时任务示例

```bash
# Run every 3 hours / 每3小时运行一次
0 */3 * * * /usr/bin/python3 ~/.openclaw/skills/ffagen__sentiment-monitor/scripts/sentiment_monitor.py
```

## 📖 Usage Examples / 使用示例

```
"帮我分析一下今天的财经舆情"
"运行舆情监控"
"Generate today's news summary"
```

## 📊 Output Sample / 输出示例

飞书推送内容：
- 📡 **X月X日财经舆情日报**
- 🔥 今日重大新闻 Top20（含情感标签）
- 🏭 行业影响矩阵（利好/利空行业）
- 💡 投资提示

## 📁 File Structure / 文件结构

```
ffagen__sentiment-monitor/
├── SKILL.md                    # Skill definition
└── scripts/
    └── sentiment_monitor.py    # Main script
```

## 📌 Requirements / 依赖

- Python 3.8+
- requests
- beautifulsoup4

## 📄 License

MIT License

"""
舆情监控 - 配置文件
"""
import os
from pathlib import Path

FEISHU_APP_ID = os.getenv("FEISHU_APP_ID", "")
FEISHU_APP_SECRET = os.getenv("FEISHU_APP_SECRET", "")
FEISHU_CHAT_ID = os.getenv("FEISHU_CHAT_ID", "")

# 重点关注关键词
SENTIMENT_KEYWORDS = os.getenv("SENTIMENT_KEYWORDS", "华为,AI,芯片,人工智能,新能源,半导体,创新药")
KEYWORDS_LIST = [k.strip() for k in SENTIMENT_KEYWORDS.split(",") if k.strip()]

# 新闻源
NEWS_SOURCES = os.getenv("NEWS_SOURCES", "eastmoney,tonghuashun,xueqiu")

# 报告输出目录
REPORT_DIR = Path(os.getenv("REPORT_DIR", "/tmp/sentiment_reports"))
REPORT_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}

def is_configured():
    return bool(FEISHU_APP_ID and FEISHU_APP_SECRET and FEISHU_CHAT_ID)

if __name__ == "__main__":
    print("=== 舆情监控配置 ===")
    print(f"飞书APP_ID: {'已配置' if FEISHU_APP_ID else '未配置'}")
    print(f"关键词: {SENTIMENT_KEYWORDS}")
    print(f"新闻源: {NEWS_SOURCES}")

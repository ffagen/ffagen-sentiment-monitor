#!/usr/bin/env python3
"""
舆情监控脚本
爬取重大财经新闻，AI分析利空/利好，推送飞书+保存文件
风格：对标3/30格式，含重大新闻/行业影响/投资提示

依赖环境变量:
  FEISHU_APP_ID      - 飞书应用 App ID
  FEISHU_APP_SECRET  - 飞书应用 Secret
  FEISHU_CHAT_ID     - 飞书群/用户 ID
  OUT_DIR            - 报告输出目录（可选，默认 ~/Documents/财经信息）
  SENTIMENT_KEYWORDS - 重点关注关键词（可选）
"""
import requests
import json
import re
import os
from datetime import datetime

APP_ID = os.getenv("FEISHU_APP_ID", "")
APP_SECRET = os.getenv("FEISHU_APP_SECRET", "")
OUT_DIR = os.getenv("OUT_DIR", os.path.expanduser("~/Documents/财经信息"))
FEISHU_GROUP_ID = os.getenv("FEISHU_CHAT_ID", "")

FEISHU_TOKEN_URL = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
FEISHU_MSG_URL = "https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=chat_id"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
    "Referer": "https://www.eastmoney.com/",
}

BEARISH_KEYWORDS = ["下跌", "暴跌", "亏损", "裁员", "制裁", "关税", "衰退", "危机", "违约", "调查", "处罚", "退市", "造假", "利空", "风险", "萎缩", "疲软", "恶化"]
BULLISH_KEYWORDS = ["上涨", "暴涨", "增长", "盈利", "突破", "新高", "合作", "订单", "获批", "回购", "加仓", "业绩预增", "中标", "利好", "景气", "扩张", "强劲", "反弹"]

INDUSTRY_KEYWORDS = {
    "利好": {
        "AI/人工智能": ["AI", "人工智能", "大模型", "ChatGPT", "英伟达", "GPU", "芯片", "算力", "大模型"],
        "新能源车": ["新能源", "锂电池", "电动汽车", "比亚迪", "宁德", "锂电", "光伏", "储能"],
        "半导体": ["半导体", "芯片国产", "晶圆", "光刻", "集成电路"],
        "消费": ["消费", "零售", "旅游", "出行", "内需"],
    },
    "利空": {
        "房地产": ["房地产", "楼市", "房价", "恒大", "碧桂园", "开发商", "房贷"],
        "互联网平台": ["互联网平台", "反垄断", "平台经济", "阿里", "腾讯", "美团"],
        "银行": ["银行", "信贷", "坏账", "净息差"],
        "教育": ["教育", "培训", "双减"],
    }
}

def get_token():
    r = requests.post(FEISHU_TOKEN_URL, json={"app_id": APP_ID, "app_secret": APP_SECRET}, timeout=10)
    d = r.json()
    return d.get("tenant_access_token") if d.get("code") == 0 else None

def build_card_elements(items: list, bullish_sectors: list, bearish_sectors: list, tips: list, total: int, date_str: str) -> list:
    """构建飞书文本消息元素，对标3/30格式但用纯文本"""
    lines = []
    lines.append(f"📅 {date_str} | 共{total}条新闻 | 📈{len([i for i in items if i['sentiment'] == '利好'])}利好 📉{len([i for i in items if i['sentiment'] == '利空'])}利空")
    lines.append("━━━━━━━━━━━━━━━━")
    lines.append("🔥 重大新闻")

    for item in items[:20]:
        sentiment_icon = "📈" if item["sentiment"] == "利好" else ("📉" if item["sentiment"] == "利空" else "📊")
        sentiment_text = "利好" if item["sentiment"] == "利好" else ("利空" if item["sentiment"] == "利空" else "中性")
        source = item.get("source", "同花顺")
        time = item.get("time", "")
        title = item.get("title", "")
        url = item.get("url", "")
        tag = item.get("tag", "")

        if url:
            title_link = f"[{title}]({url})"
        else:
            title_link = title

        lines.append(f"{sentiment_icon} {sentiment_text}  {source} {time}\n{title_link}\n💬 {tag}")

    lines.append("━━━━━━━━━━━━━━━━")
    lines.append("🏭 行业影响")
    if bullish_sectors:
        lines.append("📈 利好: " + " / ".join(bullish_sectors))
    if bearish_sectors:
        lines.append("📉 利空: " + " / ".join(bearish_sectors))

    lines.append("━━━━━━━━━━━━━━━━")
    lines.append("💡 投资提示")
    for tip in tips:
        lines.append(f"• {tip}")

    now = datetime.now().strftime("%H:%M:%S")
    lines.append(f"━━━━━━━━━━━━━━━━\n由 OpenClaw 舆情监控系统生成 | {now}")
    return lines

def classify(text: str) -> tuple:
    bullish_count = sum(1 for k in BULLISH_KEYWORDS if k in text)
    bearish_count = sum(1 for k in BEARISH_KEYWORDS if k in text)
    if bullish_count > bearish_count:
        return "利好", bullish_count
    elif bearish_count > bullish_count:
        return "利空", bearish_count
    return "中性", 0

def extract_industry(text: str) -> list:
    """提取利好/利空行业"""
    bullish = []
    bearish = []
    for sector, keywords in INDUSTRY_KEYWORDS["利好"].items():
        if any(k in text for k in keywords):
            bullish.append(sector)
    for sector, keywords in INDUSTRY_KEYWORDS["利空"].items():
        if any(k in text for k in keywords):
            bearish.append(sector)
    return bullish, bearish

def generate_tips(bullish_sectors: list, bearish_sectors: list) -> list:
    """生成投资提示"""
    tips = []
    if bullish_sectors:
        tips.append(f"{'、'.join(bullish_sectors[:3])}持续催化，关注相关概念股")
    if bearish_sectors:
        tips.append(f"{'、'.join(bearish_sectors[:2])}压力仍在，控制相关持仓风险")
    if not tips:
        tips.append("市场情绪平稳，无明显方向性信号")
    return tips

def fetch_news():
    """从同花顺获取财经快讯"""
    url = "https://news.10jqka.com.cn/tapp/news/push/stock/"
    params = {"page": 1, "tag": "", "track": "website", "pagesize": 30}
    try:
        r = requests.get(url, params=params, headers=HEADERS, timeout=15)
        d = r.json()
        if d.get("code") == "200":
            return d.get("data", {}).get("list", [])
    except Exception as e:
        print(f"获取新闻失败: {e}")
    return []

def save_report(content: str, filename: str) -> str:
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return path

def main():
    if not APP_ID or not APP_SECRET or not FEISHU_GROUP_ID:
        print("❌ 请设置环境变量: FEISHU_APP_ID, FEISHU_APP_SECRET, FEISHU_CHAT_ID")
        return

    token = get_token()
    if not token:
        print("❌ Token获取失败")
        return

    news_list = fetch_news()
    today_str = datetime.now().strftime("%Y年%m月%d日")
    today_ymd = datetime.now().strftime("%Y-%m-%d")
    date_short = datetime.now().strftime("%m-%d")

    if not news_list:
        content = f"# 📡 财经舆情日报\n\n> 📭 今日（{today_str}）暂无重大财经新闻\n"
        ok, msg = True, "无数据"
        save_report(content, f"舆情日报_{today_ymd}.md")
        print(f"✅ 报告已保存（无数据）")
        return

    items = []
    all_bullish_sectors = []
    all_bearish_sectors = []

    for item in news_list[:30]:
        title = item.get("title", "") or item.get("digest", "")
        url = item.get("url") or item.get("art_url", "") or (f"https://news.10jqka.com.cn/{"".join(str(v) for v in item.get("id", ""))}.shtml")
        sentiment, score = classify(title)
        bullish_s, bearish_s = extract_industry(title)
        all_bullish_sectors.extend(bullish_s)
        all_bearish_sectors.extend(bearish_s)

        tag = ""
        if any(k in title for k in ["AI", "人工智能", "大模型", "ChatGPT"]):
            tag = "AI产业持续催化"
        elif any(k in title for k in ["新能源", "光伏", "锂电", "储能"]):
            tag = "新能源行业景气"
        elif any(k in title for k in ["半导体", "芯片", "集成电路"]):
            tag = "半导体行业动态"
        elif any(k in title for k in ["美股", "纳斯达克", "标普", "道琼斯"]):
            tag = "美股市场"
        elif any(k in title for k in ["A股", "上证", "深证", "创业板"]):
            tag = "A股市场"
        elif any(k in title for k in ["黄金", "原油", "大宗商品", "外汇"]):
            tag = "大宗商品"
        elif any(k in title for k in ["政策", "央行", "美联储", "G20"]):
            tag = "政策面"
        else:
            if bullish_s or bearish_s:
                tag = bullish_s[0] if bullish_s else bearish_s[0]
            elif any(k in title for k in ["汽车", "车企", "小鹏", "比亚迪", "蔚来", "理想", "新能源"]):
                tag = "汽车行业动态"
            elif any(k in title for k in ["旅游", "出行", "消费", "零售", "假期"]):
                tag = "消费行业观察"
            elif any(k in title for k in ["地缘", "中东", "伊朗", "以色列", "战争", "制裁"]):
                tag = "地缘政治动态"
            elif any(k in title for k in ["经济", "GDP", "增长", "预期", "央行", "利率"]):
                tag = "宏观经济"
            elif any(k in title for k in ["铁路", "航空", "航运", "运输", "物流"]):
                tag = "交通运输"
            elif any(k in title for k in ["生猪", "农业", "粮食", "化肥", "养殖"]):
                tag = "农业畜牧"
            elif any(k in title for k in ["地产", "楼市", "房价", "租金", "城市"]):
                tag = "房地产动态"
            elif any(k in title for k in ["温泉", "地震", "天气", "灾害"]):
                tag = "自然灾害动态"
            else:
                tag = "综合财经动态"

        items.append({
            "sentiment": sentiment,
            "title": title,
            "url": url,
            "source": "同花顺",
            "time": date_short,
            "tag": tag,
            "score": score
        })

    items.sort(key=lambda x: -x["score"])

    bullish_items = [i for i in items if i["sentiment"] == "利好"]
    bearish_items = [i for i in items if i["sentiment"] == "利空"]
    neutral_items = [i for i in items if i["sentiment"] == "中性"]

    bullish_sectors = list(dict.fromkeys(all_bullish_sectors))[:3]
    bearish_sectors = list(dict.fromkeys(all_bearish_sectors))[:3]
    tips = generate_tips(bullish_sectors, bearish_sectors)

    card_elements = build_card_elements(
        items, bullish_sectors, bearish_sectors, tips, len(items), today_str
    )

    text_content = "\n\n".join(card_elements)
    msg_payload = {
        "receive_id": FEISHU_GROUP_ID,
        "msg_type": "text",
        "content": json.dumps({"text": text_content})
    }
    r = requests.post(FEISHU_MSG_URL,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json=msg_payload, timeout=15)
    d = r.json()
    ok = d.get("code") == 0
    msg = d.get("msg", "")

    md_lines = [f"# 📡 财经舆情日报\n\n**📅 {today_str}** | 共{len(items)}条新闻 | 📈{len(bullish_items)}利好 📉{len(bearish_items)}利空\n\n---\n"]
    md_lines.append("## 🔥 重大新闻\n\n")
    for item in items[:20]:
        sentiment_icon = "📈" if item["sentiment"] == "利好" else ("📉" if item["sentiment"] == "利空" else "📊")
        md_lines.append(f"{sentiment_icon} **{item['sentiment']}**  {item['source']} {item['time']}\n")
        md_lines.append(f"[{item['title']}]({item['url']})\n")
        md_lines.append(f">💬 {item['tag']}\n\n")

    md_lines.append("---\n\n## 🏭 行业影响\n\n")
    if bullish_sectors:
        md_lines.append(f"📈 利好: {' / '.join(bullish_sectors)}\n")
    if bearish_sectors:
        md_lines.append(f"📉 利空: {' / '.join(bearish_sectors)}\n")

    md_lines.append("\n## 💡 投资提示\n\n")
    for tip in tips:
        md_lines.append(f"- {tip}\n")

    md_lines.append("\n---\n\n*🤖 以上为规则判断，仅供参考，不构成投资建议。*\n")

    md_content = "".join(md_lines)
    path = save_report(md_content, f"舆情日报_{today_ymd}.md")
    print(f"{'✅' if ok else '❌'} 飞书:{'成功' if ok else '失败:'+msg} | 文件:{path}")

if __name__ == "__main__":
    main()

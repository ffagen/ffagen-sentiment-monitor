#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
舆情监控分析 - 主脚本
抓取财经新闻 → AI情感分析 → 生成报告 → 发送飞书
"""
import os
import sys
from datetime import datetime, date
from pathlib import Path

# 添加当前目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from config import is_configured, REPORT_DIR, FEISHU_APP_ID, FEISHU_APP_SECRET, FEISHU_CHAT_ID
from news_fetcher import fetch_all_news, fetch_eastmoney_news
from sentiment_analyzer import analyze_news, filter_by_keywords
from feishu_client import FeishuClient


def build_card_elements(results, industry_benefit, industry_hurt) -> list:
    """构建飞书卡片元素"""
    elements = []
    today_str = date.today().strftime("%Y年%m月%d日")

    # 概述
    total = len(results)
    positive = sum(1 for r in results if "利好" in r["sentiment"])
    negative = sum(1 for r in results if "利空" in r["sentiment"])

    elements.append({
        "tag": "div",
        "text": {"tag": "lark_md", "content": f"📅 **{today_str}** | 共{total}条新闻 | 📈{positive}利好 📉{negative}利空"}
    })
    elements.append({"tag": "hr"})

    # 重大新闻
    if results:
        elements.append({"tag": "div", "text": {"tag": "lark_md", "content": "**🔥 重大新闻**"}})
        for r in results[:8]:
            emoji = "📈" if "利好" in r["sentiment"] else ("📉" if "利空" in r["sentiment"] else "📊")
            title_short = r["title"][:35] + "..." if len(r["title"]) > 35 else r["title"]
            line = f"{emoji} **{r['sentiment']}** {r['source']} {r['time']}\n[{title_short}]({r['url']})\n💬 {r['comment']}"
            elements.append({"tag": "div", "text": {"tag": "lark_md", "content": line}})

    elements.append({"tag": "hr"})

    # 行业影响
    if industry_benefit or industry_hurt:
        elements.append({"tag": "div", "text": {"tag": "lark_md", "content": "**🏭 行业影响**"}})
        if industry_benefit:
            elements.append({"tag": "div", "text": {"tag": "lark_md",
                              "content": "📈 利好: " + " ".join(f"`{i}`" for i in industry_benefit)}})
        if industry_hurt:
            elements.append({"tag": "div", "text": {"tag": "lark_md",
                              "content": "📉 利空: " + " ".join(f"`{i}`" for i in industry_hurt)}})

    elements.append({"tag": "hr"})

    # 投资提示
    tips = []
    if industry_benefit and "AI/人工智能" in industry_benefit:
        tips.append("AI产业链持续催化，关注相关概念股")
    if industry_benefit and "创新药" in industry_benefit:
        tips.append("创新药板块机会，建议关注头部药企")
    if industry_hurt and "房地产" in industry_hurt:
        tips.append("房地产利空持续，控制相关持仓风险")
    if tips:
        elements.append({"tag": "div", "text": {"tag": "lark_md",
                          "content": "**💡 投资提示**\n" + "\n".join(f"• {t}" for t in tips)}})

    elements.append({
        "tag": "note",
        "elements": [{"tag": "plain_text", "content": f"由 OpenClaw 舆情监控系统生成 | {datetime.now().strftime('%H:%M:%S')}"}]
    })

    return elements


def save_html_report(results, industry_benefit, industry_hurt, output_path):
    """保存HTML报告"""
    today_str = date.today().strftime("%Y年%m月%d日")
    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>{today_str}舆情分析</title>
<style>
body{{font-family:Arial,sans-serif;margin:20px;background:#f5f5f5}}
h1{{color:#333}}table{{width:100%;border-collapse:collapse;background:#fff}}
th{{background:#1890f0;color:#fff;padding:10px;text-align:left}}
td{{padding:8px;border-bottom:1px solid #eee}}
.positive{{color:#52c41a}} .negative{{color:#ff4d4f}}
</style></head><body>
<h1>📡 {today_str} 财经舆情日报</h1>
<p>共 {len(results)} 条 | 📈利好:{sum(1 for r in results if '利好' in r['sentiment'])} 📉利空:{sum(1 for r in results if '利空' in r['sentiment'])}</p>
<h2>🏭 行业影响</h2>
<p>📈利好: {', '.join(industry_benefit) if industry_benefit else '无'}</p>
<p>📉利空: {', '.join(industry_hurt) if industry_hurt else '无'}</p>
<table><thead><tr><th>类型</th><th>来源</th><th>时间</th><th>标题</th><th>简评</th></tr></thead><tbody>"""

    for r in results:
        color_class = "positive" if "利好" in r["sentiment"] else ("negative" if "利空" in r["sentiment"] else "")
        html += f"""<tr class="{color_class}">
<td>{r['sentiment']}</td><td>{r['source']}</td><td>{r['time']}</td>
<td><a href="{r['url']}" target="_blank">{r['title'][:40]}</a></td><td>{r['comment']}</td>
</tr>"""

    html += "</tbody></table></body></html>"
    output_path.write_text(html, encoding="utf-8")
    print(f"[报告] 已保存 {output_path}")


def main():
    print(f"[舆情监控] 启动 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # 1. 抓取新闻
    print("[1/4] 抓取财经新闻...")
    news_list = fetch_all_news()
    if not news_list:
        print("[警告] 未获取到任何新闻")
        news_list = fetch_eastmoney_news()  # 备用

    # 2. 关键词过滤
    print("[2/4] 过滤关键词...")
    filtered = filter_by_keywords(news_list)

    # 3. 情感分析
    print("[3/4] 情感分析...")
    results, industry_benefit, industry_hurt = analyze_news(filtered)
    print(f"    利好:{len(industry_benefit)}行业 利空:{len(industry_hurt)}行业")

    # 4. 保存报告
    output_file = REPORT_DIR / f"sentiment_{date.today().strftime('%Y%m%d')}.html"
    save_html_report(results, industry_benefit, industry_hurt, output_file)

    # 5. 发送飞书
    if is_configured():
        print("[4/4] 发送飞书...")
        client = FeishuClient()
        elements = build_card_elements(results, industry_benefit, industry_hurt)
        success = client.send_card(
            title=f"📡 {date.today().strftime('%Y年%m月%d日')}财经舆情日报",
            elements=elements
        )
        if success:
            print("[完成] 飞书发送成功!")
        else:
            print("[失败] 飞书发送失败")
    else:
        print("[跳过] 飞书未配置，仅保存本地报告")

    print(f"[舆情监控] 完成 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


if __name__ == "__main__":
    main()

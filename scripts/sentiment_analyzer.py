#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
舆情监控 - 情感分析模块
基于关键词规则判断利好/利空
"""
from typing import List, Tuple, Dict
from config import KEYWORDS_LIST


# 利好关键词
POSITIVE_WORDS = [
    "增长", "突破", "签约", "合作", "订单", "业绩增长", "扭亏为盈", "产能扩张",
    "获批", "上市", "创新", "首家", "首发", "首台", "首次", "大涨", "涨停",
    "增持", "回购", "分红", "战略", "突破性", "超预期", "强劲", "创新药",
    "国产替代", "市占率提升", "毛利率上升", "营收增长", "利润增长", "订单翻倍",
    "技术领先", "独家", "填补空白", "规模效应",
]

# 利空关键词
NEGATIVE_WORDS = [
    "下跌", "亏损", "减持", "诉讼", "风险", "业绩下滑", "停产", "违约",
    "暴雷", "造假", "调查", "处罚", "警示函", "立案", "ST", "*ST",
    "退市", "大跌", "跌停", "破发", "裁员", "降本", "商誉减值", "资产减值",
    "债务违约", "资金紧张", "流动性紧张", "终止", "失败", "流失",
    "毛利率下降", "营收下降", "利润下降", "订单取消", "安全事故",
]

# 行业影响映射
INDUSTRY_IMPACT = {
    "利好行业": {
        "半导体": ["芯片", "半导体", "集成电路", "光刻", "晶圆"],
        "AI/人工智能": ["人工智能", "AI", "大模型", "ChatGPT", "算法"],
        "新能源车": ["新能源", "锂电池", "电动车", "锂电", "储能"],
        "创新药": ["创新药", "生物医药", "疫苗", "新药", "CRO", "CXO"],
        "华为产业链": ["华为", "昇腾", "鸿蒙", "海思"],
        "军工": ["军工", "国防", "军演", "武器装备"],
    },
    "利空行业": {
        "房地产": ["房地产", "楼市", "房价", "开发商", "万科", "恒大"],
        "教育": ["教育", "培训", "双减", "学科类"],
        "互联网平台": ["互联网平台", "反垄断", "平台经济"],
    }
}


def analyze_sentiment(title: str, summary: str = "") -> Tuple[str, str]:
    """分析情感倾向和生成简评"""
    text = title + summary
    pos_count = sum(1 for w in POSITIVE_WORDS if w in text)
    neg_count = sum(1 for w in NEGATIVE_WORDS if w in text)

    if pos_count > neg_count:
        sentiment = "📈 利好"
        reason = f"包含{pos_count}个利好关键词"
    elif neg_count > pos_count:
        sentiment = "📉 利空"
        reason = f"包含{neg_count}个利空关键词"
    else:
        sentiment = "📊 中性"
        reason = "无明显情感倾向"

    # 生成简评
    comment = ""
    if "增长" in text and "利润" in text:
        comment = "业绩增长超预期"
    elif "亏损" in text:
        comment = "业绩亏损，注意风险"
    elif "合作" in text and "华为" in text:
        comment = "华为合作催化"
    elif "芯片" in text or "半导体" in text:
        comment = "半导体行业动态"
    elif "AI" in text or "人工智能" in text:
        comment = "AI产业持续催化"
    elif "创新药" in text:
        comment = "创新药板块机会"
    elif "新能源" in text:
        comment = "新能源行业景气"
    elif "减持" in text:
        comment = "股东减持，注意风险"
    elif "ST" in text or "*ST" in text:
        comment = "风险警示，关注退市风险"

    return sentiment, comment or reason


def get_industry_impact(title: str) -> Dict[str, List[str]]:
    """判断行业影响"""
    result = {"利好行业": [], "利空行业": []}

    for industry, keywords in INDUSTRY_IMPACT["利好行业"].items():
        if any(k in title for k in keywords):
            if industry not in result["利好行业"]:
                result["利好行业"].append(industry)

    for industry, keywords in INDUSTRY_IMPACT["利空行业"].items():
        if any(k in title for k in keywords):
            if industry not in result["利空行业"]:
                result["利空行业"].append(industry)

    return result


def filter_by_keywords(news: List[Tuple]) -> List[Tuple]:
    """优先保留包含关键词的新闻"""
    if not KEYWORDS_LIST:
        return news

    priority = []
    normal = []
    for n in news:
        title = n[0]
        if any(k in title for k in KEYWORDS_LIST):
            priority.append(n)
        else:
            normal.append(n)

    return priority + normal


def analyze_news(news_list: List[Tuple]) -> List[Dict]:
    """对新闻列表进行情感分析"""
    results = []
    industry_benefit = set()
    industry_hurt = set()

    for item in news_list:
        title, url, source, time_str, summary = item
        sentiment, comment = analyze_sentiment(title, summary)
        industry = get_industry_impact(title)

        industry_benefit.update(industry.get("利好行业", []))
        industry_hurt.update(industry.get("利空行业", []))

        results.append({
            "title": title,
            "url": url,
            "source": source,
            "time": time_str,
            "sentiment": sentiment,
            "comment": comment,
            "industries": industry,
        })

    return results, list(industry_benefit), list(industry_hurt)


if __name__ == "__main__":
    # 简单测试
    test_titles = [
        "华为发布Mate70，搭载国产芯片突破封锁",
        "某公司业绩大幅下滑，净利润暴跌80%",
        "宁德时代与特斯拉签署储能电池大单",
        "证监会对手游行业启动反垄断调查",
    ]
    for t in test_titles:
        s, c = analyze_sentiment(t)
        ind = get_industry_impact(t)
        print(f"{s} {t[:30]} | {c} | 行业:{ind}")

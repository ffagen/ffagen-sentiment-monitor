#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
舆情监控 - 多源新闻抓取器
从东方财富、同花顺等抓取财经新闻
"""
import re
import requests
from datetime import datetime, timedelta
from typing import List, Tuple
from bs4 import BeautifulSoup
from config import HEADERS


def fetch_eastmoney_news() -> List[Tuple]:
    """抓取东方财富财经新闻"""
    news_list = []
    try:
        # 东方财富财经新闻API
        url = "https://feed.mix.sina.com.cn/api/roll/get?pageid=153&lid=2516&k=&num=20&page=1&r=0.5"
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        items = data.get("result", {}).get("data", []) if isinstance(data.get("result"), dict) else []
        for item in items:
            title = item.get("title", "")
            url_link = item.get("url", "")
            ctime = item.get("ctime", "")
            # 格式时间
            if ctime:
                try:
                    t = datetime.fromtimestamp(int(ctime))
                    time_str = t.strftime("%m-%d %H:%M")
                except:
                    time_str = ctime[:10] if len(ctime) > 10 else ctime
            else:
                time_str = ""

            if title:
                news_list.append((title, url_link, "东方财富", time_str, ""))
    except Exception as e:
        print(f"[东方财富] 抓取失败: {e}")

    # 备用: 直接爬东方财富首页
    if not news_list:
        try:
            resp = requests.get("https://www.eastmoney.com/", headers=HEADERS, timeout=10)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            for a in soup.find_all("a", limit=15):
                title = a.get_text(strip=True)
                href = a.get("href", "")
                if title and len(title) > 10 and "javascript" not in href:
                    news_list.append((title, href if href.startswith("http") else "", "东方财富", "", ""))
        except Exception as e:
            print(f"[东方财富首页] 抓取失败: {e}")

    print(f"[东方财富] 获取 {len(news_list)} 条新闻")
    return news_list


def fetch_tonghuashun_news() -> List[Tuple]:
    """抓取同花顺财经新闻"""
    news_list = []
    try:
        url = "https://www.10jqka.com.cn/"
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        for a in soup.find_all("a", limit=15):
            title = a.get_text(strip=True)
            href = a.get("href", "")
            if title and len(title) > 10 and "javascript" not in href:
                news_list.append((title, href if href.startswith("http") else "",
                                  "同花顺", datetime.now().strftime("%m-%d"), ""))
    except Exception as e:
        print(f"[同花顺] 抓取失败: {e}")

    print(f"[同花顺] 获取 {len(news_list)} 条新闻")
    return news_list


def fetch_xueqiu_news() -> List[Tuple]:
    """抓取雪球热门讨论"""
    news_list = []
    try:
        url = "https://xueqiu.com/"
        # 雪球需要先获取cookie
        session = requests.Session()
        session.get(url, headers=HEADERS, timeout=10)
        cookies = session.cookies.get_dict()
        xq_a_token = cookies.get("xq_a", "")
        if not xq_a_token:
            print("[雪球] 未获取到token，跳过")
            return news_list

        # 获取热门帖子
        hot_url = "https://xueqiu.com/v4/statuses/hot_timeline.json"
        params = {"since_id": "-1", "max_id": "-1", "count": "20"}
        resp = session.get(hot_url, params=params, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        items = data.get("list", []) or []
        for item in items:
            title = item.get("title", "") or item.get("text", "")[:50]
            if not title:
                continue
            # 去掉HTML标签
            title = re.sub(r"<[^>]+>", "", title)
            news_list.append((title[:50], f"https://xueqiu.com/t/{item.get('id','')}",
                             "雪球", datetime.now().strftime("%m-%d"), ""))
    except Exception as e:
        print(f"[雪球] 抓取失败: {e}")

    print(f"[雪球] 获取 {len(news_list)} 条")
    return news_list


def fetch_all_news() -> List[Tuple]:
    """从所有可用来源抓取新闻"""
    all_news = []

    print("[新闻抓取] 开始...")
    all_news.extend(fetch_eastmoney_news())
    all_news.extend(fetch_tonghuashun_news())
    all_news.extend(fetch_xueqiu_news())

    # 去重
    seen = set()
    unique = []
    for item in all_news:
        key = item[0][:30]  # 用标题前30字符去重
        if key and key not in seen:
            seen.add(key)
            unique.append(item)

    print(f"[新闻抓取] 共 {len(unique)} 条去重后")
    return unique


if __name__ == "__main__":
    news = fetch_all_news()
    for n in news[:5]:
        print(f"  [{n[2]}] {n[0][:40]}")

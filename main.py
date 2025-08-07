
from fastapi import FastAPI
from apscheduler.schedulers.background import BackgroundScheduler
import requests
from bs4 import BeautifulSoup
import os
import time

from article_generator import generate_article
from pixnet_api import post_to_pixnet

app = FastAPI()

# 從環境變數取得帳號清單
raw_accounts = os.getenv("PIXNET_ACCOUNTS", "")
accounts = [a.strip() for a in raw_accounts.split(",") if a]

# 抓新聞標題
def fetch_news():
    try:
        url = 'https://tw.news.yahoo.com'
        res = requests.get(url, timeout=10)
        soup = BeautifulSoup(res.text, 'html.parser')
        headlines = soup.select('h3 a')[:3]
        news_list = [h.text.strip() for h in headlines]
        return news_list
    except Exception as e:
        return [f"抓取失敗: {e}"]

# 發文主流程
def auto_post():
    timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
    news_list = fetch_news()
    print(f"[{timestamp}] ⏰ 自動發文啟動，共 {len(accounts)} 個帳號")

    for idx, account in enumerate(accounts):
        news = news_list[idx % len(news_list)]
        article = generate_article(news)
        post_to_pixnet(account, news, article)

# 啟動排程
scheduler = BackgroundScheduler()
scheduler.add_job(auto_post, 'interval', seconds=180)
scheduler.start()

@app.get("/")
def home():
    return {"message": "部署成功，已啟動排程，每180秒自動產文+發文"}

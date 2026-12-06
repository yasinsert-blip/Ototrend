"""Check candidate feeds without sending notifications or changing data."""
from concurrent.futures import ThreadPoolExecutor
import feedparser
import requests

URLS = [
    'https://www.autoexpress.co.uk/rss.xml',
    'https://www.autoblog.com/rss.xml',
    'https://www.autocar.co.uk/rss',
    'https://www.autoevolution.com/rss/backend.xml',
    'https://feeds.feedburner.com/MotorAuthority2',
    'https://cleantechnica.com/feed/',
    'https://feeds.feedburner.com/autonews/BreakingNews',
    'https://www.autocarindia.com/rss/all',
    'https://www.drivespark.com/rss/feeds/drivespark-fb.xml',
    'https://www.tesla.com/blog/feed',
    'https://www.otohaber.com.tr/rss/haberler.xml',
    'https://www.cnnturk.com/feed/rss/otomobil/news',
    'https://www.just-auto.com/feed/',
    'https://www.automotiveworld.com/feed/',
    'https://www.wardsauto.com/feeds/news/',
]


def check(url):
    try:
        response = requests.get(url, timeout=20, headers={'User-Agent': 'OtoTrend-FeedReader/1.0'})
        feed = feedparser.parse(response.content)
        return url, response.status_code, len(feed.entries), bool(feed.bozo)
    except requests.RequestException as error:
        return url, type(error).__name__


if __name__ == '__main__':
    with ThreadPoolExecutor(max_workers=6) as pool:
        for result in pool.map(check, URLS):
            print(*result)

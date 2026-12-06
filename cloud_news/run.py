"""Small RSS-to-Telegram worker for scheduled GitHub Actions runs."""
import hashlib
import json
import os
from pathlib import Path
import sys
import time

import feedparser
import requests

ROOT = Path(__file__).resolve().parent
STATE = ROOT / 'state.json'


def main():
    token = os.environ.get('TELEGRAM_BOT_TOKEN', '').strip()
    chat = os.environ.get('TELEGRAM_CHAT_ID', '').strip()
    if not token or not chat:
        raise RuntimeError('GitHub Secrets içinde Telegram bilgileri eksik')
    sources = json.loads((ROOT / 'sources.json').read_text(encoding='utf-8'))
    state = json.loads(STATE.read_text(encoding='utf-8')) if STATE.exists() else {'initialized': [], 'sent': []}
    initialized, seen = set(state['initialized']), set(state['sent'])
    failed = False
    for source in sources:
        try:
            response = requests.get(source['url'], timeout=(10, 25), headers={'User-Agent': 'OtoTrend-FeedReader/1.0'})
            response.raise_for_status()
            feed = feedparser.parse(response.content)
            if feed.bozo and not feed.entries:
                raise ValueError('Geçersiz RSS')
            entries = []
            for entry in feed.entries:
                link, title = entry.get('link', '').strip(), entry.get('title', '').strip()
                if not link.startswith(('http://', 'https://')) or not title:
                    continue
                digest = hashlib.sha256(link.encode()).hexdigest()
                entries.append((digest, title, link))
            if source['url'] not in initialized:
                seen.update(item[0] for item in entries)
                initialized.add(source['url'])
                print(source['name'] + ': başlangıç kaydı oluşturuldu')
                continue
            for digest, title, link in reversed(entries):
                if digest in seen:
                    continue
                message = f"📰 {title[:700]}\n\nKaynak: {source['name']}\n{link[:2200]}"
                result = requests.post(f'https://api.telegram.org/bot{token}/sendMessage', data={'chat_id': chat, 'text': message}, timeout=20)
                if not result.ok or not result.json().get('ok'):
                    raise RuntimeError('Telegram gönderimi başarısız')
                seen.add(digest)
                time.sleep(0.1)
            print(source['name'] + ': tarandı')
        except Exception as error:
            print(source['name'] + ': hata (' + type(error).__name__ + ')', file=sys.stderr)
            failed = True
    STATE.write_text(json.dumps({'initialized': sorted(initialized), 'sent': sorted(seen)}, indent=2), encoding='utf-8')
    if failed:
        sys.exit(1)


if __name__ == '__main__':
    main()

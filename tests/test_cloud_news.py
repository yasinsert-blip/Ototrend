import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location('cloud_news_worker', Path(__file__).resolve().parents[1] / 'cloud_news' / 'run.py')
worker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(worker)


class Response:
    ok = True
    content = b'feed'

    def raise_for_status(self):
        pass

    def json(self):
        return {'ok': True}


class CloudNewsTests(unittest.TestCase):
    def test_first_scan_baselines_then_new_entry_is_sent_once(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'sources.json').write_text(json.dumps([{'name': 'Test', 'url': 'https://example.com/feed'}]))
            state = root / 'state.json'
            old = {'title': 'Old', 'link': 'https://example.com/old'}
            new = {'title': 'New', 'link': 'https://example.com/new'}
            with patch.object(worker, 'ROOT', root), patch.object(worker, 'STATE', state), patch.dict(worker.os.environ, {'TELEGRAM_BOT_TOKEN': 'test', 'TELEGRAM_CHAT_ID': 'test'}), patch.object(worker.requests, 'get', return_value=Response()), patch.object(worker.requests, 'post', return_value=Response()) as send, patch.object(worker.time, 'sleep'), patch.object(worker.feedparser, 'parse') as parse:
                parse.return_value = type('Feed', (), {'bozo': False, 'entries': [old]})()
                worker.main()
                send.assert_not_called()
                parse.return_value = type('Feed', (), {'bozo': False, 'entries': [new, old]})()
                worker.main()
                worker.main()
                self.assertEqual(send.call_count, 1)
                self.assertIn('New', send.call_args.kwargs['data']['text'])


if __name__ == '__main__':
    unittest.main()

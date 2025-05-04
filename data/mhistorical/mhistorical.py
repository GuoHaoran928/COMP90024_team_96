import json
import requests
from datetime import datetime
from textblob import TextBlob
from bs4 import BeautifulSoup
from requests.auth import HTTPBasicAuth
import time

# ES config
ES_BASE = "https://elasticsearch-master.elastic.svc.cluster.local:9200"
AUTH = HTTPBasicAuth("elastic", "elastic")
HEADERS = {"Content-Type": "application/json"}

# save max_id to index state-store
STATE_INDEX = "state-store"
STATE_DOC_ID = "mastodon-max-id"

def get_last_max_id():
    url = f"{ES_BASE}/{STATE_INDEX}/_doc/{STATE_DOC_ID}"
    resp = requests.get(url, headers=HEADERS, auth=AUTH, verify=False)
    if resp.status_code == 200:
        return resp.json()["_source"].get("max_id")
    return None

def save_max_id(new_max_id):
    url = f"{ES_BASE}/{STATE_INDEX}/_doc/{STATE_DOC_ID}"
    payload = {
        "max_id": str(new_max_id),
        "timestamp": datetime.utcnow().isoformat()
    }
    requests.put(url, headers=HEADERS, auth=AUTH, data=json.dumps(payload), verify=False)

def main():
    es_data_url = f"{ES_BASE}/mtest/_doc"

    max_id = get_last_max_id()
    success_count = 0
    stop = False
    pages = 5  # 5 pages each time

    for _ in range(pages):
        mastodon_url = "https://mastodon.au/api/v1/timelines/public?local=true&limit=25"
        if max_id:
            mastodon_url += f"&max_id={max_id}"

        posts = requests.get(mastodon_url).json()
        if not posts:
            break

        for post in posts:
            created = datetime.fromisoformat(post['created_at'].replace("Z", "+00:00"))
            if created.year < 2020:
                stop = True
                break

            text = BeautifulSoup(post.get("content", ""), "html.parser").get_text()
            blob = TextBlob(text)

            doc = {
                "timestamp": datetime.utcnow().isoformat(),
                "source": "https://mastodon.au",
                "id": post.get("id"),
                "created_at": post['created_at'],
                "account id": post['account']['id'],
                "account username": post['account']['username'],
                "account acct": post['account']['acct'],
                "text": post['content'],
                "note": post['account'].get('note', ''),
                "tags": post.get('tags', []),
                "sentiment score": blob.sentiment.polarity,
                "subjectivity": blob.sentiment.subjectivity
            }

            resp = requests.post(es_data_url, headers=HEADERS, data=json.dumps(doc), auth=AUTH, verify=False)
            if resp.status_code in [200, 201]:
                success_count += 1

        if stop:
            break

        max_id = int(posts[-1]['id']) - 1
        save_max_id(max_id)
        # time.sleep(3)

    return json.dumps({"status": "ok", "indexed": success_count})
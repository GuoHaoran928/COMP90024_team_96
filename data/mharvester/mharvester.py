import json
import requests
from datetime import datetime
from textblob import TextBlob
from bs4 import BeautifulSoup

def main():
    # get data from mastodon API
    mastodon_url = "https://mastodon.au/api/v1/timelines/public?limit=40"

    posts = requests.get(mastodon_url).json()

    # # Elasticsearch target
    # es_url = "http://elasticsearch.default.svc.cluster.local:9200/masto/_doc"
    # headers = {"Content-Type": "application/json"}
    # http://elasticsearch.default.svc.cluster.local:9200
    success_count = 0

    for post in posts:
        # extract text of post in "content"
        raw_html = post.get("content", "")
        text = BeautifulSoup(raw_html, "html.parser").get_text()

        # calculate sentiment score for the post
        blob = TextBlob(text)

        # create a doc in json format to be saved into ES
        doc = {
            "timestamp": datetime.utcnow().isoformat(),
            "source": "https://mastodon.au",
            "id": post.get("id"),
            "created_at": post['created_at'],
            "account id": post['account']['id'],
            "account username": post['account']['username'],
            "text": post['content'],
            "sentiment score": blob.sentiment.polarity,
            "subjectivity": blob.sentiment.subjectivity
        }

        success_count += 1

        # # saving doc to ES
        # resp = requests.post(es_url, headers=headers, data=json.dumps(doc))
        # if resp.status_code in [200, 201]:
        #     success_count += 1


    return json.dumps({"status": "ok", "successfully_indexed": success_count})

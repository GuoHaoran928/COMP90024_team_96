# ===================================================
# Team Number: 96
# Team Members: Student ID
#   - Dongqiao He : 1373829
#   - Muhan Chu : 1346862
#   - Haoran Guo : 1346476
#   - Hao Tian : 1342982
#   - Qiurong Li : 1383954
# ===================================================

# === Imports ===
import json
import requests
from datetime import datetime
from textblob import TextBlob
from bs4 import BeautifulSoup
from requests.auth import HTTPBasicAuth
import time

# === Elasticsearch Configuration ===
ES_BASE = "https://elasticsearch-master.elastic.svc.cluster.local:9200"  # Elasticsearch base URL (inside K8s)
AUTH = HTTPBasicAuth("elastic", "elastic")  # Basic authentication credentials
DATA_INDEX = "mtest"  # Index to store Mastodon post data
BULK_URL = f"{ES_BASE}/_bulk"  
HEADERS_NDJSON = {"Content-Type": "application/x-ndjson"}  

# === State Management Functions ===

def get_since_id_from_index():
    """
    Fetch the highest document ID currently stored in the 'aussocialdata' index,
    to use as the 'since_id' parameter for the next incremental data fetch.
    """
    url = f"{ES_BASE}/aussocialdata/_search"
    # We only need one result, sorted by 'id' in descending order
    query = {
        "size": 1,
        "sort": [
            { "id": { "order": "desc" } }
        ],
        "_source": ["id"]
    }
    try:
        resp = requests.post(
            url,
            headers=HEADERS_JSON,
            auth=AUTH,
            json=query,
            verify=False
        )
        resp.raise_for_status()
        hits = resp.json().get("hits", {}).get("hits", [])
        if hits:
            return hits[0]["_source"]["id"]
    except Exception as e:
        print(f"Error fetching max id from index: {e}")
    # If the index is empty or an error occurs, return None (start from scratch)
    return None



# === Main Data Collection Workflow ===

def main():
    """
    Main function to collect public Mastodon posts, perform sentiment analysis, and bulk upload the results to Elasticsearch.
    In each run, 1000 posts will be collected from mastodon, analysed sentiment using textbolb, main fields used for front-end analysis will be extracted and saved into json, then upload to mastodondata index
    """
    # Load the last post ID from aussocial data
    since_id = get_since_id_from_index()
    # List to store bulk data lines
    bulk_lines = []
    # number of pages to harvest in a run, 40 posts on one page
    pages = 25
    stop = False
    post_ids = set()


    for _ in range(pages):

        # url = "https://mastodon.au/api/v1/timelines/public?local=true&limit=40"
        url =  "https://aus.social/api/v1/timelines/public?local=true&limit=40"
        
        if since_id:
            url += f"&since_id={since_id}"

        # Fetch posts from the Mastodon API
        try:
            posts = requests.get(url).json()
        except Exception as e:
            print(f"Failed to fetch posts: {e}")
            break

        if not posts:
            break

        for post in posts:
            try:
                if post.get("id") in post_ids:
                    continue
                else:
                    # Extract text content and analyze sentiment using textblob
                    raw_html = post.get("content", "")
                    text = BeautifulSoup(raw_html, "html.parser").get_text()
                    sentiment = TextBlob(text).sentiment

                    # Build the document to be indexed in Elasticsearch
                    doc = {
                        "timestamp": datetime.utcnow().isoformat(),
                        "source": "https://aus.social",
                        "id": post.get("id"),
                        "created_at": post["created_at"],
                        "account_id": post["account"]["id"],
                        "account_username": post["account"]["username"],
                        "text": post["content"],
                        "note": post["account"].get("note", ""),
                        "tags": [tag["name"] for tag in post.get("tags", [])],
                        "sentiment": sentiment.polarity,
                        "subjectivity": sentiment.subjectivity
                    }

                    # Prepare bulk lines
                    bulk_lines.append(json.dumps({"index": {"_index": DATA_INDEX}}))
                    bulk_lines.append(json.dumps(doc))

            except Exception as e:
                print(f"Error processing a post: {e}")
                continue

        if stop:
            break

        since_id = int(posts[-1]["id"]) + 1
        # # time.sleep(1)

    # === Upload data in bulk to Elasticsearch ===
    if bulk_lines:
        try:
            bulk_payload = "\n".join(bulk_lines) + "\n"
            resp = requests.post(BULK_URL, headers=HEADERS_NDJSON, data=bulk_payload, auth=AUTH, verify=False)
        except Exception as e:
            print(f"Error uploading to Elasticsearch: {e}")

    return json.dumps({"status": "ok", "indexed_docs": len(bulk_lines) // 2})

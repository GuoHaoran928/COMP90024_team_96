# ===================================================
# Team Number: 96
# Team Members: Student ID
#   - Dongqiao He : 1373829
#   - Muhan Chu : 1346862
#   - Haoran Guo : 1346476
#   - Hao Tian : 1342982
#   - Qiurong Li : 1383954
# ===================================================

import json
import requests
from datetime import datetime
from textblob import TextBlob
from bs4 import BeautifulSoup
from requests.auth import HTTPBasicAuth
import time

# === Configuration ===
ES_BASE = "https://elasticsearch-master.elastic.svc.cluster.local:9200"
AUTH = HTTPBasicAuth("elastic", "elastic")
DATA_INDEX = "mastodondata"
STATE_INDEX = "state-store"
STATE_DOC_ID = "mastodon-max-id"
BULK_URL = f"{ES_BASE}/_bulk"
HEADERS_JSON = {"Content-Type": "application/json"}
HEADERS_NDJSON = {"Content-Type": "application/x-ndjson"}

# === State Functions ===
def get_last_max_id():
    """Retrieve max_id from state-store index."""
    url = f"{ES_BASE}/{STATE_INDEX}/_doc/{STATE_DOC_ID}"
    try:
        resp = requests.get(url, headers=HEADERS_JSON, auth=AUTH, verify=False)
        if resp.status_code == 200:
            return resp.json().get("_source", {}).get("max_id")
    except Exception as e:
        print(f"Error retrieving max_id: {e}")
    return None

def save_max_id(new_max_id):
    """Save max_id to state-store index for tracking."""
    url = f"{ES_BASE}/{STATE_INDEX}/_doc/{STATE_DOC_ID}"
    payload = {
        "max_id": str(new_max_id),
        "timestamp": datetime.utcnow().isoformat()
    }
    try:
        requests.put(url, headers=HEADERS_JSON, auth=AUTH, data=json.dumps(payload), verify=False)
    except Exception as e:
        print(f"Error saving max_id: {e}")

# === Main Workflow ===
def main():
    
     # get the max post id for previously collected data from the index state-store to continue collecting data
    max_id = get_last_max_id()
    stop = False
    pages = 5   # 5 pages of data each time
    bulk_lines = []

    for _ in range(pages):
        url = "https://mastodon.au/api/v1/timelines/public?local=true&limit=40"
        if max_id:
            url += f"&max_id={max_id}"

        try:
            posts = requests.get(url).json()
        except Exception as e:
            print(f"Failed to fetch posts: {e}")
            break

        if not posts:
            break

        for post in posts:
            try:
                created = datetime.fromisoformat(post["created_at"].replace("Z", "+00:00"))
                if created.year < 2022:  #only collect posts created after 2022
                    stop = True
                    break
                
                # analyse the post and its sentiment score using textblob
                raw_html = post.get("content", "")
                text = BeautifulSoup(raw_html, "html.parser").get_text()
                sentiment = TextBlob(text).sentiment

                doc = {
                    "timestamp": datetime.utcnow().isoformat(),
                    "source": "https://mastodon.au",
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

                bulk_lines.append(json.dumps({"index": {"_index": DATA_INDEX}}))
                bulk_lines.append(json.dumps(doc))

            except Exception as e:
                print(f"Error processing a post: {e}")
                continue

        if stop:
            break
        
        # save the last post id to the index state-store to keep track of the retrived data
        max_id = int(posts[-1]["id"]) - 1
        save_max_id(max_id)
        time.sleep(1)

    # === Bulk Upload ===
    if bulk_lines:
        try:
            bulk_payload = "\n".join(bulk_lines) + "\n"
            resp = requests.post(BULK_URL, headers=HEADERS_NDJSON, data=bulk_payload, auth=AUTH, verify=False)
            print("Bulk upload status:", resp.status_code)
        except Exception as e:
            print(f"Error uploading to Elasticsearch: {e}")

    return json.dumps({"status": "ok", "indexed_docs": len(bulk_lines) // 2})
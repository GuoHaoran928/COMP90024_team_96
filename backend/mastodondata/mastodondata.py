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


# === Elasticsearch Configuration ===

# read crerdentials from configmap
def read_config(key):
    try:
        with open(f"/configs/default/elastic-config/{key}", "r") as f:
            return f.read().strip()
    except:
        return None
    

ES_BASE = read_config("ES_URL")  # Elasticsearch base URL (inside K8s)
AUTH = HTTPBasicAuth(read_config("ES_USERNAME"), read_config("ES_PASSWORD")) 
DATA_INDEX = "mastodondata"  # Index to store Mastodon post data
STATE_INDEX = "state-store"  # Index to track the latest retrieved post ID
STATE_DOC_ID = "mastodon-max-id"  # Document ID for storing max_id in state-store
BULK_URL = f"{ES_BASE}/_bulk"  
HEADERS_JSON = {"Content-Type": "application/json"}  
HEADERS_NDJSON = {"Content-Type": "application/x-ndjson"}  

# === State Management Functions ===

def get_last_max_id():
    """
    Retrieve the most recently collected max_id from the state-store index.
    This is used to avoid fetching duplicate posts in subsequent runs.
    """
    url = f"{ES_BASE}/{STATE_INDEX}/_doc/{STATE_DOC_ID}"
    try:
        resp = requests.get(url, headers=HEADERS_JSON, auth=AUTH, verify=False)
        if resp.status_code == 200:
            return resp.json().get("_source", {}).get("max_id")
    except Exception as e:
        print(f"Error retrieving max_id: {e}")
    return None

def save_max_id(new_max_id):
    """
    Save the new max_id to state-store index after each batch of data is processed.
    This acts as a checkpoint for incremental data collection.
    """
    url = f"{ES_BASE}/{STATE_INDEX}/_doc/{STATE_DOC_ID}"
    payload = {
        "max_id": str(new_max_id),
        "timestamp": datetime.utcnow().isoformat()
    }
    try:
        requests.put(url, headers=HEADERS_JSON, auth=AUTH, data=json.dumps(payload), verify=False)
    except Exception as e:
        print(f"Error saving max_id: {e}")


# === Main Data Collection Workflow ===

def main():
    """
    Main function to collect public Mastodon posts, perform sentiment analysis, and bulk upload the results to Elasticsearch.
    In each run, 1000 posts will be collected from mastodon, analysed sentiment using textbolb, main fields used for front-end analysis will be extracted and saved into json, then upload to mastodondata index
    """
    # Load the last saved max_id from state-store
    max_id = get_last_max_id()  
    # List to store bulk data lines
    bulk_lines = []
    # number of pages to harvest in a run, 40 posts on one page
    pages = 25
    stop = False
      
    for _ in range(pages):
        
        url = "https://mastodon.au/api/v1/timelines/public?local=true&limit=40"
        
        if max_id:
            url += f"&max_id={max_id}"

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
                # Skip posts older than 2022
                created = datetime.fromisoformat(post["created_at"].replace("Z", "+00:00"))
                if created.year < 2022:
                    stop = True
                    break

                # Extract text content and analyze sentiment using textblob
                raw_html = post.get("content", "")
                text = BeautifulSoup(raw_html, "html.parser").get_text()
                sentiment = TextBlob(text).sentiment

                # Build the document to be indexed in Elasticsearch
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

                # Prepare bulk lines
                bulk_lines.append(json.dumps({"index": {"_index": DATA_INDEX}}))
                bulk_lines.append(json.dumps(doc))

            except Exception as e:
                print(f"Error processing a post: {e}")
                continue

        if stop:
            break

        # Save the new max_id for future runs
        max_id = int(posts[-1]["id"]) - 1
        save_max_id(max_id)
        # time.sleep(1)

    # === Upload data in bulk to Elasticsearch ===
    if bulk_lines:
        try:
            bulk_payload = "\n".join(bulk_lines) + "\n"
            resp = requests.post(BULK_URL, headers=HEADERS_NDJSON, data=bulk_payload, auth=AUTH, verify=False)
        except Exception as e:
            print(f"Error uploading to Elasticsearch: {e}")

    return json.dumps({"status": "ok", "indexed_docs": len(bulk_lines) // 2})
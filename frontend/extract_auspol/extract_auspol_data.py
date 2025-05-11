# ===================================================
# Team Number: 96
# Team Members: Student ID
#   - Dongqiao He : 1373829
#   - Muhan Chu : 1346862
#   - Haoran Guo : 1346476
#   - Hao Tian : 1342982
#   - Qiurong Li : 1383954
# ===================================================


import pandas as pd
import re
import string
from bs4 import BeautifulSoup
from html import unescape
from elasticsearch import Elasticsearch
from elasticsearch.helpers import scan
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from flask import Response

stop_words = ENGLISH_STOP_WORDS

def clean_text(text):
    text = unescape(text)
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'http\S+|www\S+|https\S+', '', text)
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s]', '', text)
    text = re.sub(r'\d+', '', text)
    tokens = [word for word in text.split() if word not in stop_words]
    return ' '.join(tokens)

def add_time_features(df, time_col='created_at'):
    df[time_col] = pd.to_datetime(df[time_col])
    df['date'] = df[time_col].dt.date
    df['time'] = df[time_col].dt.time
    df['hour'] = df[time_col].dt.hour
    df['weekday'] = df[time_col].dt.day_name()
    df['month'] = df[time_col].dt.month
    df['year'] = df[time_col].dt.year
    return df

def main():
    es = Elasticsearch(
        ["https://elasticsearch-master.elastic.svc.cluster.local:9200"],
        basic_auth=("elastic", "elastic"),
        verify_certs=False
    )

    query_body = {
        "query": {
            "match": {
                "tags": "auspol"
            }
        }
    }

    results = scan(es, index="mastodondata", query=query_body)
    docs = [r["_source"] for r in results]

    if not docs:
        return Response(json.dumps({"status": "no_data_found"}), mimetype="application/json")

    df = pd.DataFrame(docs)
    keep = ["created_at", "sentiment", "text", "tags"]
    df = df[keep].copy()

    df["text_cleaned"] = df["text"].apply(clean_text)
    df = add_time_features(df)

    output_file = "/tmp/auspol_tagged_posts.csv"
    df.to_csv(output_file, index=False)

    return Response(json.dumps({
        "status": "ok",
        "rows": len(df),
        "output_file": output_file
    }), mimetype="application/json")

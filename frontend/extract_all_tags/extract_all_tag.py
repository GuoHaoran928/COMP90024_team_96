import os
import re
import json
import pandas as pd
from html import unescape
from bs4 import BeautifulSoup
from elasticsearch import Elasticsearch
from elasticsearch.helpers import scan
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

stop_words = ENGLISH_STOP_WORDS

def clean_text(text):
    text = unescape(text)
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'http\S+|www\S+|https\S+', '', text)
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s]', '', text)
    text = re.sub(r'\d+', '', text)
    tokens = [w for w in text.split() if w not in stop_words]
    return ' '.join(tokens)

def add_time_features(df, time_col='created_at'):
    df[time_col] = pd.to_datetime(df[time_col], errors='coerce')
    df['date'] = df[time_col].dt.date
    df['hour'] = df[time_col].dt.hour
    df['weekday'] = df[time_col].dt.day_name()
    df['month'] = df[time_col].dt.month
    df['year'] = df[time_col].dt.year
    return df

def main(context): 
    try:
        es = Elasticsearch(
            ["http://elasticsearch-master.elastic.svc.cluster.local:9200"],
            basic_auth=("elastic", "elastic"),
            verify_certs=False
        )

        results = scan(es, index="mastodondata", query={"query": {"match_all": {}}})
        docs = [r["_source"] for r in results]

        if not docs:
            return json.dumps({"message": "No documents found."})

        df = pd.DataFrame(docs)

        if not all(col in df.columns for col in ["created_at", "sentiment", "text", "tags"]):
            return json.dumps({"error": "Missing required fields in documents."})

        df = df[["created_at", "sentiment", "text", "tags"]].copy()
        df["text_cleaned"] = df["text"].apply(clean_text)
        df = add_time_features(df)
        df["tags"] = df["tags"].apply(lambda x: x if isinstance(x, list) else [])
        df = df[df["tags"].apply(len) > 0].explode("tags").reset_index(drop=True)
        df["tag_name"] = df["tags"].apply(lambda t: t.get("name") if isinstance(t, dict) else t)

        return df.head(5).to_json(orient="records")

    except Exception as e:
        return json.dumps({"error": str(e)})
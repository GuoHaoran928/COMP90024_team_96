# ===================================================
# Team Number: 96
# Team Members: Student ID
#   - Dongqiao He : 1373829
#   - Muhan Chu : 1346862
#   - Haoran Guo : 1346476
#   - Hao Tian : 1342982
#   - Qiurong Li : 1383954
# ===================================================

from flask import request, jsonify, make_response
import pandas as pd
from elasticsearch import Elasticsearch
from elasticsearch.helpers import scan
import os

def read_config(key):
    try:
        with open(f"/configs/default/elastic-config/{key}", "r") as f:
            return f.read().strip()
    except:
        return None

def handler():
    es_url = read_config("ES_URL")
    es_user = read_config("ES_USERNAME")
    es_pass = read_config("ES_PASSWORD")
    es_dbs_raw = read_config("ES_DATABASE")

    try:
        import json
        es_dbs = json.loads(es_dbs_raw)
    except:
        es_dbs = [x.strip() for x in es_dbs_raw.split(",")] if es_dbs_raw else []

    return {
        "url": es_url,
        "username": es_user,
        "password": es_pass,
        "databases": es_dbs
    }

# Transform the publishing time of post
def add_time_features(df):
    df['created_at'] = pd.to_datetime(df['created_at'], errors='coerce')
    df['date'] = df['created_at'].dt.date
    df['hour'] = df['created_at'].dt.hour
    df['weekday'] = df['created_at'].dt.day_name()
    df['month'] = df['created_at'].dt.month
    df['year'] = df['created_at'].dt.year
    return df

# Extract auspol-tagged data and prepare for analysis
def extract_auspol_tagged():

    es = Elasticsearch(
        [read_config("ES_URL")],
        basic_auth=(read_config("ES_USERNAME"), read_config("ES_PASSWORD")),
        verify_certs=False
    )
    index = read_config("ES_DATABASE")
    try:
        import json
        index_list = json.loads(index)
    except:
        index_list = [x.strip() for x in index.split(",")] if index else []

    all_docs = []

    for idx in index_list:
        # only extract the auspol documents
        results = scan(
            es,
            index=idx,
            query={"query": {"match": {"tags": "auspol"}}},
            _source=["created_at", "sentiment", "tags"]
        )
        docs = [r["_source"] for r in results]
        all_docs.extend(docs)

    df = pd.DataFrame(all_docs)
    if df.empty:
        return df

    df = df[["created_at", "sentiment", "tags"]].copy()
    df = add_time_features(df)
    return df

# Count average sentiment
def get_sentiment_stats(df, groupby_col=None, top_n=10):
    if groupby_col:
        grouped = df.groupby(groupby_col)["sentiment"].mean().reset_index()
        grouped = grouped.sort_values(by="sentiment", ascending=False).head(top_n)
        grouped.columns = [groupby_col, "average_sentiment"]
        return grouped
    else:
        return pd.DataFrame([{
            "metric": "average_sentiment",
            "value": df["sentiment"].mean()
        }])

def main():
    try:
        data = request.get_json(force=True)
        action = data.get("action", "").lower()
        top_n = int(data.get("top_n", 10))

        df = extract_auspol_tagged()
        # Count the average sentiment in different dimensions
        if df.empty:
            return make_response(jsonify({"message": "No documents with tag 'auspol' found."}), 200)

        if action == "all":
            result_df = get_sentiment_stats(df, None)
        elif action in ["year", "month", "weekday", "hour", "date"]:
            result_df = get_sentiment_stats(df, groupby_col=action, top_n=top_n)
        else:
            return make_response(jsonify({"error": f"Unknown action: {action}"}), 400)

        return make_response(jsonify({"result": result_df.to_dict(orient="records")}), 200)

    except Exception as e:
        import traceback
        tb = traceback.format_exc()
        return make_response(jsonify({"error": str(e), "trace": tb}), 500)

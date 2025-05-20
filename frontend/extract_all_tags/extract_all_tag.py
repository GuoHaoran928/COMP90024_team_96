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

# Extract the features needed for analysis
def extract_all_tagged():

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
        results = scan(
            es,
            index=idx,
            query={"query": {"match_all": {}}},
            _source=["created_at", "tags"]
        )
        docs = [r["_source"] for r in results]
        all_docs.extend(docs)

    df = pd.DataFrame(all_docs)
    df = df[["created_at", "tags"]].copy()
    df = add_time_features(df)

    # One tag, one row of data
    df["tags"] = df["tags"].apply(lambda x: x if isinstance(x, list) else [])
    df = df[df["tags"].apply(lambda x: len(x) > 0)]
    df = df.explode("tags").reset_index(drop=True)
    df["tag_name"] = df["tags"].apply(lambda t: t.get("name") if isinstance(t, dict) else t)
    return df

# Count the number of tags
def get_tag_counts(df, groupby_col=None, top_n=10):
    if groupby_col:
        grouped = df.groupby([groupby_col, 'tag_name']).size().reset_index(name='count')
        top_tags = (
            grouped.groupby(groupby_col, group_keys=False)
            .apply(lambda g: g.nlargest(top_n, 'count'))
            .reset_index(drop=True)
        )
        return top_tags
    else:
        counts = df["tag_name"].value_counts().head(top_n).reset_index()
        counts.columns = ['tag_name', 'count']
        return counts


def main():
    try:
        data = request.get_json(force=True)
        action = data.get("action", "").lower()
        top_n = int(data.get("top_n", 10))

        df = extract_all_tagged()
        # Count the number of tags in different dimensions
        if action == "all":
            result_df = get_tag_counts(df, None, top_n)
        elif action in ["year", "month", "weekday", "hour", "date"]:
            result_df = get_tag_counts(df, groupby_col=action, top_n=top_n)
        else:
            return make_response(jsonify({"error": f"Unknown action: {action}"}), 400)

        return make_response(jsonify({"result": result_df.to_dict(orient="records")}), 200)

    except Exception as e:
        import traceback
        tb = traceback.format_exc()
        return make_response(jsonify({"error": str(e), "trace": tb}), 500)

import pandas as pd
import re
import string
from bs4 import BeautifulSoup
from html import unescape
from elasticsearch import Elasticsearch
from elasticsearch.helpers import scan
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

stop_words = ENGLISH_STOP_WORDS


def clean_text(text): 
    
    text = unescape(text)
    text = re.sub(r'<[^>]+>', '', text)  # Remove HTML tags
    text = re.sub(r'http\S+|www\S+|https\S+', '', text)  # Remove links
    text = text.lower() 
    text = re.sub(r'[^a-z0-9\s]', '', text)  # Remove non-English letters and non-numbers (keep Spaces)
    text = re.sub(r'\d+', '', text)  # Remove the numbers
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


def extract_auspol_tagged():

    es = Elasticsearch(
        ["https://localhost:9200"],
        basic_auth=("elastic", "elastic"),
        verify_certs=False
    )

    # Query all the documents that contain "auspol" in tag.name
    query_body = {
        "query": {
            "match": {
                "tags": "auspol"
            }
        }
    }

    
    results = scan(es, index="mastodondata", query=query_body)

    docs = [r["_source"] for r in results]
    print(f"Total of {len(docs)} documents were extracted.")


    # Convert to a DataFrame
    df = pd.DataFrame(docs)

    # Only retain the key features
    keep = ["created_at", "sentiment", "text", "tags"]
    df = df[keep].copy()

    # Text cleaning
    df["text_cleaned"] = df["text"].apply(clean_text)

    # Add temporal features
    df = add_time_features(df)

    return df


if __name__ == "__main__":
    extract_auspol_tagged()
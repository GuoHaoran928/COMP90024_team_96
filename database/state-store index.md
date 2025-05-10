# State Store Index Mapping

This document describes the configuration and mapping for the `state-store` index in Elasticsearch. This index is used to track the post id of the collected data from Mastodon.

---

## Index Creation Command

```bash
curl -XPUT -k 'https://127.0.0.1:9200/state-store' \
  -H 'Content-Type: application/json' \
  -d '{
    "settings": {
      "number_of_shards": 1,
      "number_of_replicas": 1
    },
    "mappings": {
      "properties": {
        "max_id":    { "type": "keyword" },
        "timestamp": { "type": "date" }
      }
    }
  }' \
  --user 'elastic:elastic' | jq '.'
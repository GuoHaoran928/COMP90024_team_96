# AusSocialdata Index Mapping

This document describes the Elasticsearch index mapping and configuration used for storing post data harvested from Aus.Social.

---

## Index Creation Command

The following `curl` command creates an index named `aussocialdata` with specific settings and mappings:

```bash
curl -XPUT -k 'https://127.0.0.1:9200/aussocialdata' \
  -H 'Content-Type: application/json' \
  -d '{
    "settings": {
      "number_of_shards": 3,
      "number_of_replicas": 1
    },
    "mappings": {
      "properties": {
        "timestamp":          { "type": "date" },
        "source":             { "type": "keyword" },
        "id":                 { "type": "keyword" },
        "created_at":         { "type": "date" },
        "account_id":         { "type": "keyword" },
        "account_username":   { "type": "keyword" },
        "text":               { "type": "text" },
        "note":               { "type": "keyword" },
        "tags":               { "type": "keyword" },
        "sentiment":          { "type": "float" },
        "subjectivity":       { "type": "float" }
      }
    }
  }' \
  --user 'elastic:elastic' | jq '.'

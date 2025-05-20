# ===================================================
# Team Number: 96
# Team Members: Student ID
#   - Dongqiao He : 1373829
#   - Muhan Chu : 1346862
#   - Haoran Guo : 1346476
#   - Hao Tian : 1342982
#   - Qiurong Li : 1383954
# ===================================================

from typing import Any, Dict
from backend.library.Commons import Commons
import requests, logging, json
from datetime import datetime

class SocialPostDocument:
    """Handles Elasticsearch operations for social post documents."""

    def __init__(self, req) -> None:
        self.commons = Commons()
        self.req = req
        self.doc_type = "post"

    def url(self, post_id: str) -> str:
        """Document URL based on post ID."""
        return f'{self.commons.config("ES_URL")}/{self.commons.config("ES_DATABASE")}/_doc/{self.doc_type}_{post_id}'

    def add_fields(self, data: Dict[str, Any], post_id: str) -> Dict[str, Any]:
        """Add metadata fields."""
        data['timestamp'] = datetime.now().isoformat()
        data['id'] = post_id
        data['type'] = self.doc_type
        return data

    def put(self) -> tuple:
        """Insert or update a post."""
        post_id = self.req.headers.get("X-Fission-Params-Postid")
        if not post_id:
            return {"error": "Missing post ID header"}, 400

        get_resp = requests.get(self.url(post_id), verify=False, auth=self.commons.auth())

        params = {}
        if get_resp.status_code == 200:
            json_data = get_resp.json()
            params = {
                "if_seq_no": json_data["_seq_no"],
                "if_primary_term": json_data["_primary_term"]
            }

        put_resp = requests.put(
            self.url(post_id),
            verify=False,
            auth=self.commons.auth(),
            headers={'Content-Type': 'application/json'},
            data=json.dumps(self.add_fields(self.req.json, post_id)),
            params=params
        )
        return put_resp.json(), put_resp.status_code

    def search_by_keyword_online(self, keyword: str) -> str:
        """Search social posts by text keyword."""
        query_body = json.dumps({
            "query": {
                "match": {
                    "text": keyword
                }
            },
            "_source": [
                "timestamp", "source", "created_at", "account_id",
                "account_username", "account_acct", "text"
            ],
            "sort": [{"created_at": {"order": "desc"}}]
        })

        return requests.post(
            f"{self.commons.config('ES_URL')}/{self.commons.config('ES_DATABASE')}/_search",
            verify=False,
            auth=self.commons.auth(),
            headers={'Content-Type': 'application/json'},
            data=query_body
        )

    def search_by_keyword_test(self, keyword: str) -> str:
        """Search social posts by text keyword."""
        query_body = json.dumps({
            "query": {
                "match": {
                    "text": keyword
                }
            },
            "sort": [{"created_at": {"order": "desc"}}]
        })

        return requests.post(
            f"{self.commons.config('ES_URL')}/{self.commons.config('ES_DATABASE')}/_search",
            verify=False,
            auth=self.commons.auth(),
            headers={'Content-Type': 'application/json'},
            data=query_body
        )

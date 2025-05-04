from flask import Request
from types import SimpleNamespace
from backend.library.SocialPostDocument import SocialPostDocument
from backend.library.Commons import Commons
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 构造模拟 request 对象

if __name__ == "__main__":
    # 测试插入方法

    doc_json = SimpleNamespace(
        headers = {
            "X-Fission-Params-Postid": "1234"
        },
        json = {
            "source": "https://mastodon.au",
            "created_at": "2025-04-23T04:11:06.490000+00:00",
            "account_id": "109374428633923171",
            "account_username": "politicalgadgets",
            "account_acct": "politicalgadgets",
            "text": "This is a test social post12345."
        }
    )
    response, status = SocialPostDocument(doc_json).put()

    print("Insert response:")
    print(response)
    print("Status code:", status)


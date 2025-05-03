from flask import Request
from types import SimpleNamespace
from backend.library.SocialPostDocument import SocialPostDocument
from backend.library.Commons import Commons
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
# 构造模拟 request 对象
class FakeRequest:
    def __init__(self):
        self.headers = {
            "X-Fission-Params-Postid": "12345"
        }
        self.json = {
            "source": "https://mastodon.au",
            "created_at": "2025-04-23T04:11:06.490000+00:00",
            "account_id": "109374428633923171",
            "account_username": "politicalgadgets",
            "account_acct": "politicalgadgets",
            "text": "This is a test social post."
        }
from flask import Request
from types import SimpleNamespace
from backend.library.SocialPostDocument import SocialPostDocument
from backend.library.Commons import Commons

# 构造模拟 request 对象
class FakeRequest:
    def __init__(self):
        self.headers = {
            "X-Fission-Params-Postid": "12345"
        }
        self.json = {
            "source": "https://mastodon.au",
            "created_at": "2025-04-23T04:11:06.490000+00:00",
            "account_id": "109374428633923171",
            "account_username": "politicalgadgets",
            "account_acct": "politicalgadgets",
            "text": "This is a test social post."
        }

if __name__ == "__main__":
    # 测试插入方法
    commons = Commons()
    fake_request = FakeRequest()
    doc = SocialPostDocument(commons, fake_request)
    response, status = doc.put()

    print("Insert response:")
    print(response)
    print("Status code:", status)


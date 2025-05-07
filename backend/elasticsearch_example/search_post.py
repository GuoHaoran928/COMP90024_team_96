import requests
import json
from backend.library.Commons import Commons
from backend.library.SocialPostDocument import SocialPostDocument
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

if __name__ == "__main__":
    # 测试 keyword 查询
    response = SocialPostDocument(None).search_by_keyword_test("m orning")

    # 查询数据
    print("Search response:")
    print(json.dumps(response.json(), indent=2))
    print("Status code:", response.status_code)

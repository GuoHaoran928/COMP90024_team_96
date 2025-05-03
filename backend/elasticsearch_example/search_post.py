import requests
import json
from backend.library.Commons import Commons
from backend.library.SocialPostDocument import SocialPostDocument
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

if __name__ == "__main__":
    # 测试 keyword 查询
    commons = Commons()
    fake_request = None  # search_by_keyword 不用 request
    doc = SocialPostDocument(commons, fake_request)

    # 构造查询 JSON 并发送请求
    keyword = "social"
    query_body = doc.search_by_keyword(keyword)

    response = requests.post(
        f"{commons.config('ES_URL')}/{commons.config('ES_DATABASE')}/_search",
        verify=False,
        auth=commons.auth(),
        headers={'Content-Type': 'application/json'},
        data=query_body
    )

    print("Search response:")
    print(json.dumps(response.json(), indent=2))
    print("Status code:", response.status_code)

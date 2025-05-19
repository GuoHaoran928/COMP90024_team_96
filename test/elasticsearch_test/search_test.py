# ===================================================
# Team Number: 96
# Team Members: Student ID
#   - Dongqiao He : 1373829
#   - Muhan Chu : 1346862
#   - Haoran Guo : 1346476
#   - Hao Tian : 1342982
#   - Qiurong Li : 1383954
# ===================================================


import json
from backend.library.SocialPostDocument import SocialPostDocument
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

if __name__ == "__main__":
    response = SocialPostDocument(None).search_by_keyword_test("morning")
    print("Search response:")
    print(json.dumps(response.json(), indent=2))
    print("Status code:", response.status_code)

# ===================================================
# Team Number: 96
# Team Members: Student ID
#   - Dongqiao He : 1373829
#   - Muhan Chu : 1346862
#   - Haoran Guo : 1346476
#   - Hao Tian : 1342982
#   - Qiurong Li : 1383954
# ===================================================

from types import SimpleNamespace
from backend.library.SocialPostDocument import SocialPostDocument
import urllib3

# Disable SSL warning messages
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

if __name__ == "__main__":
    # Mock request data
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

    # Insert the post into the database
    response, status = SocialPostDocument(doc_json).put()

    # Print result
    print("Insert response:")
    print(response)
    print("Status code:", status)

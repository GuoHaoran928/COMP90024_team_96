# ===================================================
# Team Number: 96
# Team Members: Student ID
#   - Dongqiao He : 1373829
#   - Muhan Chu : 1346862
#   - Haoran Guo : 1346476
#   - Hao Tian : 1342982
#   - Qiurong Li : 1383954
# ===================================================

def read_config(key):
    try:
        with open(f"/configs/default/elastic-config/{key}", "r") as f:
            return f.read().strip()
    except:
        return None

def handler():
    es_url = read_config("ES_URL")
    es_user = read_config("ES_USERNAME")
    es_pass = read_config("ES_PASSWORD")
    es_dbs_raw = read_config("ES_DATABASE")

    # 尝试解析 JSON 或逗号分隔字符串
    try:
        import json
        es_dbs = json.loads(es_dbs_raw)
    except:
        es_dbs = [x.strip() for x in es_dbs_raw.split(",")] if es_dbs_raw else []

    return {
        "url": es_url,
        "username": es_user,
        "password": es_pass,
        "databases": es_dbs
    }

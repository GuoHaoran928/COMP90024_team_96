# ===================================================
# Team Number: 96
# Team Members: Student ID
#   - Dongqiao He : 1373829
#   - Muhan Chu : 1346862
#   - Haoran Guo : 1346476
#   - Hao Tian : 1342982
#   - Qiurong Li : 1383954
# ===================================================
import os
from typing import Tuple


class Commons:
    """Provides common configuration and Elasticsearch utility methods."""

    _config_map = {}

    @staticmethod
    def _load_config():
        """Load key-value pairs from config file into _config_map."""
        if Commons._config_map:
            return  # already loaded

        config_path = os.path.join(os.path.dirname(__file__), '../config/elasticsearch.env')
        try:
            with open(config_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        key, value = line.split('=', 1)
                        Commons._config_map[key.strip()] = value.strip()
        except IOError as e:
            raise RuntimeError(f"Failed to read config file: {e}")

    @staticmethod
    def config(k: str) -> str:
        """Read a configuration parameter by key."""
        Commons._load_config()
        return Commons._config_map.get(k, '')

    @staticmethod
    def auth() -> Tuple[str, str]:
        """Get Elasticsearch authentication credentials."""
        return (Commons.config("ES_USERNAME"), Commons.config("ES_PASSWORD"))

    @staticmethod
    def search_url() -> str:
        """Build Elasticsearch search API endpoint URL."""
        return f'{Commons.config("ES_URL")}/{Commons.config("ES_DATABASE")}/_search'

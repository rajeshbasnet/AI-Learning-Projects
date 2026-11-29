import json

from pathlib import Path

from order_investigation_deck.app.clients.opensearch_client import os_client
from order_investigation_deck.app.scripts.resources import (
    INDEX_ALIAS, WRITABLE_ALIAS_KEY, ALIAS_KEY, TEMPLATE_FILE_KEY)

PARENT_PATH = Path(__file__).resolve().parents[2]
CONFIG_DIR = Path(PARENT_PATH) / "configs"


def create_indices() -> None:
    for key, value in INDEX_ALIAS.items():
        if not os_client.indices.exists(index=key):
            # Create index template
            template_path = CONFIG_DIR / value[TEMPLATE_FILE_KEY]
            template_json = json.loads(template_path.read_text(encoding='utf-8'))
            os_client.indices.put_index_template(name=key, body=template_json)

            # Create index
            os_client.indices.create(index=key)

            # Create alias (Writable and Default one)
            os_client.indices.update_aliases(body={
                "actions": [
                    {
                        "add": {
                            "index": f"{key}",
                            "alias": f"{INDEX_ALIAS[key][WRITABLE_ALIAS_KEY]}",
                            "is_write_index": True
                        }
                    },
                    {
                        "add": {
                            "index": f"{key}",
                            "alias": f"{INDEX_ALIAS[key][ALIAS_KEY]}"
                        }
                    }
                ]
            })





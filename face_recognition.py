"""Optional Baidu Face Search integration.

Credentials are intentionally loaded from environment variables so secrets are
never committed to source control.
"""

import base64
import os
from pathlib import Path

from aip import AipFace


def _required_env(name):
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def recognize(image_path):
    """Search an image in the configured Baidu Face group."""
    client = AipFace(
        _required_env("BAIDU_FACE_APP_ID"),
        _required_env("BAIDU_FACE_API_KEY"),
        _required_env("BAIDU_FACE_SECRET_KEY"),
    )
    image = base64.b64encode(Path(image_path).read_bytes()).decode("utf-8")
    group_id = os.getenv("BAIDU_FACE_GROUP_ID", "test")
    return client.search(image, "BASE64", group_id)

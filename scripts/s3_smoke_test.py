from __future__ import annotations

import json
from datetime import datetime, timezone
from io import BytesIO
import sys
from pathlib import Path

# Ensure repo root is on sys.path
sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.utils.storage import get_storage_backend, S3StorageBackend


def main() -> int:
    try:
        storage = get_storage_backend()
        if not isinstance(storage, S3StorageBackend):
            print(json.dumps({
                "ok": False,
                "error": "STORAGE_BACKEND is not 's3'",
            }))
            return 2

        upload_id = "smoke-" + datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
        filename = "health-check.txt"
        body = b"video-editor s3 smoke test: ok\n"

        # Save
        key = storage.save(BytesIO(body), upload_id, filename, user_id="healthcheck")

        # Verify exists
        client = storage._client()
        head = client.head_object(Bucket=storage.bucket, Key=key)
        etag = head.get("ETag")

        # Cleanup
        storage.delete(key)

        print(json.dumps({
            "ok": True,
            "bucket": storage.bucket,
            "region": storage.region,
            "key": key,
            "etag": etag,
        }))
        return 0
    except Exception as e:
        print(json.dumps({"ok": False, "error": str(e)}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())


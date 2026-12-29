import json
import os
from pathlib import Path
import sys
from .core import dispatch


def main():
    try:
        raw = sys.stdin.buffer.read(1_000_001)
        if len(raw) > 1_000_000:
            raise ValueError("Request too large")
        request = json.loads(raw)
        if request.get("schema_version") != "1":
            raise ValueError("Unsupported schema version")
        root = os.environ.get("REPROPILOT_WORKSPACE")
        if root:
            args = request.get("input", {})
            if "path" in args:
                base = Path(root).resolve()
                target = (base / args["path"]).resolve()
                if not target.is_relative_to(base):
                    raise ValueError("Path outside workspace")
                args["path"] = str(target)
        result = {"schema_version":"1","status":"ok","data":dispatch(request)}
    except Exception as exc:
        result = {"schema_version":"1","status":"error","error":str(exc)}
    print(json.dumps(result, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()

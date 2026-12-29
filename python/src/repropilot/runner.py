"""Manual, interactive Docker runner. Never exposed as an agent tool."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import threading
import uuid


def snapshot(root, destination=None):
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Expected directory")
    entries = []
    total = 0
    for base, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d != ".git")
        for d in dirs:
            if (Path(base)/d).is_symlink():
                raise ValueError("Symlinks are forbidden")
        for f in sorted(files):
            p = Path(base)/f
            if p.is_symlink() or not p.is_file():
                raise ValueError("Only regular files are allowed")
            rel = p.relative_to(root)
            size = p.stat().st_size
            total += size
            if total > 100_000_000 or len(entries) >= 5000:
                raise ValueError("Snapshot exceeds limits")
            data = p.read_bytes()
            if len(data) != size:
                raise ValueError("Source changed during snapshot")
            entries.append((str(rel), hashlib.sha256(data).hexdigest()))
            if destination:
                target = Path(destination)/rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
    return hashlib.sha256(json.dumps(entries, ensure_ascii=False).encode()).hexdigest()


def plan(root, image, argv, seconds):
    if not re.fullmatch(r"(?:[a-zA-Z0-9._/-]+@)?sha256:[0-9a-f]{64}", image):
        raise ValueError("Use a locally available image pinned by sha256 digest")
    if (not isinstance(argv, list) or not argv or len(argv) > 100
        or any(not isinstance(x, str) or not x or "\x00" in x or len(x) > 4096 for x in argv)
        or type(seconds) is not int or not 1 <= seconds <= 600):
        raise ValueError("Provide an argument list and timeout from 1 to 600 seconds")
    return {"root":str(Path(root).resolve()),"snapshot":snapshot(root),"image":image,
            "argv":argv,"seconds":seconds,"cpu":1,"memory":"1g","pids":128,
            "network":"none","output_limit":1000000}


def run(p):
    if not os.isatty(0):
        raise ValueError("Execution requires an interactive terminal")
    encoded = json.dumps(p, sort_keys=True, ensure_ascii=False)
    token = hashlib.sha256(encoded.encode()).hexdigest()
    print(encoded, flush=True)
    if input("Type the full plan hash to authorize " + token + ": ").strip() != token:
        raise ValueError("Authorization declined")
    if not shutil.which("docker"):
        raise ValueError("Docker is unavailable")
    name = "repropilot-" + uuid.uuid4().hex
    with tempfile.TemporaryDirectory(prefix="repropilot-") as tmp:
        if snapshot(p["root"], tmp) != p["snapshot"]:
            raise ValueError("Source changed after authorization")
        cmd = ["docker","create","--name",name,"--pull=never","--network=none",
               "--read-only","--cap-drop=ALL","--security-opt=no-new-privileges",
               "--user=65534:65534","--cpus=1","--memory=1g","--memory-swap=1g",
               "--pids-limit=128","--log-driver=none","--tmpfs","/tmp:rw,noexec,nosuid,size=256m",
               "--mount",f"type=bind,src={tmp},dst=/src,readonly","--workdir=/src",
               "--entrypoint",p["argv"][0],p["image"],*p["argv"][1:]]
        # The unprivileged container user must be able to traverse the snapshot.
        for base, dirs, files in os.walk(tmp):
            os.chmod(base, 0o755)
            for f in files:
                os.chmod(Path(base)/f, 0o444)
        proc = None
        try:
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, timeout=30)
            proc = subprocess.Popen(["docker","start","-a",name], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            buf = bytearray()
            total_bytes = [0]
            def drain():
                while chunk := proc.stdout.read(8192):
                    total_bytes[0] += len(chunk)
                    if len(buf) < p["output_limit"]:
                        buf.extend(chunk[:p["output_limit"]-len(buf)])
            reader = threading.Thread(target=drain, daemon=True)
            reader.start()
            timed_out = False
            try:
                proc.wait(timeout=p["seconds"])
            except subprocess.TimeoutExpired:
                timed_out = True
                subprocess.run(["docker","kill",name], timeout=15, check=False, stdout=subprocess.DEVNULL)
                proc.kill()
                proc.wait()
            reader.join(timeout=5)
            if not reader.is_alive():
                proc.stdout.close()
            state = subprocess.run(["docker","inspect","--format","{{.State.ExitCode}}",name],
                                   capture_output=True,text=True,timeout=15,check=True)
            return {"plan_hash":token,"exit_code":int(state.stdout.strip()),"timed_out":timed_out,
                    "output":buf.decode(errors="replace"),"output_limit":p["output_limit"],
                    "output_truncated":total_bytes[0] > len(buf),
                    "captured_sha256":hashlib.sha256(buf).hexdigest()}
        finally:
            if proc is not None and proc.poll() is None:
                proc.kill()
                proc.wait(timeout=5)
            subprocess.run(["docker","rm","-f",name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                           timeout=20,check=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--image", required=True)
    parser.add_argument("--seconds", type=int, default=60)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("argv", nargs=argparse.REMAINDER)
    a = parser.parse_args()
    argv = a.argv[1:] if a.argv[:1] == ["--"] else a.argv
    p = plan(a.root, a.image, argv, a.seconds)
    print(json.dumps(run(p) if a.execute else p, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

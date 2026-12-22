"""Write once per product. Never consult chat recency or output directories."""
import argparse
import hashlib
import json
from pathlib import Path


def fingerprint(data):
    return hashlib.sha256(data).hexdigest()


def freeze(root, files):
    if not files:
        raise ValueError("请先上传最初的原型照片")
    rows = []
    buffers = []
    for i, path in enumerate(files, 1):
        raw = Path(path).read_bytes()
        suffix = next((ext for prefix, ext in [
            (b'\x89PNG\r\n\x1a\n', '.png'), (b'\xff\xd8\xff', '.jpg'),
            (b'RIFF', '.webp')] if raw.startswith(prefix)), None)
        if not suffix or (suffix == '.webp' and raw[8:12] != b'WEBP'):
            raise ValueError("需要 PNG、JPEG 或 WebP 原型照片")
        rows.append({"file": f"{i}{suffix}", "sha256": fingerprint(raw)})
        buffers.append(raw)
    # Exclusive creation prevents a later run from silently re-baselining.
    root.mkdir(parents=True, exist_ok=False)
    for row, data in zip(rows, buffers):
        (root / row["file"]).write_bytes(data)
    (root / "lock.json").write_text(json.dumps(rows, indent=2), encoding="utf8")
    return binding(root, rows)


def binding(root, rows):
    return {"root": str(root.resolve()), "photos": rows}


def verify(lock):
    root = Path(lock["root"])
    try:
        rows = json.loads((root / "lock.json").read_text(encoding="utf8"))
        if not rows or rows != lock["photos"]:
            raise ValueError("原型清单与计划不一致")
        paths = []
        for i, row in enumerate(rows, 1):
            path = root / row["file"]
            if row["file"] not in {f"{i}.jpg", f"{i}.png", f"{i}.webp"} or path.is_symlink():
                raise ValueError("原型路径不正确")
            if fingerprint(path.read_bytes()) != row["sha256"]:
                raise ValueError(f"原型 {i} 已变化，请恢复最初的文件")
            paths.append(path)
        return paths
    except OSError as exc:
        raise ValueError("原型不可读，请恢复最初的照片和 lock.json，禁止使用生成图替代") from exc


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("files", nargs="+", type=Path)
    a = p.parse_args()
    print(json.dumps({"source": freeze(a.folder, a.files)}, ensure_ascii=False, indent=2))

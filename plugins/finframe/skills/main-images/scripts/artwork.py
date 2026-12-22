"""Compose editable SVG posters, or explicitly invoke the optional API adapter."""
import argparse
import base64
import json
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

from workflow import confirm, preset_reference
from series import poster, print_poster
from originals import verify
import io


def compose(folder, plan, destination=None):
    target = destination or folder
    if destination:
        if not all((folder / f"{i}.png").is_file() for i in range(1, len(plan["pages"])+1)):
            raise ValueError("缺少无字底图，无法重新排版。请恢复原底图，不会重新生鱼")
        target.mkdir(parents=True, exist_ok=False)
        (target / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf8")
    for i, page in enumerate(plan["pages"], 1):
        src = folder / f"{i}.png"
        if not src.exists():
            continue
        label = page["label"]
        if plan["style"] in ("S02", "S03", "S04", "S05"):
            svg = poster(i, src, label) if plan["style"] == "S02" else print_poster(i, src, label, plan["style"])
            (target / f"{i}.svg").write_text(svg, encoding="utf8")
            continue
        scale = float(label.get("scale", 1))
        if not 0 < scale <= 1:
            raise ValueError("等比缩放系数应大于 0 且不超过 1")
        size = scale * 1024
        offset_x = float(label.get("image_x", (1024-size)/2))
        offset_y = float(label.get("image_y", (1024-size)/2))
        if not (0 <= offset_x <= 1024-size and 0 <= offset_y <= 1024-size):
            raise ValueError("请让底图完整位于画布内")
        image = base64.b64encode(src.read_bytes()).decode()
        svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">',
               f'<image x="{offset_x}" y="{offset_y}" width="{size}" height="{size}" preserveAspectRatio="xMidYMid meet" href="data:image/png;base64,{image}"/>']
        if label["title"] or label["subtitle"]:
            pos = label["position"]
            x, y, width = 512, 114, 900
            if pos == "left":
                x, y, width = 185, 440, 330
                svg.append('<rect width="370" height="1024" fill="#991900"/>')
            elif pos == "bottom":
                y = 934
                svg.append('<rect y="840" width="1024" height="184" fill="#ffbc00"/>')
            elif plan["style"] == "B1":
                svg.append('<path fill="#bd140d" d="M35 144L128 40 924 16 875 44 988 65 935 139 63 157 95 129Z"/>')
            x, y = int(label.get("x", x)), int(label.get("y", y))
            color = quoteattr(label["color"])
            font = quoteattr(label.get("font", "KaiTi, STKaiti, serif"))
            for text, base, limit in [(label["title"], y, 85), (label["subtitle"], y+60, 36)]:
                if text:
                    size = min(limit, width // len(text))
                    svg.append(f'<text x="{x}" y="{base}" text-anchor="middle" fill={color} '
                               f'font-family={font} font-weight="bold" font-size="{size}">{escape(text)}</text>')
        (target / f"{i}.svg").write_text("\n".join(svg + ["</svg>"]), encoding="utf8")


def generate(folder, plan, token, references, client):
    instructions = confirm(plan, token)
    from finframe.provider import normalize
    from originals import fingerprint
    originals = []
    for path, row in zip(verify(plan["source"]), plan["source"]["photos"]):
        raw = path.read_bytes()
        if fingerprint(raw) != row["sha256"]:
            raise ValueError("原图发生变化")
        originals.append(normalize(io.BytesIO(raw)))
    if len(originals) != len(plan["fish"]):
        raise ValueError("原型数量不匹配")
    jobs = []
    for page, prompt in zip(plan["pages"], instructions):
        images = [originals[n-1] for n in page["originals"]]
        sample = preset_reference(plan["style"], len(jobs)+1)
        if sample:
            images.append(normalize(sample))
        elif page["reference"]:
            images.append(references[page["reference"]-1])
        jobs.append((images, prompt))
    folder.mkdir(parents=True, exist_ok=False)
    (folder / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf8")
    for i, job in enumerate(jobs, 1):
        (folder / f"{i}.png").write_bytes(client.edit(*job))
    compose(folder, plan)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["compose", "analyze", "generate"])
    parser.add_argument("--destination", type=Path, help="本地排版新版本目录")
    parser.add_argument("--plan", type=Path)
    parser.add_argument("--folder", type=Path, default=Path("output"))
    parser.add_argument("--source", type=Path, help="首次锁定时输出的 JSON 文件")
    parser.add_argument("--refs", nargs="+", default=[])
    parser.add_argument("--confirm")
    args = parser.parse_args()
    if args.action != "analyze":
        if not args.plan:
            parser.error("请提供 --plan")
        plan = json.loads(args.plan.read_text(encoding="utf8"))
    if args.action == "compose":
        compose(args.folder, plan, args.destination)
    else:
        from finframe.provider import OpenAI, normalize
        client = OpenAI()
        refs = [normalize(p) for p in args.refs]
        if args.action == "analyze":
            if not args.source:
                parser.error("请提供 --source")
            source = json.loads(args.source.read_text(encoding="utf8"))["source"]
            analysis = client.analyze([normalize(p) for p in verify(source)], refs)
            analysis["source"] = source
            analysis["fish"] = [{"features": s} for s in analysis["fish"]]
            print(json.dumps(analysis, ensure_ascii=False, indent=2))
        else:
            generate(args.folder, plan, args.confirm, refs, client)

"""Host-facing plan builder. No network or third-party imports in the default path."""
import argparse
import hashlib
import json
import random
from pathlib import Path
import sys

from originals import verify
from series import canonical, VISUALS, ROLES

STYLES = {
    "B1": "黑底，主鱼略大，同向错落，疏密有别，顶部红色笔刷白字",
    "A1": "近黑缸景，上下错位反向，金色书法",
    "C1": "暗色沉木，底部细草，横游错位，金色标题",
    "D1": "深灰背景，单鱼展鳍，突出真实比例，金色标题",
    "E1": "蓝绿虚化水体，同向侧身，自然虹彩，金色标题",
    "F1": "黑砂沉木低机位，主体错落，金字红底条",
    "G1": "左侧红色文字区，右侧深色分层展示，白字",
    "H1": "绿草缸，前后景虚实分层，同向游动，金字红底条",
    "I1": "陶罐与水草，日常缸灯，对角线，底部黄条黑字",
}
UNKNOWN = {"", "不知道", "跳过", "未知", "不确定"}


def known(value):
    return value.strip() if value and value.strip() not in UNKNOWN else ""


def questions(data):
    if not data.get("fish"):
        return ["请上传目标鱼照片，可同时上传风格参考。"]
    pending = []
    for i, fish in enumerate(data["fish"], 1):
        if not fish.get("features"):
            return [f"请先查看原型{i}并记录可见特征，无法查看请要求重传。"]
        if "name" not in fish and "name" not in data:
            pending.append(f"原型{i}是什么鱼？可填商品名或跳过")
        if "sex" not in fish:
            pending.append(f"原型{i}是公鱼、母鱼、混合还是不知道？")
    if "display" not in data:
        pending.append("封面如何展示？单鱼 / 双鱼 / 自然错落 / 自动 / 跳过")
    if not data.get("refs") and "style" not in data:
        pending.append("选择 S01 墨黑朱书、S02 青缸鎏金、S03 橘色跳岛、S04 青柠印刷室、S05 胶片拼贴、其他编号或自动轮换？")
    if "copy" not in data:
        pending.append("有什么已确认的卖点？可自填或跳过")
    return pending[:3]


def build(data):
    pending = questions(data)
    if pending:
        return {"questions": pending}
    source = data.get("source")
    if not source or len(verify(source)) != len(data["fish"]):
        raise ValueError("请先锁定原型，按照片顺序填写 fish，每张一项")
    refs = data.get("refs", [])
    style = canonical(known(data.get("style"))) or ("参考" if refs else "自动")
    if style == "自动":
        fresh = [s for s in STYLES if s not in data.get("recent", [])[-4:]]
        style = random.choice(fresh) if data.get("recent") else "B1"
    if style == "参考" and not refs:
        raise ValueError("请补充风格参考图")
    fish = data["fish"]
    ids = list(range(1, len(fish)+1))
    sexes = {f.get("sex") for f in fish}
    compare = data.get("compare_sexes", False) and {"公鱼", "母鱼"} <= sexes
    roles = ["商品封面", "公母分区对比" if compare else "自然缸景展示",
             "单鱼侧身体态", "另一角度与自然活动", "白底单鱼"]
    if style in VISUALS:
        roles = ROLES.copy()
    if style in ("S03", "S04"):
        roles[1:4] = ["斜切三景", "互动海报", "品种档案"]
        if style == "S04":
            roles[1:3] = ["撕纸三景", "双鱼互动"]
    if style == "S05":
        roles[1:4] = ["满版缸景", "双鱼互动", "竖版胶片档案"]
    roles[1:4] = data.get("middle") or roles[1:4]
    if len(roles) != 5:
        raise ValueError("需要三个中间页主题")
    title = known(data.get("title", data.get("name")))
    notes = known(data.get("notes"))
    pages = []
    for i, role in enumerate(roles):
        default = [1] if i in ((0, 3, 4) if style in ("S03", "S04") else (2, 4)) else ids
        if style == "S05":
            default = [1] if i == 4 else ids
        selected = data.get("subjects", {}).get(str(i+1), default)
        if not selected or any(type(n) != int or n not in ids for n in selected):
            raise ValueError("原型编号超出范围")
        if i == 4 and len(selected) != 1:
            raise ValueError("白底图只能选一个原型")
        ref = i+1 if i < len(refs) else None
        if style != "参考" or i == 4:
            ref = None
        visual = refs[ref-1] if ref else STYLES.get(style, style)
        if style == "参考" and not ref:
            visual = "仅延续参考色调与光感，按本页主题重新构图。" + refs[0]
        if style in VISUALS and i < 4:
            visual = VISUALS[style][i]
        if i == 4:
            visual = "纯白背景，一条代表鱼，完整侧身居中，保留透明鳍，无字无饰"
        layout = {"title": title, "subtitle": known(data.get("copy")),
                  "position": {"G1":"left","I1":"bottom"}.get(style,"top"),
                  "color": "#ffffff" if style in ("B1","G1","参考") else "#ffdb85"}
        if style == "I1":
            layout["color"] = "#151515"
        if i:
            layout.update(title="", subtitle="")
        if style == "S01":
            layout["color"] = ["#e61b12","#ffffff","#ffdb85","#ae1916","#000000"][i]
        if style in VISUALS and 0 < i < 4:
            layout["title"] = (title+"介绍") if i == 2 else role
        if style in ("S03", "S04"):
            layout.update(title=title if i != 4 else "", color="#090909")
            if style == "S04":
                layout.update(color="#47006e", position=["top", "top", "upper right", "top", "top"][i])
            if i == 3:
                layout["subtitle"] = "品种档案"
        if style == "S02" and not i:
            layout["position"] = "left"
        if style == "S05" and i < 4:
            layout.update(title=title, color="#ffe83c" if i < 2 else "#101010",
                          position=["top left", "bottom", "upper right", "right"][i])
            if i == 3:
                layout["subtitle"] = "品种档案"
        if i != 4:
            layout.update(data.get("labels", {}).get(str(i+1), {}))
        pages.append(dict(role=role, originals=selected, reference=ref, visual=visual, label=layout))
    return dict(source=source, style=style, name=known(data.get("name")), fish=fish, display=known(data["display"]) or "按原型自然展示",
                notes=notes, pages=pages)


def preset_reference(style, index):
    """Only the first four pages use the installed layout examples."""
    if style in VISUALS and 1 <= index <= 4:
        path = Path(__file__).resolve().parents[1] / "references" / style / f"{index}.jpg"
        if not path.is_file():
            raise FileNotFoundError(f"缺少风格参考，请重新安装完整插件：{path}")
        return str(path)
    return None


def title_job(style, label):
    """Request lettering separately so a rename never needs another fish image."""
    title = label["title"]
    if not title or title == "迷你鹦鹉" or style not in VISUALS:
        return None
    if style == "S01" and (label["position"] != "top" or {"font", "x", "y"} & label.keys()):
        return None
    box, design = {
        "S01": ([68, 7, 888, 185], "朱红飞白毛笔书法，笔锋凌厉，横排"),
        "S02": ([72, 70, 170, 770], "米金色粗宋体，单列从上向下竖排"),
        "S03": ([24, 18, 535, 472], "纯黑厚重几何切角字，紧凑两行，上宽下窄"),
        "S04": ([10, 5, 1178, 350], "深紫超粗丝印字，单行向右上扬，左高右低逐字收小"),
        "S05": ([14, 8, 906, 250], "漫画切角超粗字，奶黄到柠黄渐变，黑描边和右下厚黑立体阴影，单行右倾，左大右小，字脚错落"),
    }[style]
    key = hashlib.sha256(title.encode()).hexdigest()[:16]
    return dict(file=f"title-{style}-{key}.png", box=box, transparent_background=True,
                prompt=f"仅借鉴参考图鱼名的笔画、字重、字距、轮廓、透视和占比。单独制作艺术字「{title}」，"
                       f"{design}。字组宽高比约{box[2]}:{box[3]}，按字数重新设计笔画。"
                       "透明背景，保留完整笔锋和阴影，无鱼、底板、装饰或其他文字。")


def prompts(plan):
    for i, page in enumerate(plan["pages"]):
        profiles = []
        for n in page["originals"]:
            f = plan["fish"][n-1]
            profiles.append(" ".join(filter(None, [known(f.get("name", plan.get("name"))), known(f.get("sex")), f["features"]])))
        extra = "最后一张仅参考构图、背景和光线，不能借用鱼体或文字。" if page["reference"] else ""
        if preset_reference(plan["style"], i+1):
            extra = "最后一张是该页版式样图，只借鉴配色、背景、构图和装饰。保留文字区域留白，禁止复制样图的鱼、文字和标志。"
        label = page["label"]
        space = f"在{label['position']}预留标题空区。" if label["title"] or label["subtitle"] else ""
        yield (f"制作一张方形观赏鱼电商无字底图。主题 {page['role']}。"
               f"前{len(profiles)}张原型依次为{profiles}。{extra}"
               "只以原始照片为鱼体依据，锁定长宽比、头身比例、眼嘴、花纹、鳍形及发色。仅等比例缩放，不拉伸，不标公母。"
               "自然水族摄影，半透明鱼鳍，合理景深，避免塑料感、霓虹光、复制排队、畸形。"
               f"视觉方向 {page['visual']}。仅参考视觉，禁止生成文字、标志、水印和承诺。"
               + (plan["display"] if i == 0 else "") + space + (plan["notes"] if i != 4 else ""))


def digest(plan):
    return hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()[:12]


def confirm(plan, token):
    if "pages" not in plan or token != digest(plan):
        raise ValueError("方案未完成或有变动，需要重新确认")
    paths = verify(plan["source"])
    for page in plan["pages"]:
        ids = page["originals"]
        if not ids or any(type(n) != int or not 1 <= n <= len(paths) for n in ids):
            raise ValueError("原型编号无效")
    return list(prompts(plan))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("--confirm", help="用户确认后传入计划编号，输入文件为计划 JSON")
    args = parser.parse_args()
    obj = json.loads(args.file.read_text(encoding="utf8"))
    if args.confirm:
        instructions = confirm(obj, args.confirm)
        paths = verify(obj["source"])
        result = [{"originals": [str(paths[n-1]) for n in page["originals"]],
                   "preset_reference": preset_reference(obj["style"], index),
                   "style_reference": page["reference"], "prompt": prompt}
                  for index, (page, prompt) in enumerate(zip(obj["pages"], instructions), 1)]
        job = title_job(obj["style"], obj["pages"][0]["label"])
        if job:
            result[0]["title_job"] = job
    else:
        result = build(obj)
        if "pages" in result:
            print("计划编号", digest(result), file=sys.stderr)
    print(json.dumps(result, ensure_ascii=False, indent=2))

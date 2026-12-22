"""Stable full-set presets; layout uses a uniform scale for each photo."""
from xml.sax.saxutils import escape
from base64 import b64encode

NAMES = {"S01":"墨黑朱书", "S02":"青缸鎏金", "S03":"橘色跳岛", "S04":"青柠印刷室", "S05":"胶片拼贴"}
ROLES = ["商品封面", "五格相册", "品种介绍", "店铺服务", "白底单鱼"]
VISUALS = {
    "S05": ["黑纸湖蓝网点，白边主鱼左中占七成宽，右侧两张斜胶片，底部全景，左上22%与左下15%留空",
            "满版水草缸，主鱼靠右，其他鱼远近错落，顶部胶片齿孔，底部18%黑色撕纸留白",
            "湖蓝网点与白水花，白边双鱼左上右下相向，右上及左下各留空四成宽",
            "左侧60%竖排黑胶片，两个镜头分别为完整侧身和自然近景，右侧40%暖白纸完全留空"],
    "S04": ["青柠绿纸面、深紫网点水波，暖白剪纸边单鱼居中，上下分别留空26%和18%",
            "暖白撕纸拼贴，左侧近景、右上侧身、右下环境，青柠胶带与紫色网点，顶部留空20%",
            "深紫纸面青柠半调涟漪，白边双鱼左上右下相向，右上及左下留空",
            "青柠绿丝印网点与暖白撕纸，单鱼完整置于画面高度19%至64%，上下留空"],
    "S03": ["鲜橙底斜向象牙白椭圆，单鱼完整居右，左上45%及左下留空",
            "橙色斜线分隔三景，左下近景，右上侧身，右下环境，左上六成宽三成高奶白留空",
            "橙底奶白曲线，三鱼大小朝向错落，顶端三成及左下两成留空",
            "中央横幅单鱼水景，鱼完整位于画面高度17%至57%，顶部和底部留空"],
    "S01": ["黑底五鱼略错落，朱红书法标题，米金绿双色底条", "黑底金线五格相册，顶部留白",
            "金色标题，深绿缸景上图下表", "米白红字服务卡，横幅缸景"],
    "S02": ["单鱼向右，深青水草背景，左侧留竖排金字区", "深青底五格相册，米金细线",
            "横幅双鱼缸景，下方米白品种卡", "深青与米白双栏服务卡，单鱼横幅"]
}


def canonical(style):
    return next((k for k,v in NAMES.items() if v == style), style)


def poster(index, src, label):
    dark, gold, cream = "#052f31", "#f5d597", "#fff7e5"
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1200" viewBox="0 0 1200 1200">']
    def rect(x,y,w,h,c):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
    def text(x,y,s,n,c=cream,serif=False):
        if not s:
            return
        family = "Noto Serif CJK SC,serif" if serif else "Noto Sans CJK SC,sans-serif"
        out.append(f'<text x="{x}" y="{y}" fill="{c}" font-family="{family}" font-weight="700" font-size="{n}">{escape(s)}</text>')
    def photo(x,y,w,h):
        # Optional source crop is in native pixel coordinates for approved flat artwork.
        crop = label.get("crop")
        data = b64encode(src.read_bytes()).decode()
        if crop:
            _, _, cw, ch = map(int, crop)
            ratio = min(w / cw, h / ch)
            x, y = x + (w - cw * ratio)/2, y + (h - ch * ratio)/2
            w, h = cw * ratio, ch * ratio
            out.append(f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{" ".join(map(str,map(int,crop)))}" overflow="hidden">')
            out.append(f'<image width="{int(label["native"])}" height="{int(label["native"])}" href="data:image/png;base64,{data}"/></svg>')
        else:
            out.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet" href="data:image/png;base64,{data}"/>')
    title, sub = label["title"], label["subtitle"]
    rows = label.get("rows", [])
    rect(0,0,1200,1200,dark)
    if index == 1:
        rect(48,56,4,787,gold)
        for j,ch in enumerate(title):
            n = min(154, 780//len(title))
            text(78,70+n+j*(n+25),ch,n,gold,True)
        text(306,145,sub,53,cream)
        rect(302,194,848,2,gold)
        photo(278,230,890,600)
        rect(0,897,1200,303,cream)
        text(60,1008,label.get("headline"),70,dark,True)
        text(60,1130,label.get("footer"),48,dark)
        rect(858,937,280,222,"#a43423")
        for j,line in enumerate(label.get("badge",[])[:2]):
            text(912,1028+j*88,line,72,cream,True)
    elif index == 2:
        text(44,99,title,74,gold,True)
        text(616,92,sub,39)
        rect(35,142,1130,2,gold)
        photo(37,166,1126,1010)
    elif index in (3,4):
        text(53,111,title,76,gold,True)
        text(822,101,sub,38)
        photo(45,158,1110,558)
        rect(0,745,1200,455,cream)
        for j,(heading,value) in enumerate(rows[:4]):
            y = 762+j*(420//len(rows))
            height = 420//len(rows)-12
            rect(48,y,308,height,dark)
            text(94,y+height//2+17,heading,48,gold,True)
            text(413,y+height//2+16,value,48,dark)
    else:
        rect(0,0,1200,1200,"white")
        photo(0,0,1200,1200)
    return '\n'.join(out+['</svg>'])


def print_poster(index, src, label, style):
    orange, cream, ink = "#ff5b00", "#fff8ea", "#090909"
    image = b64encode(src.read_bytes()).decode()
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 1200" width="1200" height="1200">',
             f'<image width="1200" height="1200" preserveAspectRatio="xMidYMid meet" href="data:image/png;base64,{image}"/>']

    def block(x, y, width, height, color):
        parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{color}"/>')

    def line(x, y, value, width, size, color=None):
        color = color or ink
        if value:
            size = min(size, width // len(value))
            parts.append(f'<text x="{x}" y="{y}" font-family="Noto Sans CJK SC,sans-serif" '
                         f'font-size="{size}" font-weight="900" fill="{color}">{escape(value)}</text>')

    title, sub = label["title"], label["subtitle"]
    lime = style == "S04"
    if style == "S05":
        yellow, cyan = "#ffe83c", "#20eaf3"
        split = (len(title)+1)//2
        if index == 1:
            line(32, 211, title, 868, 200, yellow)
            if sub:
                block(22, 1030, 690, 137, yellow)
                line(44, 1132, sub, 646, 83)
        elif index == 2:
            line(33, 1152, title, 727, 164, yellow)
            if sub:
                block(801, 1031, 371, 124, cyan)
                line(817, 1126, sub, 339, 78)
        elif index == 3:
            line(740, 266, title[:split], 430, 208)
            line(740, 480, title[split:], 430, 208)
            if sub:
                block(50, 923, 625, 196, yellow)
                line(75, 1073, sub, 575, 135)
        elif index == 4:
            block(730, 0, 470, 1200, cream)
            line(766, 188, title[:split], 397, 174)
            line(766, 378, title[split:], 397, 174)
            if sub:
                block(761, 418, 409, 95, cyan)
                line(783, 491, sub, 364, 73)
            for j, (heading, value) in enumerate(label.get("rows", [])[:2]):
                y = 550+j*305
                block(763, y, 288, 70, yellow)
                line(780, y+55, heading, 254, 52)
                for k, item in enumerate(value.split("\n", 1)):
                    line(774, y+158+92*k, item, 390, 82)
        return "\n".join(parts + ["</svg>"])
    if lime:
        orange, cream, ink = "#ceff00", "#fff9ef", "#47006e"
        if index == 1:
            line(26, 249, title, 1140, 245, ink)
            for j, item in enumerate(sub.split("\n", 1)):
                x = 35 + 600*j
                if j:
                    block(x-15, 1020, 558, 151, cream)
                line(x, 1137, item, 525, 122, ink)
        elif index == 2:
            line(20, 173, title, 764, 177, ink)
            if sub:
                block(798, 35, 388, 154, orange)
                line(813, 145, sub, 355, 85, ink)
        elif index == 3:
            split = (len(title)+1)//2
            line(650, 222, title[:split], 515, 230, orange)
            line(690, 470, title[split:], 475, 224, orange)
            if sub:
                block(32, 935, 603, 222, cream)
                line(53, 1098, sub, 561, 135, ink)
    if not lime and index == 1:
        split = (len(title)+1)//2 if len(title)>2 else len(title)
        line(25, 218, title[:split], 493, 225)
        line(25, 440, title[split:], 445, 210)
        for j, item in enumerate(sub.split("\n", 1)):
            line(28, 1080+j*88, item, 490, 75)
    elif not lime and index == 2:
        line(28, 193, title, 680, 175)
        line(30, 308, sub, 454, 93)
    elif index == 3:
        line(26, 293, title, 860, 280)
        line(32, 1140, sub, 700, 158)
    elif index == 4:
        block(0, 0, 1200, 200, cream if lime else orange)
        line(35, 150, title, 720, 148)
        if sub:
            block(799, 45, 364, 110, ink)
            line(831, 124, sub, 301, 70, cream)
        block(0, 780 if lime else 684, 1200, 420 if lime else 516, cream)
        rows = label.get("rows", [])[:2]
        if len(rows) == 2:
            block(598, 800 if lime else 724, 4, 360 if lime else 425, ink)
        for j, (heading, value) in enumerate(rows):
            x = 41 + j*600
            if lime:
                block(x, 795, 360, 80, ink)
                line(x+15, 858, heading, 330, 65, cream)
                for k, item in enumerate(value.split("\n", 1)):
                    if k:
                        block(x, 1153, 501, 19, orange)
                    line(x, 996+k*132, item, 503, 115, ink)
                continue
            block(x, 750, 56, 56, orange)
            line(x+76, 804, heading, 435, 60)
            for k, item in enumerate(value.split("\n", 1)):
                line(x, 969+k*160, item, 512, 123, ink if not k else "#e74b00")
    return "\n".join(parts + ["</svg>"])

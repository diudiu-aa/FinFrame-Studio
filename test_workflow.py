import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).parent / "plugins/finframe/skills/main-images/scripts"))
from PIL import Image
from originals import freeze, verify
from finframe.provider import normalize
import workflow as w
from artwork import generate, compose


class Tests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        files = [self.root / "a.png", self.root / "b.png"]
        for path, color in zip(files, ["red", "blue"]):
            Image.new("RGB", (20, 12), color).save(path)
        self.photos = [normalize(path) for path in files]
        self.lock = freeze(self.root / "originals", files)
        self.data = dict(source=self.lock, name="测试鱼", fish=[dict(features="银身", sex="公鱼"),
                         dict(features="短尾", sex="母鱼")], display="自动", copy="A&B")

    def test_missing(self):
        del self.data["fish"][1]["sex"]
        self.data["style"] = "B1"
        self.assertEqual(w.questions(self.data), ["原型2是公鱼、母鱼、混合还是不知道？"])
        self.data["fish"][1]["sex"] = "跳过"
        plan = w.build(self.data)
        self.assertNotIn("公母分区", plan["pages"][1]["role"])
        self.assertNotIn("跳过", w.confirm(plan, w.digest(plan))[0])

    def test_changed(self):
        plan = w.build(dict(self.data, style="B1"))
        token = w.digest(plan)
        plan["display"] = "双鱼"
        client = Mock()
        with self.assertRaises(ValueError):
            generate(Path("."), plan, token, [], client)
        client.edit.assert_not_called()

    def test_styles(self):
        for style in w.STYLES:
            plan = w.build(dict(self.data, style=style))
            self.assertIn(w.STYLES[style], next(w.prompts(plan)))
        self.assertNotEqual("B1", w.build(dict(self.data, style="自动", recent=["B1"]))["style"])

    def test_routing(self):
        plan = w.build(dict(self.data, refs=["红刷", "缸景"], subjects={"5":[2]}))
        client = Mock()
        client.edit.return_value = b"test fixture"
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "output"
            generate(out, plan, w.digest(plan), [b"x", b"y"], client)
            calls = client.edit.call_args_list
            self.assertEqual(len(calls), 5)
            self.assertEqual(calls[1].args[0], self.photos + [b"y"])
            self.assertEqual(calls[-1].args[0], self.photos[1:])
            self.assertIn("纯白", calls[-1].args[1])
            self.assertEqual(len(list(out.glob("*.svg"))), 5)
            self.assertIn("A&B", "".join(ElementTree.parse(out/"1.svg").getroot().itertext()))

    def test_revisions(self):
        plan = w.build(dict(self.data, style="B1"))
        client = Mock()
        client.edit.return_value = b"generated fixture"
        (self.root / "a.png").unlink()
        for i in range(6):
            plan["display"] = str(i)
            generate(self.root / str(i), plan, w.digest(plan), [], client)
        self.assertEqual(client.edit.call_count, 30)
        for call in client.edit.call_args_list:
            self.assertEqual(call.args[0], self.photos[:len(call.args[0])])

    def test_replace_and_missing(self):
        plan = w.build(dict(self.data, style="B1"))
        a, b = verify(self.lock)
        with self.assertRaises(FileExistsError):
            freeze(a.parent, [b])
        a.write_bytes(b.read_bytes())
        client = Mock()
        for _ in range(2):
            with self.assertRaises(ValueError):
                generate(self.root/"run", plan, w.digest(plan), [], client)
            a.unlink(missing_ok=True)
        client.edit.assert_not_called()

    def test_layout_only(self):
        plan = w.build(dict(self.data, style="B1"))
        client = Mock()
        client.edit.return_value = b"base"
        out = self.root / "run"
        generate(out, plan, w.digest(plan), [], client)
        old = (out / "1.svg").read_bytes()
        plan["pages"][0]["label"].update(title="修改标题", scale=0.75, x=480)
        verify(self.lock)[0].unlink()
        compose(out, plan, self.root/"v2")
        self.assertEqual(client.edit.call_count, 5)
        self.assertEqual(old, (out / "1.svg").read_bytes())
        self.assertEqual((out / "1.png").read_bytes(), b"base")
        svg = (self.root / "v2/1.svg").read_text()
        self.assertIn("修改标题", svg)
        self.assertIn('width="768.0" height="768.0"', svg)

    def test_named_presets(self):
        for code, name in [("S01", "墨黑朱书"), ("S02", "青缸鎏金")]:
            plan = w.build(dict(self.data, style=name, recent=[code]))
            self.assertEqual(plan, w.build(dict(self.data, style=code)))
            self.assertEqual(plan["style"], code)
            self.assertEqual(plan["pages"][4]["role"], "白底单鱼")
            self.assertIn("五格", plan["pages"][1]["visual"])

    def test_orange(self):
        data = dict(self.data, style="橘色跳岛", recent=["S03"],
                    labels={"4": {"rows": [["饲养", "甲&乙\n丙"]]}})
        plan = w.build(data)
        self.assertEqual(plan, w.build(dict(data, style="S03")))
        self.assertEqual([p["role"] for p in plan["pages"]],
                         ["商品封面", "斜切三景", "互动海报", "品种档案", "白底单鱼"])
        for i in range(1, 6):
            Image.new("RGB", (20, 20)).save(self.root / f"{i}.png")
        compose(self.root, plan)
        for i in range(1, 6):
            svg = ElementTree.parse(self.root / f"{i}.svg")
            self.assertIsNotNone(svg.find("{*}image"))
            if i == 4:
                self.assertIn("甲&乙", list(svg.getroot().itertext()))
            if i == 5:
                self.assertIsNone(svg.find("{*}text"))

    def test_lime(self):
        data = dict(self.data, style="青柠印刷室", recent=["S04"],
                    labels={"4": {"rows": [["栏目", "甲\n乙"]]}})
        plan = w.build(data)
        self.assertEqual(plan, w.build(dict(data, style="S04")))
        self.assertEqual([p["role"] for p in plan["pages"]],
                         ["商品封面", "撕纸三景", "双鱼互动", "品种档案", "白底单鱼"])
        for i in range(1, 6):
            Image.new("RGB", (20, 20)).save(self.root / f"{i}.png")
        compose(self.root, plan)
        plan["pages"][0]["label"]["title"] = "新版&标题"
        compose(self.root, plan, self.root / "edited")
        for i in range(1, 6):
            a = ElementTree.parse(self.root / f"{i}.svg")
            b = ElementTree.parse(self.root / "edited" / f"{i}.svg")
            self.assertEqual(a.find("{*}image").get("href"), b.find("{*}image").get("href"))
            if i == 1:
                self.assertIn("新版&标题", list(b.getroot().itertext()))
            if i == 4:
                self.assertIn("乙", list(b.getroot().itertext()))
            if i == 5:
                self.assertIsNone(b.find("{*}text"))
    def test_film(self):
        data = dict(self.data, style="胶片拼贴", recent=["S05"],
                    labels={"4": {"rows": [["栏目", "甲\n乙"]]}})
        plan = w.build(data)
        self.assertEqual(plan, w.build(dict(data, style="S05")))
        self.assertEqual([p["role"] for p in plan["pages"]],
                         ["商品封面", "满版缸景", "双鱼互动", "竖版胶片档案", "白底单鱼"])
        for i in range(1, 6):
            Image.new("RGB", (20, 20)).save(self.root / f"{i}.png")
        compose(self.root, plan)
        plan["pages"][0]["label"]["title"] = "新版&标题"
        compose(self.root, plan, self.root / "edited")
        for i in range(1, 6):
            a = ElementTree.parse(self.root / f"{i}.svg")
            b = ElementTree.parse(self.root / "edited" / f"{i}.svg")
            self.assertEqual(a.find("{*}image").get("href"), b.find("{*}image").get("href"))
            if i == 1:
                self.assertIn("新版&标题", list(b.getroot().itertext()))
            if i == 4:
                self.assertIn("乙", list(b.getroot().itertext()))
            if i == 5:
                self.assertIsNone(b.find("{*}text"))

    def test_bundled_references(self):
        for code in ("S01", "S02", "S03", "S04", "S05"):
            plan = w.build(dict(self.data, style=code))
            client = Mock()
            client.edit.return_value = b"fixture"
            generate(self.root / code, plan, w.digest(plan), [], client)
            for index, call in enumerate(client.edit.call_args_list, 1):
                expected = [self.photos[n-1] for n in plan["pages"][index-1]["originals"]]
                if index < 5:
                    path = Path(w.preset_reference(code, index))
                    self.assertEqual(path.parent.name, code)
                    self.assertEqual(path.name, f"{index}.jpg")
                    expected.append(normalize(path))
                    self.assertIn("版式样图", call.args[1])
                self.assertEqual(call.args[0], expected)

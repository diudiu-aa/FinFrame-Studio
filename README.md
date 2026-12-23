# FinFrame Studio

观赏鱼商品主图插件。首版目标宿主是支持本地插件市场的 **Codex**。只制作主图。无需建站、部署或创建自定义 GPT。

## 先看五套效果

[下载 main 分支 ZIP](https://github.com/diudiu-aa/FinFrame-Studio/archive/refs/heads/main.zip)。安装后，在支持插件和图片输入输出的 Codex 新会话里附上自己的原型照，发送「使用 FinFrame，选 S05 胶片拼贴，先给我看封面方案」。也可直接说中文风格名。按提问补充信息，确认后才开始制作。

**S01 墨黑朱书**

![墨黑朱书](plugins/finframe/skills/main-images/references/S01.jpg)

**S02 青缸鎏金**

![青缸鎏金](plugins/finframe/skills/main-images/references/S02.jpg)

**S03 橘色跳岛**

![橘色跳岛](plugins/finframe/skills/main-images/references/S03.jpg)

**S04 青柠印刷室**

![青柠印刷室](plugins/finframe/skills/main-images/references/S04.jpg)

**S05 胶片拼贴**

![胶片拼贴](plugins/finframe/skills/main-images/references/S05.jpg)

以上为已有的 AI 设计样例。固定套系前四页分别附带对应版式图，白底页只用你的原型。卖点、品种资料和商家承诺需重新确认。样例用于指导构图，实际鱼体、艺术字、光线和位置会随模型与字体变化。下载后不会自动获得生图权限，也不保证每次与样例完全相同。

## 下载后安装

获取包含本次变更的仓库副本并解压，保留隐藏目录 .agents 和 .codex-plugin。需要已配置的 Codex、支持 plugin 命令的版本和 Python 3.10+。在解压后的项目根目录打开终端，以下适用于 Bash。

    codex plugin marketplace add "$PWD"
    codex plugin add finframe@finframe-studio
    codex plugin list --marketplace finframe-studio --json

检查 installed 和 enabled 均为 true。保留解压目录作为本地市场源。若 codex plugin --help 不支持这些子命令，此安装流程不适用。

重新打开 Codex 会话，选择已安装的 FinFrame 插件或其 main-images 技能（具体入口随客户端变化），发送「使用 FinFrame 制作观赏鱼主图」。附上目标鱼照片，可附其他鱼的主图作为风格参考。CLI 可在支持时用 codex -i fish.jpg -i cover.jpg "使用 FinFrame 制作主图，第一张是原型，第二张是参考"。按问题回答即可。先确认封面或整套，检查图中花纹、公母和文字，再决定是否重做。

识图与绘图依赖宿主提供的模型、工具、权限和额度。安装插件不会开通这些能力。若宿主无法读取附件或没有图像生成工具，工作流应停在相应步骤并说明原因。聊天中的确认由技能指令约束，计划编号覆盖计划和原型清单，每次重绘额外核对照片 SHA-256。插件不提供独立权限系统、跨会话记忆或自动验真。图片会交给当前宿主处理，请使用有权使用的素材。

## 交付边界

- 在 Linux Codex CLI 0.172.0-alpha.2 临时配置中测试过本地市场注册、安装、启用状态和缓存脚本。未验证新会话实际调用技能、弹出选项界面、模型忠实执行、真实识图和生图。默认用聊天编号选项。
- 普通 ChatGPT 聊天是否开放兼容的插件导入、发布、迁移及权限接口尚未验证。不能保证从 GitHub 链接或 ZIP 直接安装。自定义 GPT 停用时间和例外未独立核实，本项目不依赖其可用性。Codex 的插件包与 ChatGPT 插件分发资格是两回事。
- 仅供查看流程，可把 [技能正文](plugins/finframe/skills/main-images/SKILL.md) 发给具备看图和生图能力的聊天宿主，用于讨论需求；缺少脚本时无法进行原型锁校验和出图。仅影响当前对话，不能安装插件。
- 除五套固定风格外，另有九种跨鱼种文字规则，不包含参考商家的图、标识或经营承诺。可上传新参考。艺术字通过 SVG 文本及本地字体呈现，通用风格默认仅封面有字，固定套系另有每页布局。图层仅分底图与文字装饰，不提供逐鱼抠图。文字位置、文案、字体和颜色可改 plan.json 的 pages 各项 label 后重新 compose。注意不指定 --destination 时同名 SVG 会被覆盖。
- 素材、brief.json、plan.json 和成图请放在已忽略的 output/ 下。不要提交密钥或私人图片。

## 原型锁与排版修订（0.2.0）

每件商品保留一个持久目录。首次选择用户原图后将文件逐字节归档，并保存路径、顺序和 SHA-256。每次用同一份 source.json 中的 source 字段建立计划，不覆盖原锁。不要把生成图登记为原型。新计划与旧版 0.1 的无锁计划不兼容，需取回原片重新建档。旧底图仍能本地排版。清单绑定本机绝对路径，跨设备需要恢复文件并更新 source.root 后重新确认。丢失原型时恢复同一文件，勿用重新压缩的图片、截图或生成图替代。请自行备份整个商品目录，不保证宿主跨会话保存。

锁只核对输入文件的一致性，无法鉴定首次输入是否为真照片，也不能保证模型输出比例完全一致。宿主工具需支持按文件路径传图。没有底图时不能无损去除旧成图内的文字。只改排版走 compose，本地生成独立 SVG，支持 label 的 x、y、scale（0 到 1，不含 0）、image_x、image_y，整张 PNG 等比缩放。没有分离单条鱼。generate 仅供明确要求重绘时调用，会产生新的 API 调用。

## 开发与验证

    python3 -m unittest -v
    sh test-install.sh

安装测试使用独立临时 CODEX_HOME，复制市场和插件文件模拟无 Git 下载目录。单元测试使用替身，不会访问模型。人工验收建议先传两张原型和一张异种参考，预先说明图一公鱼，检查不再追问性别且不标公母。修改计划应重新确认，只确认封面时不得生成其他页。

## 可选的独立 OpenAI API 适配器

插件默认使用宿主工具，不自动运行此路线。独立开发测试才需要从 PyPI 安装 requirements.txt 中的 Pillow，并在环境中安全设置 OPENAI_API_KEY。默认 FINFRAME_VISION=gpt-4.1-mini、FINFRAME_IMAGE=gpt-image-1.5，需账户有相应 API 权限，未实测服务可用性。analyze 和 generate 会发送照片到 OpenAI 并可能计费，整套调用五次图片编辑。示例在仓库根目录执行，替换图片路径。

    S=plugins/finframe/skills/main-images/scripts
    mkdir -p output
    (set -C; python3 "$S/originals.py" output/originals fish.jpg > output/source.json)
    python3 "$S/artwork.py" analyze --source output/source.json --refs cover.jpg > output/brief.json
    python3 "$S/workflow.py" output/brief.json > output/plan.json

按返回的 questions 补 brief.json 再运行 workflow.py，字段见技能正文。核对完整计划后，将下方 TOKEN 替换为终端显示的计划编号，核对锁定照片和参考顺序。选择未存在的输出目录。

    python3 "$S/artwork.py" generate --refs cover.jpg --plan output/plan.json --confirm TOKEN --folder output/run1
    python3 "$S/artwork.py" compose --plan output/run1/plan.json --folder output/run1 --destination output/layout2

第二条仅用于修改文字后本地重新合成。失败时检查已有文件，不会自动重试付费请求。

## 固定风格
在聊天中指定 S01「墨黑朱书」、S02「青缸鎏金」、S03「橘色跳岛」、S04「青柠印刷室」或 S05「胶片拼贴」，也可将编号或中文名填入 brief.json 的 style 字段。显式选择优先于自动轮换。五套均可跨品种使用，固定视觉方向和默认五页用途，不锁定具体像素。S01 是黑底红字群鱼的提示与排版方向。S02 另带专用竖题和信息卡 SVG 模板，短标题建议四字。标签字段见技能末尾。使用已审核的方形图重新排版时，S02 label 可提供 native（原图边长）与 crop（左、上、宽、高的像素数组），裁取不含旧字的照片区。SVG 嵌入原图，正式上架建议导出 PNG。

[S03 橘色跳岛 · 五图样例](plugins/finframe/skills/main-images/references/S03.jpg) 固定使用椭圆封面、斜切三景、互动海报、双栏品种档案和白底单鱼。指定 `"style":"橘色跳岛"` 即可选用。文案字段见技能说明。

[S04 青柠印刷室 · 五图样例](plugins/finframe/skills/main-images/references/S04.jpg) 使用青柠绿、深紫网点与撕纸拼贴。指定 `"style":"S04"` 或 `"style":"青柠印刷室"`，按封面、拼贴、互动、档案、白底的顺序生成。

[S05 胶片拼贴 · 五图样例](plugins/finframe/skills/main-images/references/S05.jpg) 指定 `"style":"S05"` 或 `"style":"胶片拼贴"`，依次制作拼贴封面、满版缸景、湖蓝双鱼、竖版胶片档案、纯白单鱼。

### 封面艺术字

修改计划中的第一张图 `label.title` 后从无字底图重新排版。S01、S03、S04、S05 的「迷你鹦鹉」使用随插件分发的小型 WOFF 字形，S02 用思源宋体系列竖排。其他鱼名按长度和模板调整，字形依赖本机中文字体，不能保证与定制字完全一致。请用支持内嵌字体的浏览器打开 SVG，等字体加载完再导出。S01 手动指定字体或坐标会使用自定义排版。

换鱼名时，支持透明生图的宿主按确认后的首张任务中 `title_job` 单独制作艺术字，使用同页 `preset_reference` 作为字形参考。把透明 PNG 按 `title_job.file` 存在原底图目录再 compose。图层按套系与鱼名复用，更名需重新制作字层。请保留原目录。未提供字层时使用本机字体预览。可选 API 适配器不会自动执行这一步。

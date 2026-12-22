#!/bin/sh
set -eu
cd "$(dirname "$0")"
root=$(mktemp -d)
trap 'rm -rf "$root"' EXIT
export CODEX_HOME="$root/home"
mkdir "$CODEX_HOME" "$root/download"
cp -R .agents plugins "$root/download/"
cd "$root/download"
codex plugin marketplace add "$PWD"
codex plugin add finframe@finframe-studio
codex plugin list --marketplace finframe-studio --json
skill=$(find "$CODEX_HOME/plugins/cache" -name SKILL.md -print -quit)
grep -q '^name: main-images' "$skill"
cd "$root"
workflow="$(dirname "$skill")/scripts/workflow.py"
echo '{"name":"测试鱼","fish":[{"features":"长尾","sex":"跳过"}],"display":"单鱼","style":"胶片拼贴","copy":"跳过"}' > brief.json
python3 -c 'import json, pathlib, sys; sys.path.insert(0,str(pathlib.Path(sys.argv[1]).parent)); from originals import freeze; p=pathlib.Path("photo.png"); p.write_bytes(b"\x89PNG\r\n\x1a\nfixture"); b=json.load(open("brief.json")); b["source"]=freeze(pathlib.Path("originals"),[p]); pathlib.Path("brief.json").write_text(json.dumps(b))' "$workflow"
python3 "$workflow" brief.json > plan.json 2> token
python3 "$workflow" plan.json --confirm "$(awk '{print $2}' token)" > prompts.json
python3 -c 'import json; import pathlib; jobs=json.load(open("prompts.json")); assert len(jobs)==5 and all(pathlib.Path(j["preset_reference"]).is_file() for j in jobs[:4]) and jobs[4]["preset_reference"] is None'
echo "Installation and planning smoke test passed"

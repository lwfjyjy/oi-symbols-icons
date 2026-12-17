#!/usr/bin/env python3
"""把 vscode-symbols 的 VS Code 图标主题转换为 OpenIDEA 图标主题。

用法（在仓库根目录执行也可以）：
    python3 oi-symbols-icons/tools/convert.py
    python3 oi-symbols-icons/tools/convert.py --source <vscode-symbols-main 目录> --svgo-dir <SVGO 产物目录>

转换做的事：
  1. iconDefinitions 的 {"iconPath": "./icons/..."} 改成相对插件包根目录的字符串路径；
  2. 删掉 OpenIDEA 不支持的 languageIds / hidesExplorerArrows / rootFolderNames / rootFolder；
  3. 只保留仍被 fileExtensions / fileNames / folderNames / file / folder 引用的图标（并复制对应的 SVG）；
  4. 把原 languageIds 里「只靠 languageId 才有」的图标补成常见扩展名；
  5. fileNames 里仅大小写不同的重复键只保留小写；
  6. 4 个超过 64 KiB 的 SVG 使用 SVGO 压缩后的版本（SVGO 产物目录默认 /tmp/svgo-test）。

脚本只写 oi-symbols-icons/icons 下的 theme.json 和 SVG，另有 LICENSE 从源仓库原样复制。
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path

# oi-symbols-icons/tools/convert.py -> oi-symbols-icons -> openidea-plugins
PLUGIN_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = PLUGIN_DIR.parent
DEFAULT_SOURCE = REPO_ROOT / ".agent-cache" / "vscode-symbols-main"
DEFAULT_SVGO_DIR = Path("/tmp/svgo-test")

# 原主题的 languageIds 里只靠语言 id 才能命中的图标，OpenIDEA 没有 languageIds，
# 这里按「语言 → 常见扩展名」补成 fileExtensions（值：图标 id；键：扩展名，不带点）。
LANGUAGE_ID_EXTENSIONS = {
    "jinja": "brackets-red",
    "jinja2": "brackets-red",
    "j2": "brackets-red",
    "clj": "clojure",
    "cljs": "clojure",
    "cljc": "clojure",
    "edn": "clojure",
    "coffee": "coffeescript",
    "cson": "coffeescript",
    "litcoffee": "coffeescript",
    "php": "php",
    "php3": "php",
    "php4": "php",
    "php5": "php",
    "phtml": "php",
    "vue": "vue",
    "jl.md": "julia-markdown",
}

# 原文件超过 64 KiB（OpenIDEA 每个 SVG 上限）的 4 个图标，改用 SVGO --multipass 压缩版。
# 重新生成：npx --yes svgo --multipass <原文件> --output <svgo 目录>
COMPRESSED_ICONS = {"kubb", "rsbuild", "rslib", "rspack"}


def drop_case_duplicates(mapping: dict[str, str]) -> dict[str, str]:
    """去掉仅大小写不同的重复键：只留小写键（OpenIDEA 匹配时本来就会转小写）。"""
    out = {}
    for key, icon in mapping.items():
        if key != key.lower() and key.lower() in mapping:
            continue
        out[key] = icon
    return out


def fix_svg(svg: str) -> str:
    """修掉 OpenIDEA 的 SVG 净化器不接受的写法（只动命中的 4 个文件，内容等价）。

    - <style> 元素不被允许：把它的类规则内联成元素的 style 属性，再删掉 <style>。
    - color-interpolation-filters 属性不在白名单：改成等价的 style 属性。
    """
    block = re.search(r"<style[^>]*>(.*?)</style>", svg, re.S)
    if block:
        rules = dict(re.findall(r"\.([\w-]+)\s*\{([^}]*)\}", block.group(1)))
        for cls, declarations in rules.items():
            svg = svg.replace(f'class="{cls}"', f'style="{declarations.strip()}"')
        svg = svg[: block.start()] + svg[block.end() :]
    return svg.replace(
        ' color-interpolation-filters="sRGB"', ' style="color-interpolation-filters:sRGB"'
    )


def convert(source: Path, svgo_dir: Path) -> None:
    src_theme = json.loads((source / "src" / "symbol-icon-theme.json").read_text(encoding="utf-8"))

    # 1. 清洗 fileNames / folderNames 的大小写重复键
    file_names = drop_case_duplicates(src_theme["fileNames"])
    folder_names = drop_case_duplicates(src_theme["folderNames"])

    # 2. 把 languageIds 里独有的图标补成 fileExtensions（不覆盖已有 key）
    file_extensions = dict(src_theme["fileExtensions"])
    for ext, icon in LANGUAGE_ID_EXTENSIONS.items():
        assert ext not in file_extensions, f"fileExtensions 已有 {ext!r}，不能覆盖"
        file_extensions[ext] = icon

    # 3. 只保留仍被引用的 definition，并把 iconPath 转成包根目录起算的字符串
    used = (
        set(file_extensions.values())
        | set(file_names.values())
        | set(folder_names.values())
        | {src_theme["file"], src_theme["folder"]}
    )
    definitions = {
        icon: defn["iconPath"].removeprefix("./")
        for icon, defn in src_theme["iconDefinitions"].items()
        if icon in used
    }
    assert set(definitions) == used, f"有映射找不到 definition: {sorted(used - set(definitions))}"

    # 4. 写 theme.json：只保留 OpenIDEA 认识的顶层字段（不设 folderExpanded）
    theme = {
        "iconDefinitions": definitions,
        "file": src_theme["file"],
        "folder": src_theme["folder"],
        "fileExtensions": file_extensions,
        "fileNames": file_names,
        "folderNames": folder_names,
    }
    (PLUGIN_DIR / "icons" / "theme.json").write_text(
        json.dumps(theme, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # 5. 复制被引用的 SVG；4 个超限图标用 SVGO 压缩版
    for icon, rel in definitions.items():
        target = PLUGIN_DIR / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        name = Path(rel).stem
        if name in COMPRESSED_ICONS:
            compressed = svgo_dir / f"{name}.svg"
            assert compressed.is_file(), f"缺少 SVGO 压缩版 {compressed}"
            shutil.copyfile(compressed, target)
        else:
            shutil.copyfile(source / "src" / rel, target)
        # 个别 SVG 有净化器不接受的 <style> / 非白名单属性，等价改写后再落盘
        text = target.read_text(encoding="utf-8")
        fixed = fix_svg(text)
        if fixed != text:
            target.write_text(fixed, encoding="utf-8")

    # 6. LICENSE 原样复制
    shutil.copyfile(source / "LICENSE", PLUGIN_DIR / "LICENSE")

    print(
        f"done: {len(definitions)} iconDefinitions, "
        f"{len(file_extensions)} fileExtensions, {len(file_names)} fileNames, "
        f"{len(folder_names)} folderNames"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--svgo-dir", type=Path, default=DEFAULT_SVGO_DIR)
    args = parser.parse_args()
    convert(args.source, args.svgo_dir)


if __name__ == "__main__":
    main()

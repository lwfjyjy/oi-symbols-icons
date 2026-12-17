# oi-symbols-icons

Symbols 文件图标主题，非官方移植自 [vscode-symbols](https://github.com/miguelsolorio/vscode-symbols)。
纯数据图标主题插件，无需权限。

## 图标预览

在 OpenIDEA 中应用本主题后的 `symbols-demo` 示例文件夹效果（同一张长截图自上而下切成 3 段，自左向右平铺；点击图片可查看原图）：

| 1/3 | 2/3 | 3/3 |
| :---: | :---: | :---: |
| [![图标预览 1/3](docs/preview-1.png)](docs/preview-1.png) | [![图标预览 2/3](docs/preview-2.png)](docs/preview-2.png) | [![图标预览 3/3](docs/preview-3.png)](docs/preview-3.png) |

## ⚠️ 非官方移植声明

本插件是社区制作的非官方移植，与原作者 Miguel Solorio、原 vscode-symbols 项目没有隶属、合作或背书关系，也与 Visual Studio Code / Microsoft 无关。原作品版权归原作者，本移植的修改同样按 MIT 许可提供（见 [LICENSE](LICENSE)）。

## 用法

安装并启用插件后，任选一种方式应用：

- **设置 › 插件** → 找到 **oi-symbols-icons** → 在图标主题旁点击 **应用**
- **设置 › 外观与行为 › 外观** → **文件图标主题** → 选择 **oi-symbols-icons**

想切回时，在 **设置 › 插件** 里点击 **使用默认图标**，或在「文件图标主题」里改回默认。

## 来源与署名

- 来源：<https://github.com/miguelsolorio/vscode-symbols>
- 原作者：Miguel Solorio
- 移植者：lwf
- 许可：MIT，Copyright (c) 2020-22 Miguel Solorio（见 [LICENSE](LICENSE)）

## 与原版的差异

本插件是 **纯数据移植**，只带 `icons/theme.json` 和 SVG 图标：

- 原 VS Code 扩展的代码（`extension.js` 等）没有移植。
- 原扩展提供的自定义 associations 设置（`symbols.folders.associations`、`symbols.files.associations`、`symbols.subfolder.file.associations`）没有移植。
- 原主题的 `languageIds` 映射（OpenIDEA 不支持）删掉了；其中仅靠 languageId 才能命中的图标改成了常见扩展名：
  `jinja`/`jinja2`/`j2` → brackets-red，`clj`/`cljs`/`cljc`/`edn` → clojure，
  `coffee`/`cson`/`litcoffee` → coffeescript，`php`/`php3`/`php4`/`php5`/`phtml` → php，
  `vue` → vue，`jl.md` → julia-markdown。
- 4 个超过 OpenIDEA 单文件 64 KiB 上限的 SVG（kubb、rsbuild、rslib、rspack）用 SVGO 压缩（`svgo --multipass`）。
- 删除了 46 个未被引用的图标 definition（其中 `folder-redis` 内含 `<image>`，会被 SVG 净化器拒绝，也一并丢弃）。
- 删除了 OpenIDEA 不支持的顶层字段：`languageIds`、`hidesExplorerArrows`、`rootFolderNames`、`rootFolder`。
- 原 `fileNames` 中仅大小写不同的重复键（`Taskfile.yaml` / `Taskfile.yml`）只保留小写键（OpenIDEA 匹配不区分大小写）。

## 内容

| 项 | 数量 |
| --- | ---: |
| iconDefinitions | 321 |
| fileExtensions | 462 |
| fileNames | 795 |
| folderNames | 176 |

`tools/convert.py` 是可复现的转换脚本（不属于必需）；重新生成：

```sh
python3 oi-symbols-icons/tools/convert.py --source <vscode-symbols-main> --svgo-dir <SVGO 产物目录>
```

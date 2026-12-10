# Écrin Theme Kit

Écrin .ecrin v1 appearance pack authoring toolkit · 美化包制作工具

本仓库仅提供美化包制作协议、离线工具及中性示例，不包含 App、后端或用户数据。无需联网、无需安装第三方 Python 库；使用 Python 3。

## 快速开始

1. 阅读 [FORMAT.md](FORMAT.md) 与 [manifest.schema.json](manifest.schema.json)。
2. AI 制作者请先阅读 [AGENTS.md](AGENTS.md)。
3. 创建自己的目录，根目录写 manifest.json，PNG 素材放入 assets/。参考 [Sample A](samples/Sample-A/manifest.json) 和 [Sample B](samples/Sample-B/manifest.json)。
4. 从本仓库根目录运行：

```sh
python3 pack_theme.py my-theme my-theme.ecrin
python3 validate_package.py my-theme.ecrin
```

打包器自动计算素材 SHA-256，不修改源文件，不覆盖已有输出。仅接受 PNG。最终交付 .ecrin 文件，并在 Écrin 的 Appearance → Theme 中导入，检查 Light / Dark、气泡、字体缩放与壁纸效果。无需重新编译 App。

## 示例与测试

- [Sample A](samples/Sample-A.ecrin)：浅色工程示例。
- [Sample B](samples/Sample-B.ecrin)：深色工程示例。
- 两套示例含原创素材、manifest 与可编辑 sources/*.json；不是正式视觉主题。

```sh
python3 build_samples.py
python3 test_packages.py
```

离线通过不代表 iOS 安装或渲染通过。校验器不完整解码 PNG，也不替代 App 的完整 ZIP 检查。用户提供的素材可以直接用于制作，也可以按需要裁切、合成、转换；不要求原创重绘。创作工具不限，只有最终导入包必须符合 FORMAT.md。实际视觉效果以安装的 App 版本及导入结果为准。

## 授权

本工具包保留版权，不采用 MIT 等通用开源许可证。

允许个人及其委托的 AI 阅读、复制到本地工作环境、运行本工具，并按规范制作供个人使用的 Écrin 美化包。为制作美化包所必需的本地调整亦在此许可范围内。此许可不转让工具包的版权，不授予对工具包本身及示例素材的独立再分发、公开改版或商业使用权；GitHub 平台条款赋予的权利不受影响。美化包所用的用户自有或获授权素材不因使用本工具而改变其权属。本授权条款针对工具包本身及随附示例，不是对用户提供的主题素材或审美的额外限制。

All rights reserved except as expressly permitted above and under applicable law or platform terms. Personal users and their AI assistants may read, locally copy, run and adapt the toolkit as necessary to create personal Écrin appearance packs. No general open-source or commercial redistribution license is granted for the toolkit or bundled sample artwork.


# Stitch Game Cover Pipeline Skill

这是一个可复用的 Codex skill，用来把 Stitch 生成页面中的游戏插图，整理成可直接回填到业务数据里的 `cover_image` 资源。

这个仓库现在支持两种运行模式：

- `Full pipeline mode`
  - 运行环境具备 Stitch MCP
  - 由 agent 先生成 Stitch 实验板，再读取 screen 导出信息，再下载 HTML 和截图，再提图和生成 manifest
- `Fallback mode`
  - 没有 Stitch MCP，但已经有 Stitch 导出的 HTML
  - 直接从 HTML 开始提图

## 这个 skill 解决什么问题

它解决的是一条很具体但很常见的资产流程：

- 想用 Stitch 批量生成游戏封面
- 不想靠人工一张张截图裁切
- 希望优先从 Stitch 导出的 HTML 中直接提取真实图片链接
- 希望把生成、导出、提图、映射整理成稳定工作流

## 这个 skill 现在做什么

完整流程如下：

1. 用 Stitch 生成 `6-8` 张卡片的实验板
2. 读取 Stitch `screen` 的 HTML 和 screenshot 下载地址
3. 把 HTML 和 screenshot 落到本地批次目录
4. 优先检查 HTML 中是否包含可直接下载的图片资源
5. 优先下载真实图片，而不是裁整页截图
6. 基于提取结果生成 manifest skeleton
7. 把最终 `cover_image` 回填到业务数据源

## 项目结构

```text
.
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── live-export-smoke.yml
├── README.md
├── LICENSE
├── tests/
│   ├── helpers.py
│   ├── test_build_cover_manifest.py
│   ├── test_download_stitch_exports.py
│   ├── test_extract_stitch_html_assets.py
│   └── test_run_live_export_smoke.py
└── skill/
    ├── SKILL.md
    ├── agents/
    │   └── openai.yaml
    ├── references/
    │   ├── prompt-templates.md
    │   ├── release-checklist.md
    │   └── stitch-mcp-runbook.md
    └── scripts/
        ├── build_cover_manifest.py
        ├── download_stitch_exports.py
        ├── extract_stitch_html_assets.py
        └── run_live_export_smoke.py
```

## 安装方式

把仓库里的 `skill/` 目录复制到本机的 Codex skills 目录下，并重命名为目标 skill 名称即可。

推荐路径：

```text
$CODEX_HOME/skills/stitch-game-cover-pipeline
```

Windows 常见路径示例：

```text
C:\Users\USER\.codex\skills\stitch-game-cover-pipeline
```

## 运行前提

### Full pipeline mode

需要：

- 运行环境具备 Stitch MCP
- agent 可以调用 Stitch 的 `create_project`、`generate_screen_from_text`、`get_screen`
- `get_screen` 返回 `htmlCode.downloadUrl` 和 `screenshot.downloadUrl`

### Fallback mode

只需要：

- 一份现成的 Stitch HTML 导出

## 使用方式

当你需要做下面这些事情时，触发这个 skill：

- 为游戏库批量生成封面图
- 让 agent 自动走完 Stitch 生成和 HTML 导出
- 验证 Stitch 页面里有没有可提取的真实图片
- 判断一张实验板应该放多少个游戏最稳
- 为内容库准备 `cover_image` 回填批次

典型调用语句：

```text
Use $stitch-game-cover-pipeline to generate a Stitch cover board, export its HTML, extract reusable image assets, and prepare a cover manifest.
```

## Full pipeline mode 的推荐执行顺序

1. 用 Stitch MCP 生成一张 `6-8` 卡片的实验板
2. 调用 `get_screen` 读取：
   - `htmlCode.downloadUrl`
   - `screenshot.downloadUrl`
3. 落盘导出文件：

```bash
python skill/scripts/download_stitch_exports.py \
  --html-url "<html_download_url>" \
  --screenshot-url "<screenshot_download_url>" \
  --out-dir "./batch" \
  --project-id "<project_id>" \
  --screen-id "<screen_id>" \
  --title "Game Cover Lab"
```

4. 提取 HTML 中的图片资源：

```bash
python skill/scripts/extract_stitch_html_assets.py \
  "./batch/game-cover-lab.html" \
  --out "./batch/assets.json" \
  --download-dir "./batch/assets"
```

5. 生成 manifest skeleton：

```bash
python skill/scripts/build_cover_manifest.py \
  --assets-json "./batch/assets.json" \
  --out "./batch/cover-manifest.json" \
  --source-mode "stitch_html_direct"
```

如果提取数是 `0`，不要直接切截图，优先回到 Stitch 重新生成一版低密度实验板。

## Fallback mode 的执行顺序

如果你已经有 Stitch HTML 导出，直接从这里开始：

```bash
python skill/scripts/extract_stitch_html_assets.py ./screen.html --out ./assets.json --download-dir ./assets
python skill/scripts/build_cover_manifest.py --assets-json ./assets.json --out ./cover-manifest.json
```

## 设计原则

这个 skill 默认遵循几条硬规则：

- 优先直接下载 HTML 里的图片资源
- 只有拿不到资源时才裁切截图
- 单张实验板优先控制在 `6-8` 个玩法
- 不强行把低置信图配给错误的 `game_id`
- 先保证可复用和可维护，再考虑一次性铺满

## 隐私与安全边界

这个开源项目不包含以下敏感信息：

- Stitch API key
- 登录 token
- cookie
- openid
- appid
- password

这个 skill 的目标是提供方法、脚本和编排方式，不绑定任何私有账号凭据。

如果你在自己的业务项目中记录了 Stitch 的 `project_id`、`screen_id` 或实验文档，请不要在未经检查的情况下把这些业务文档一并公开。

## 适用场景

这个 skill 最适合：

- 小程序游戏库封面生产
- 活动玩法卡片配图
- 需要从 Stitch HTML 中拆出独立插图的场景
- 需要批量、低包体、可追踪回填的内容资产流程

## 测试

运行：

```bash
python -m unittest discover -s tests -p "test_*.py"
```

## 发布前验证

这个仓库现在有两层自动化验证：

- `ci`
  - 在 `push` 和 `pull_request` 时运行单元测试
- `live-export-smoke`
  - 在 GitHub Actions 中手动触发
  - 接受真实的 Stitch 导出 URL
  - 从下载导出文件一路验证到 `assets.json`、资源下载、`cover-manifest.json`

手动 smoke workflow 的定位是：

- 验证这个仓库自己负责的部分是否还能处理真实导出
- 不是替代真实 agent runtime 里的 MCP 调用

也就是说，GitHub Actions 可以验证：

- export URL 下载
- HTML 资源提取
- manifest 生成

但它不能直接替代真实 Codex 或 Claude 运行时里的 Stitch MCP 工具调用。

如果你要发布修改了 full pipeline 文档或脚本的版本，建议按下面顺序做：

1. 本地跑单元测试
2. 等 `ci` 通过
3. 用真实 Stitch 导出 URL 触发一次 `live-export-smoke`
4. 在真实 agent 环境里再手动走一遍 `generate -> get_screen -> export -> extract`

更详细的维护说明见：

- `skill/references/release-checklist.md`

## License

本项目采用 `MIT` 协议。

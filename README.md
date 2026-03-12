# Stitch Game Cover Pipeline Skill

这是一个可复用的 Codex skill，用来把 Stitch 生成页面中的游戏插图，整理成可直接回填到业务数据里的 `cover_image` 资源。

这个项目解决的是一个很具体但很常见的问题：

- 想用 Stitch 批量生成游戏封面
- 但不想靠人工一张张截图裁切
- 希望优先从 Stitch 导出的 HTML 中直接提取真实图片链接
- 希望把提图、压缩、映射、回填整理成稳定工作流

## 这个 skill 做什么

它主要约束和指导下面这条流程：

1. 用 Stitch 生成 `6-8` 张卡片的实验板
2. 优先检查 HTML 中是否包含可直接下载的图片资源
3. 优先下载真实图片，而不是裁整页截图
4. 把图片压缩成适合小程序卡片使用的 `webp/png`
5. 基于 `game_id` 生成批次 manifest
6. 把最终 `cover_image` 回填到内容数据源

## 项目结构

```text
.
├── README.md
├── LICENSE
├── .gitignore
└── skill/
    ├── SKILL.md
    ├── agents/
    │   └── openai.yaml
    ├── references/
    │   └── prompt-templates.md
    └── scripts/
        └── extract_stitch_html_assets.py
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

## 使用方式

当你需要做下面这些事情时，触发这个 skill：

- 为游戏库批量生成封面图
- 验证 Stitch 页面里有没有可提取的真实图片
- 判断一张实验板应该放多少个游戏最稳
- 为内容库准备 `cover_image` 回填批次

典型调用语句：

```text
Use $stitch-game-cover-pipeline to extract reusable game cover assets from a Stitch HTML export and prepare a cover_image batch manifest.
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

这个 skill 的目标是提供方法和脚本，不绑定任何私有账号凭据。

如果你在自己的业务项目中记录了 Stitch 的 `project_id`、`screen_id` 或实验文档，请不要在未经检查的情况下把这些业务文档一并公开。

## 适用场景

这个 skill 最适合：

- 小程序游戏库封面生产
- 活动玩法卡片配图
- 需要从 Stitch HTML 中拆出独立插图的场景
- 需要批量、低包体、可追踪回填的内容资产流程

## License

本项目采用 `MIT` 协议。

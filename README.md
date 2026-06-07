# XHS Trend MCP Server

[![PyPI version](https://img.shields.io/pypi/v/xhs-trend-mcp.svg)](https://pypi.org/project/xhs-trend-mcp/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

**中文社交媒体热点趋势 MCP Server** — 让 AI 助手（Claude Desktop、OpenClaw、Cline 等）能直接查询小红书/中文社交平台的热门话题、分析标签表现、生成内容创意。

> 🔥 适合小红书博主、自媒体运营、内容创作者使用。

---

## ✨ 能力速览

安装后，你的 AI 助手可以直接：

| 工具 | 功能 | 使用场景 |
|------|------|---------|
| `get_trending_topics` | 获取全站热门话题排名 | 选题灵感、追踪热点 |
| `get_hot_hashtags` | 获取热门标签（含帖子数/浏览量） | 优化标签策略 |
| `generate_content_ideas` | 基于话题自动生成内容创意 | 快速产出文案初稿 |
| `analyze_hashtag` | 分析标签热度、互动预估 | 判断选题值不值得做 |
| `get_content_calendar` | 生成一周内容排期表 | 运营规划 |

---

## 🚀 快速开始

### 安装

```bash
pip install xhs-trend-mcp
```

### Claude Desktop 配置

在 Claude Desktop 的配置文件中添加：

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "xhs-trend": {
      "command": "python",
      "args": ["-m", "xhs_trend_mcp.server"]
    }
  }
}
```

### OpenClaw 配置

在 `~/.openclaw/mcp.json` 添加：

```json
{
  "mcpServers": {
    "xhs-trend": {
      "command": "python",
      "args": ["-m", "xhs_trend_mcp.server"]
    }
  }
}
```

重启后即可使用！

---

## 📖 使用示例

安装后直接对 AI 助手说：

- "帮我查一下现在小红书有什么热门话题"
- "分析一下 #AI工具 这个标签的表现"
- "基于'副业搞钱'给我生成3条小红书文案"
- "帮我排一下这周的内容日历，定位是职场赛道"

AI 助手会自动调用 MCP 工具获取数据。

---

## 🛠️ 开发

```bash
# 克隆项目
git clone https://github.com/YOUR_USERNAME/xhs-trend-mcp.git
cd xhs-trend-mcp

# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate

# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest
```

---

## 🗺️ 路线图

- [ ] 接入真实小红书公开数据源
- [ ] 支持抖音/快手热点
- [ ] 图片素材推荐
- [ ] 竞品账号分析
- [ ] 数据看板导出

---

## 📄 License

MIT — 随意使用、修改和分发。

---

## ⭐ 支持项目

如果这个项目对你有帮助，请给个 Star！这对开源维护者非常重要 ❤️

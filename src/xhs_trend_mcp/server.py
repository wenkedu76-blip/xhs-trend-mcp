"""XHS Trend MCP Server — main entry point.

Run with:
    python -m xhs_trend_mcp.server
    # or via stdio (default for MCP):
    xhs-trend-mcp
"""

from __future__ import annotations

import json
import logging
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .scraper import TrendFetcher

logger = logging.getLogger("xhs-trend-mcp")

server = Server("xhs-trend-mcp")


# --- Tool implementations ---

async def _get_fetcher() -> TrendFetcher:
    return TrendFetcher()


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="get_trending_topics",
            description="获取小红书/中文社交平台当前热门话题。返回话题排名、热度分数和描述。可选按类别筛选。",
            inputSchema={
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "类别筛选: lifestyle, tech, food, travel, fashion, beauty, fitness, study, career, finance, home, entertainment, parenting, pet, art。留空获取全站热点。",
                        "enum": [
                            "lifestyle", "tech", "food", "travel", "fashion",
                            "beauty", "fitness", "study", "career", "finance",
                            "home", "entertainment", "parenting", "pet", "art",
                        ],
                    },
                    "limit": {
                        "type": "integer",
                        "description": "返回话题数量，默认10，最大20",
                        "minimum": 1,
                        "maximum": 20,
                    },
                },
            },
        ),
        Tool(
            name="get_hot_hashtags",
            description="获取热门话题标签（hashtags），包含发帖数、浏览量和相关标签。可用于选题和文案优化。",
            inputSchema={
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "类别筛选，留空返回全品类热门标签。",
                        "enum": [
                            "lifestyle", "tech", "food", "study", "career",
                        ],
                    },
                    "limit": {
                        "type": "integer",
                        "description": "返回标签数量，默认10",
                        "minimum": 1,
                        "maximum": 20,
                    },
                },
            },
        ),
        Tool(
            name="generate_content_ideas",
            description="基于热门话题生成小红书内容创意。返回标题、正文、推荐标签和目标受众。帮助内容创作者快速选题。",
            inputSchema={
                "type": "object",
                "properties": {
                    "topic": {
                        "type": "string",
                        "description": "要创作的主题/关键词，例如：AI工具、早春穿搭、副业",
                    },
                    "category": {
                        "type": "string",
                        "description": "内容类别，会影响生成的标签和风格。",
                        "enum": [
                            "lifestyle", "tech", "food", "travel", "fashion",
                            "beauty", "fitness", "study", "career", "finance",
                            "home", "entertainment", "parenting", "pet", "art",
                        ],
                    },
                    "count": {
                        "type": "integer",
                        "description": "生成创意数量，默认3，最大5",
                        "minimum": 1,
                        "maximum": 5,
                    },
                },
                "required": ["topic"],
            },
        ),
        Tool(
            name="analyze_hashtag",
            description="分析特定话题标签的表现：发帖量、浏览量、互动预估、最佳发布时间、相关标签。用于判断选题热度。",
            inputSchema={
                "type": "object",
                "properties": {
                    "hashtag": {
                        "type": "string",
                        "description": "要分析的话题标签名称，例如：AI工具、副业、研究生日常",
                    },
                },
                "required": ["hashtag"],
            },
        ),
        Tool(
            name="get_content_calendar",
            description="生成本周内容发布日历建议，基于当前热点和最佳发布时间，每日推荐1-2个选题方向。",
            inputSchema={
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "账号定位类别，生成该类别的内容日历。",
                        "enum": [
                            "lifestyle", "tech", "food", "study", "career",
                        ],
                    },
                    "days": {
                        "type": "integer",
                        "description": "生成天数，默认7天",
                        "minimum": 1,
                        "maximum": 14,
                    },
                },
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    fetcher = await _get_fetcher()
    try:
        if name == "get_trending_topics":
            topics = await fetcher.get_trending_topics(
                category=arguments.get("category", ""),
                limit=arguments.get("limit", 10),
            )
            result = [
                {
                    "rank": t.rank,
                    "title": t.title,
                    "description": t.description,
                    "hot_score": t.hot_score,
                    "category": t.category,
                }
                for t in topics
            ]
            return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]

        elif name == "get_hot_hashtags":
            tags = await fetcher.get_hot_hashtags(
                category=arguments.get("category", ""),
                limit=arguments.get("limit", 10),
            )
            result = [
                {
                    "name": t.name,
                    "post_count": t.post_count,
                    "view_count": t.view_count,
                    "category": t.category,
                    "related_tags": t.related_tags,
                }
                for t in tags
            ]
            return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]

        elif name == "generate_content_ideas":
            ideas = await fetcher.generate_content_ideas(
                topic=arguments["topic"],
                category=arguments.get("category", ""),
                count=arguments.get("count", 3),
            )
            result = [
                {
                    "title": i.title,
                    "body": i.body,
                    "hashtags": i.hashtags,
                    "category": i.category,
                    "target_audience": i.target_audience,
                    "difficulty": i.difficulty,
                }
                for i in ideas
            ]
            return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]

        elif name == "analyze_hashtag":
            analysis = await fetcher.analyze_hashtag(arguments["hashtag"])
            return [TextContent(type="text", text=json.dumps(analysis, ensure_ascii=False, indent=2))]

        elif name == "get_content_calendar":
            calendar = await _generate_calendar(
                fetcher=fetcher,
                category=arguments.get("category", ""),
                days=arguments.get("days", 7),
            )
            return [TextContent(type="text", text=json.dumps(calendar, ensure_ascii=False, indent=2))]

        else:
            return [TextContent(type="text", text=f"Unknown tool: {name}")]

    finally:
        await fetcher.close()


async def _generate_calendar(
    fetcher: TrendFetcher,
    category: str,
    days: int = 7,
) -> list[dict[str, Any]]:
    """Generate a content calendar for the next N days."""
    from datetime import date, timedelta

    weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
    day_themes = {
        0: "职场/效率",  # Mon
        1: "干货教程",    # Tue
        2: "好物推荐",    # Wed
        3: "深度分享",    # Thu
        4: "轻松周末预告",  # Fri
        5: "vlog/生活",   # Sat
        6: "治愈/总结",   # Sun
    }

    topics = await fetcher.get_trending_topics(category=category, limit=days)
    calendar = []

    today = date.today()
    for i in range(days):
        d = today + timedelta(days=i)
        dow = d.weekday()
        topic_title = topics[i % len(topics)].title if topics else "热门话题"
        calendar.append({
            "date": d.isoformat(),
            "weekday": weekdays[dow],
            "theme": day_themes[dow],
            "suggested_topic": topic_title,
            "best_time": "10:00" if dow < 5 else "21:00",
            "note_type": "图文" if dow < 4 else "视频",
        })

    return calendar


def main():
    """Entry point. Runs the MCP server via stdio."""
    import asyncio
    import sys

    logging.basicConfig(level=logging.INFO, stream=sys.stderr)

    async def run():
        async with stdio_server() as (read_stream, write_stream):
            await server.run(read_stream, write_stream, server.create_initialization_options())

    asyncio.run(run())


if __name__ == "__main__":
    main()

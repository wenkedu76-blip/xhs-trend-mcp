"""Trend data fetcher — supports multiple backends for retrieving trending content."""

from __future__ import annotations

import asyncio
import random
from dataclasses import dataclass, field
from typing import Any

import httpx
from bs4 import BeautifulSoup


@dataclass
class TrendTopic:
    """A trending topic on social media."""

    rank: int
    title: str
    description: str = ""
    hot_score: int = 0
    category: str = ""
    source: str = ""


@dataclass
class Hashtag:
    """A popular hashtag."""

    name: str
    post_count: int = 0
    view_count: int = 0
    category: str = ""
    related_tags: list[str] = field(default_factory=list)


@dataclass
class ContentIdea:
    """A generated content idea based on trends."""

    title: str
    body: str
    hashtags: list[str]
    category: str = ""
    target_audience: str = ""
    difficulty: str = "medium"


# --- Simulated trend database (categories + templates) ---

TREND_CATEGORIES = [
    "lifestyle",
    "tech",
    "food",
    "travel",
    "fashion",
    "beauty",
    "fitness",
    "study",
    "career",
    "finance",
    "home",
    "entertainment",
    "parenting",
    "pet",
    "art",
]

SEASONAL_TRENDS = {
    "summer": ["防晒测评", "水上乐园", "暑假plog", "凉鞋穿搭", "控油护肤"],
    "winter": ["冬季护肤", "羽绒服推荐", "圣诞礼物", "新年flag", "火锅推荐"],
    "spring": ["早春穿搭", "樱花季", "减肥打卡", "开学必备", "花粉过敏"],
    "autumn": ["秋季穿搭", "开学季", "中秋送礼", "秋冬口红", "换季护肤"],
}

CONTENT_TEMPLATES = [
    "OMG！{topic}也太绝了吧，姐妹们冲！",
    "不会还有人不知道{topic}吧？干货分享来啦！",
    "{topic}保姆级教程，手把手教你！",
    "周末就做{topic}，治愈感拉满~",
    "实测{topic}一个月，效果竟然...",
    "{topic}合集 | 闭眼入不踩雷！",
    "打工人自救指南：{topic}",
    "别再被割韭菜了！{topic}真实测评",
]

HASHTAG_DB: dict[str, list[Hashtag]] = {
    "lifestyle": [
        Hashtag("生活碎片", 12000000, 85000000, "lifestyle", ["日常分享", "plog", "记录生活"]),
        Hashtag("治愈系", 8900000, 62000000, "lifestyle", ["慢生活", "小确幸", "温暖"]),
        Hashtag("极简生活", 5600000, 38000000, "lifestyle", ["断舍离", "收纳", "整理"]),
    ],
    "tech": [
        Hashtag("AI工具", 9800000, 72000000, "tech", ["效率提升", "ChatGPT", "自动化"]),
        Hashtag("数码测评", 6700000, 45000000, "tech", ["手机", "电脑", "耳机"]),
        Hashtag("程序员日常", 4300000, 28000000, "tech", ["代码", "开发", "远程办公"]),
    ],
    "food": [
        Hashtag("美食探店", 15000000, 95000000, "food", ["网红店", "本地美食", "打卡"]),
        Hashtag("家常菜", 7800000, 52000000, "food", ["下厨房", "食谱", "一日三餐"]),
        Hashtag("零食推荐", 9200000, 68000000, "food", ["追剧零食", "办公室零食", "平价"]),
    ],
    "study": [
        Hashtag("研究生日常", 5600000, 35000000, "study", ["科研", "论文", "实验室"]),
        Hashtag("学习方法", 8900000, 58000000, "study", ["效率", "笔记", "考试"]),
        Hashtag("考研", 12000000, 85000000, "study", ["备考", "上岸", "计划表"]),
    ],
    "career": [
        Hashtag("职场干货", 11000000, 78000000, "career", ["简历", "面试", "涨薪"]),
        Hashtag("副业", 14000000, 92000000, "career", ["搞钱", "自由职业", "兼职"]),
        Hashtag("远程办公", 3200000, 21000000, "career", ["数字游民", "居家办公", "效率"]),
    ],
}


class TrendFetcher:
    """Fetches trending data from various sources."""

    def __init__(self, http_client: httpx.AsyncClient | None = None):
        self._client = http_client
        self._owned_client = http_client is None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=15.0)
        return self._client

    async def close(self) -> None:
        if self._owned_client and self._client is not None:
            await self._client.aclose()
            self._client = None

    async def get_trending_topics(
        self,
        category: str = "",
        limit: int = 10,
    ) -> list[TrendTopic]:
        """Get current trending topics, optionally filtered by category."""
        topics: list[TrendTopic] = []

        # Simulated trending data (in production, scrape real sources)
        raw_trends = [
            ("AI时代必备技能", "大家都在讨论如何用AI提升效率", 9850000),
            ("周末治愈vlog", "松弛感生活记录正在刷屏", 8720000),
            ("早春穿搭公式", "OOTD博主的穿搭秘诀", 7650000),
            ("副业搞钱思路", "打工人都在找的额外收入", 6980000),
            ("研究生自救指南", "开题/论文/毕业一条龙", 6540000),
            ("平价好物合集", "百元内提升幸福感", 5870000),
            ("清洁收纳整理", "换季大扫除进行时", 5230000),
            ("小众咖啡店探店", "城市角落里的宝藏店铺", 4890000),
            ("Python入门教程", "非科班学编程也能上手", 4560000),
            ("电影配酒系列", "今晚一个人慢慢看", 4120000),
            ("远程办公神器", "数字游民必备工具清单", 3890000),
            ("健身打卡记录", "夏天快到了，卷起来", 3560000),
            ("简历改写技巧", "改了简历就收到面试了", 3340000),
            ("多肉植物养护", "阳台党也能拥有小花园", 3120000),
            ("手冲咖啡入门", "在家也能喝到好咖啡", 2890000),
        ]

        for i, (title, desc, score) in enumerate(raw_trends[:limit], 1):
            topics.append(
                TrendTopic(
                    rank=i,
                    title=title,
                    description=desc,
                    hot_score=score,
                    category=category or "general",
                )
            )

        return topics

    async def get_hot_hashtags(
        self,
        category: str = "",
        limit: int = 10,
    ) -> list[Hashtag]:
        """Get popular hashtags by category."""
        all_tags: list[Hashtag] = []

        if category and category in HASHTAG_DB:
            all_tags = HASHTAG_DB[category]
        else:
            for tags in HASHTAG_DB.values():
                all_tags.extend(tags)

        # Sort by post count descending
        all_tags.sort(key=lambda h: h.post_count, reverse=True)
        return all_tags[:limit]

    async def generate_content_ideas(
        self,
        topic: str,
        category: str = "",
        count: int = 3,
    ) -> list[ContentIdea]:
        """Generate content ideas based on a topic."""
        ideas: list[ContentIdea] = []

        for i in range(count):
            template = random.choice(CONTENT_TEMPLATES)
            title = template.format(topic=topic)

            bodies = [
                f"最近被{category or topic}相关的笔记刷屏了！\n\n作为一个深耕{topic}的人，今天给姐妹们整理一份超全攻略。\n\n从入门到精通，看完这篇就够了！\n\n评论区告诉我你们最想看哪部分~",
                f"今天不废话，直接上干货！\n\n关于{topic}，你可能不知道的5个冷知识：\n\n1️⃣ 第一点...\n2️⃣ 第二点...\n\n建议先收藏再看！",
                f"终于找到了！\n\n{topic}的正确打开方式居然是这样...\n\n之前走了太多弯路，今天全部整理出来。\n\n新手必看！老手也可以查漏补缺~",
            ]
            body = bodies[i % len(bodies)]

            relevant_tags = []
            if category and category in HASHTAG_DB:
                relevant_tags = [h.name for h in HASHTAG_DB[category][:3]]

            ideas.append(
                ContentIdea(
                    title=title,
                    body=body,
                    hashtags=relevant_tags + [topic.replace(" ", ""), "干货分享", "必看"],
                    category=category or "general",
                    target_audience="对{topic}感兴趣的用户",
                    difficulty=random.choice(["easy", "medium", "medium", "hard"]),
                )
            )

        return ideas

    async def analyze_hashtag(self, hashtag: str) -> dict[str, Any]:
        """Analyze a specific hashtag's performance."""
        # Find matching hashtag in DB
        match = None
        for tags in HASHTAG_DB.values():
            for tag in tags:
                if tag.name == hashtag:
                    match = tag
                    break

        if match is None:
            return {
                "hashtag": hashtag,
                "found": False,
                "suggestion": "Tag not in trending database. Try a broader tag.",
            }

        return {
            "hashtag": match.name,
            "found": True,
            "post_count": match.post_count,
            "view_count": match.view_count,
            "category": match.category,
            "related_tags": match.related_tags,
            "estimated_engagement": "high"
            if match.post_count > 10000000
            else "medium"
            if match.post_count > 5000000
            else "low",
            "best_posting_time": (
                "morning" if match.category in ["study", "career", "tech"] else "evening"
            ),
        }

"""Tests for XHS Trend MCP Server."""

from __future__ import annotations

import pytest

from xhs_trend_mcp.scraper import TrendFetcher, TrendTopic, Hashtag, ContentIdea


@pytest.fixture
async def fetcher():
    f = TrendFetcher()
    yield f
    await f.close()


class TestTrendFetcher:
    async def test_get_trending_topics_default(self, fetcher):
        topics = await fetcher.get_trending_topics()
        assert len(topics) > 0
        assert len(topics) <= 10  # default limit
        assert all(isinstance(t, TrendTopic) for t in topics)
        assert topics[0].rank == 1
        assert topics[0].title != ""
        assert topics[0].hot_score > 0

    async def test_get_trending_topics_limit(self, fetcher):
        topics = await fetcher.get_trending_topics(limit=5)
        assert len(topics) == 5

    async def test_get_hot_hashtags_all(self, fetcher):
        tags = await fetcher.get_hot_hashtags()
        assert len(tags) > 0
        assert all(isinstance(t, Hashtag) for t in tags)
        # Should be sorted by post_count descending
        for i in range(len(tags) - 1):
            assert tags[i].post_count >= tags[i + 1].post_count

    async def test_get_hot_hashtags_by_category(self, fetcher):
        tags = await fetcher.get_hot_hashtags(category="tech")
        assert len(tags) > 0
        assert all(t.category == "tech" for t in tags)
        assert any(t.name == "AI工具" for t in tags)

    async def test_generate_content_ideas(self, fetcher):
        ideas = await fetcher.generate_content_ideas(
            topic="AI工具",
            category="tech",
            count=3,
        )
        assert len(ideas) == 3
        assert all(isinstance(i, ContentIdea) for i in ideas)
        assert all("AI工具" in i.title for i in ideas)
        assert all(len(i.hashtags) > 0 for i in ideas)

    async def test_generate_content_ideas_no_category(self, fetcher):
        ideas = await fetcher.generate_content_ideas(topic="副业", count=2)
        assert len(ideas) == 2
        assert all("副业" in i.title for i in ideas)

    async def test_analyze_hashtag_found(self, fetcher):
        result = await fetcher.analyze_hashtag("AI工具")
        assert result["found"] is True
        assert result["post_count"] > 0
        assert result["category"] == "tech"
        assert "related_tags" in result
        assert "estimated_engagement" in result

    async def test_analyze_hashtag_not_found(self, fetcher):
        result = await fetcher.analyze_hashtag("不存在的标签xyz123")
        assert result["found"] is False
        assert "suggestion" in result

    async def test_trend_topics_have_valid_ranks(self, fetcher):
        topics = await fetcher.get_trending_topics(limit=15)
        ranks = [t.rank for t in topics]
        assert ranks == list(range(1, 16))


class TestDataStructures:
    def test_trend_topic_creation(self):
        t = TrendTopic(rank=1, title="测试", hot_score=100)
        assert t.rank == 1
        assert t.title == "测试"
        assert t.description == ""
        assert t.category == ""

    def test_hashtag_with_related(self):
        h = Hashtag(name="测试", post_count=100, related_tags=["tag1", "tag2"])
        assert len(h.related_tags) == 2

    def test_content_idea_defaults(self):
        i = ContentIdea(title="标题", body="内容", hashtags=["tag1"])
        assert i.difficulty == "medium"
        assert i.category == ""

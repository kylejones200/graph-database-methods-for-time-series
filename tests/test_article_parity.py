"""Parity: the article's NetworkX code fence and the package build the same graph."""

import re
from pathlib import Path

import matplotlib.pyplot as plt
import pytest

from graph_time_series.config import ArticleSeriesConfig
from graph_time_series.data import build_article_readings
from graph_time_series.graph import build_time_series_graph, extract_temporal_subgraph

ARTICLE = Path(__file__).resolve().parents[1] / "article.md"


@pytest.fixture(scope="module")
def article_namespace() -> dict:
    """Execute the article's python fence as a reader would, without opening a window."""
    blocks = re.findall(r"```python\n(.*?)```", ARTICLE.read_text(encoding="utf-8"), re.S)
    assert len(blocks) == 1
    namespace: dict = {}
    original_show = plt.show
    plt.show = lambda *args, **kwargs: None
    try:
        exec(blocks[0], namespace)  # noqa: S102 - trusted, repo-local article code
    finally:
        plt.show = original_show
        plt.close("all")
    return namespace


def test_article_values_are_config_defaults(article_namespace):
    config = ArticleSeriesConfig()
    assert list(config.timestamps) == article_namespace["timestamps"]
    assert list(config.values) == article_namespace["values"]


def test_temporal_graph_matches_article(article_namespace):
    config = ArticleSeriesConfig()
    graph = build_time_series_graph(build_article_readings(config))
    temporal = extract_temporal_subgraph(graph, config.sensor_id)
    expected = article_namespace["G"]
    assert list(temporal.nodes) == list(expected.nodes)
    assert list(temporal.edges) == list(expected.edges)

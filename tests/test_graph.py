"""Tests for the property graph and the article's queries."""

import pandas as pd

from graph_time_series.graph import (
    build_time_series_graph,
    count_edges_by_type,
    extract_temporal_subgraph,
    find_anomalies,
    find_downstream_sensors,
    summarize_readings_above_threshold,
    walk_temporal_chain,
)


def make_readings() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "sensor_id": ["A", "A", "A", "B", "B"],
            # A's rows are out of order on purpose: the chain must follow time.
            "timestamp": ["t2", "t1", "t3", "t1", "t2"],
            "value": [120.0, 100.0, 111.0, 90.0, 130.0],
        }
    )


def test_graph_has_schema_nodes_and_edges():
    graph = build_time_series_graph(make_readings(), [("A", "B")])
    assert graph.number_of_nodes() == 7  # 2 sensors + 5 readings
    assert count_edges_by_type(graph) == {"NEXT": 3, "MEASURES": 5, "RELATES_TO": 1}
    assert graph.nodes["A@t1"] == {
        "label": "Time",
        "sensor_id": "A",
        "timestamp": "t1",
        "value": 100.0,
    }


def test_temporal_chain_follows_time_order():
    graph = build_time_series_graph(make_readings())
    assert walk_temporal_chain(graph, "A") == ["t1", "t2", "t3"]
    assert list(extract_temporal_subgraph(graph, "A").edges) == [("t1", "t2"), ("t2", "t3")]


def test_find_anomalies_is_strictly_above_threshold():
    graph = build_time_series_graph(make_readings())
    found = find_anomalies(graph, 111.0)
    assert found.values.tolist() == [["A", "t2", 120.0], ["B", "t2", 130.0]]
    assert find_anomalies(graph, 200.0).empty


def test_summary_matches_group_by():
    summary = summarize_readings_above_threshold(make_readings(), 110.0)
    assert summary.columns.tolist() == ["time_series_id", "avg_value", "max_value"]
    assert summary.values.tolist() == [["A", 115.5, 120.0], ["B", 130.0, 130.0]]


def test_downstream_sensors_follow_relations_only():
    graph = build_time_series_graph(make_readings(), [("A", "B")])
    assert find_downstream_sensors(graph, "A") == ["B"]
    assert find_downstream_sensors(graph, "B") == []

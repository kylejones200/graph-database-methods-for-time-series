"""Time series as a property graph in NetworkX, with the article's queries.

Node and edge labels follow the article's Neo4j schema: ``Time`` nodes carry a
timestamp and value, ``Sensor`` nodes carry an id, ``NEXT`` edges join consecutive
readings, ``MEASURES`` edges join a sensor to its readings, and ``RELATES_TO`` edges
join dependent sensors.
"""

from collections import Counter
from collections.abc import Iterable

import networkx as nx
import pandas as pd

from graph_time_series.data import SENSOR, TIMESTAMP, VALUE

TIME = "Time"  # node label: one reading
SENSOR_LABEL = "Sensor"  # node label: one sensor
NEXT = "NEXT"  # edge type: reading -> following reading of the same sensor
MEASURES = "MEASURES"  # edge type: sensor -> reading
RELATES_TO = "RELATES_TO"  # edge type: sensor -> dependent sensor
LABEL = "label"  # node attribute holding the node label
EDGE_TYPE = "type"  # edge attribute holding the edge type


def name_time_node(sensor_id: str, timestamp: str) -> str:
    """Return the node key of one reading, unique across sensors.

    Args:
        sensor_id: Sensor that took the reading.
        timestamp: ISO reading time.

    Returns:
        Key ``"<sensor_id>@<timestamp>"``.
    """
    return f"{sensor_id}@{timestamp}"


def build_time_series_graph(
    readings: pd.DataFrame, relations: Iterable[tuple[str, str]] = ()
) -> nx.DiGraph:
    """Build a property graph from a long readings table.

    Args:
        readings: Columns ``sensor_id``, ``timestamp``, ``value``.
        relations: Directed sensor dependencies to add as ``RELATES_TO`` edges.

    Returns:
        Directed graph with Time and Sensor nodes and NEXT, MEASURES, RELATES_TO edges.
    """
    graph = nx.DiGraph()
    for sensor_id, group in readings.groupby(SENSOR, sort=False):
        graph.add_node(sensor_id, **{LABEL: SENSOR_LABEL})
        ordered = group.sort_values(TIMESTAMP)
        previous = None
        for timestamp, value in zip(ordered[TIMESTAMP], ordered[VALUE], strict=True):
            node = name_time_node(sensor_id, timestamp)
            graph.add_node(
                node, **{LABEL: TIME, SENSOR: sensor_id, TIMESTAMP: timestamp, VALUE: value}
            )
            graph.add_edge(sensor_id, node, **{EDGE_TYPE: MEASURES})
            if previous is not None:
                graph.add_edge(previous, node, **{EDGE_TYPE: NEXT})
            previous = node
    for source, target in relations:
        graph.add_edge(source, target, **{EDGE_TYPE: RELATES_TO})
    return graph


def count_edges_by_type(graph: nx.DiGraph) -> dict[str, int]:
    """Count edges per type.

    Args:
        graph: Output of ``build_time_series_graph``.

    Returns:
        Edge type to count, in the order NEXT, MEASURES, RELATES_TO (zero counts kept).
    """
    counts = Counter(data[EDGE_TYPE] for _, _, data in graph.edges(data=True))
    return {edge_type: counts[edge_type] for edge_type in (NEXT, MEASURES, RELATES_TO)}


def walk_temporal_chain(graph: nx.DiGraph, sensor_id: str) -> list[str]:
    """Follow NEXT edges from a sensor's first reading.

    Args:
        graph: Output of ``build_time_series_graph``.
        sensor_id: Sensor whose series to walk.

    Returns:
        The sensor's timestamps in chain order.
    """
    readings = [n for n in graph.successors(sensor_id) if graph.nodes[n][LABEL] == TIME]
    starts = [n for n in readings if not any(_is_next(graph, p, n) for p in graph.predecessors(n))]
    chain: list[str] = []
    node = starts[0] if starts else None
    while node is not None:
        chain.append(graph.nodes[node][TIMESTAMP])
        node = next((s for s in graph.successors(node) if _is_next(graph, node, s)), None)
    return chain


def _is_next(graph: nx.DiGraph, source: str, target: str) -> bool:
    """Return True when the edge source -> target is a NEXT edge."""
    return graph.edges[source, target][EDGE_TYPE] == NEXT


def extract_temporal_subgraph(graph: nx.DiGraph, sensor_id: str) -> nx.DiGraph:
    """Return a sensor's NEXT chain with nodes relabelled by timestamp.

    This is the graph the article's NetworkX example draws.

    Args:
        graph: Output of ``build_time_series_graph``.
        sensor_id: Sensor whose series to extract.

    Returns:
        Directed graph whose nodes are timestamps and whose edges are NEXT steps.
    """
    chain = walk_temporal_chain(graph, sensor_id)
    temporal = nx.DiGraph()
    temporal.add_nodes_from(chain)
    temporal.add_edges_from(zip(chain[:-1], chain[1:], strict=True))
    return temporal


def find_anomalies(graph: nx.DiGraph, threshold: float) -> pd.DataFrame:
    """Return readings above a threshold: ``MATCH (t:Time) WHERE t.value > threshold``.

    Args:
        graph: Output of ``build_time_series_graph``.
        threshold: Readings strictly above this value (sensor units) are returned.

    Returns:
        Columns ``sensor_id``, ``timestamp``, ``value`` sorted by sensor then time.
    """
    rows = [
        {SENSOR: data[SENSOR], TIMESTAMP: data[TIMESTAMP], VALUE: data[VALUE]}
        for _, data in graph.nodes(data=True)
        if data[LABEL] == TIME and data[VALUE] > threshold
    ]
    table = pd.DataFrame(rows, columns=[SENSOR, TIMESTAMP, VALUE])
    return table.sort_values([SENSOR, TIMESTAMP], ignore_index=True)


def summarize_readings_above_threshold(readings: pd.DataFrame, threshold: float) -> pd.DataFrame:
    """Aggregate readings above a threshold per series, as the article's SQL-style query.

    ``SELECT time_series_id, AVG(value), MAX(value) ... WHERE value > threshold GROUP BY
    time_series_id``, with the sensor as the time series id.

    Args:
        readings: Columns ``sensor_id``, ``timestamp``, ``value``.
        threshold: Readings strictly above this value (sensor units) are aggregated.

    Returns:
        Columns ``time_series_id``, ``avg_value``, ``max_value``; one row per sensor with at
        least one reading above the threshold.
    """
    above = readings[readings[VALUE] > threshold]
    summary = above.groupby(SENSOR, sort=True)[VALUE].agg(avg_value="mean", max_value="max")
    return summary.rename_axis("time_series_id").reset_index()


def find_downstream_sensors(graph: nx.DiGraph, sensor_id: str) -> list[str]:
    """Return sensors reachable from a sensor along RELATES_TO edges.

    Used to list where an anomaly could cascade (the article's IoT use case).

    Args:
        graph: Output of ``build_time_series_graph``.
        sensor_id: Starting sensor.

    Returns:
        Reachable sensor ids, sorted.
    """
    relational = nx.DiGraph(
        (u, v) for u, v, data in graph.edges(data=True) if data[EDGE_TYPE] == RELATES_TO
    )
    if sensor_id not in relational:
        return []
    return sorted(nx.descendants(relational, sensor_id))

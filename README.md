# Graph Database Methods for Time Series

Companion code for the Medium article
[Graph Database Methods for Time Series](https://medium.com/@kyle-t-jones/graph-database-methods-for-time-series-7cb547d549da)
(published 2026-07-01). The post as published, with its code, is in [`article.md`](article.md).

## What the article shows

How to model a time series as a graph: `Time` nodes for readings, `Sensor` nodes for entities,
`NEXT` edges between consecutive readings, `MEASURES` edges from a sensor to its readings, and
relational edges between dependent sensors. The article writes the schema and an anomaly query
in Cypher for Neo4j, an aggregation query in a SQL-style syntax for TigerGraph, and draws a
three-reading series as a directed graph with NetworkX.

This package builds the same property graph in NetworkX (no database server needed), runs the
article's queries against it, and redraws the article's figure.

## Quick start

Requires [uv](https://docs.astral.sh/uv/).

```bash
uv sync --frozen
uv run python -m graph_time_series          # log results, write figures/time_series_graph.png
uv run python -m graph_time_series --show   # also display the figure
uv run pytest -q
```

Options (defaults are the article's values): `--threshold` (anomaly threshold, 110),
`--seed` and `--n-hours` (simulated IoT data), `--figures-dir`, `--output-log`. All settings
live in `src/graph_time_series/config.py`.

## Results

`uv run python -m graph_time_series` prints:

```
Article series (Sensor1, 3 hourly readings)
  Nodes: 4 (1 Sensor, 3 Time)
  Edges: 5 (2 NEXT, 3 MEASURES, 0 RELATES_TO)
  Temporal chain: 2023-01-01T00:00 -> 2023-01-01T01:00 -> 2023-01-01T02:00
  MATCH (t:Time) WHERE t.value > 110:
    no rows

Simulated IoT network (3 sensors x 24 hourly readings, seed 0)
  Nodes: 75 (3 Sensor, 72 Time)
  Edges: 143 (69 NEXT, 72 MEASURES, 2 RELATES_TO)
  MATCH (t:Time) WHERE t.value > 110:
    sensor_id        timestamp  value
      Sensor2 2023-01-01T20:00  116.9
  SELECT time_series_id, AVG(value), MAX(value) ... GROUP BY time_series_id:
    time_series_id  avg_value  max_value
           Sensor2      116.9      116.9
  Sensors downstream of each anomalous sensor (RELATES_TO):
    Sensor2: Sensor3

Figure: figures/time_series_graph.png
```

The same lines are saved in [`output.log`](output.log) (`--output-log` writes them elsewhere).
The article's three readings (100, 102, 105) are all below the 110 threshold, so its anomaly
query returns no rows; the simulated network (seed 0) has one reading above it.

![Time series as a graph](figures/time_series_graph.png)

## Article section to code

| Article section | Code |
|---|---|
| How to Model Time Series in a Graph Database | `graph.build_time_series_graph` (Time/Sensor nodes; NEXT, MEASURES, RELATES_TO edges) |
| Neo4j Step 2: Load Data (Cypher `CREATE`) | `data.build_article_readings`, `data.simulate_iot_readings`, `graph.build_time_series_graph` |
| Neo4j Step 3: Query Time Series (`MATCH ... WHERE t.value > 110`) | `graph.find_anomalies` |
| TigerGraph Query Example (`SELECT ... GROUP BY time_series_id`) | `graph.summarize_readings_above_threshold` |
| Use Cases: IoT cascading failures | `graph.find_downstream_sensors` |
| Visualizing Time Series in a Graph (NetworkX) | `graph.extract_temporal_subgraph`, `plotting.plot_time_series_graph` |
| All sections | `config.RunConfig`, `cli.run_analysis` |

`tests/test_article_parity.py` runs the article's NetworkX code fence and checks that the package
builds the same nodes and edges.

## Data

No external data. The article series is the three timestamps and values from the article
(`config.ArticleSeriesConfig`). The IoT network is a seeded generator (`data.simulate_iot_readings`):
three sensors, 24 hourly readings each, baseline 100 with noise (sd 3) and rare spikes (+15).

## Layout

```
article.md                the post as published
src/graph_time_series/    config.py, data.py, graph.py, plotting.py, cli.py (python -m graph_time_series)
tests/                    data, graph queries, CLI, and parity with the article's NetworkX code
figures/                  figure written by the CLI
```

## Disclaimer

Educational/demo code only. Not financial, safety, or engineering advice. Verify results
independently before any production or operational use.

## License

MIT, see [LICENSE](LICENSE).

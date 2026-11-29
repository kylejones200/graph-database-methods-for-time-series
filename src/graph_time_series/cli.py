"""Command line entry point: build the article's graphs, run its queries, draw its figure."""

import argparse
import logging
import sys
from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path

import networkx as nx
import pandas as pd

from graph_time_series.config import OUTPUT_LOG, REPO_ROOT, RunConfig
from graph_time_series.data import (
    SENSOR,
    TIMESTAMP,
    VALUE,
    build_article_readings,
    simulate_iot_readings,
)
from graph_time_series.graph import (
    build_time_series_graph,
    count_edges_by_type,
    extract_temporal_subgraph,
    find_anomalies,
    find_downstream_sensors,
    summarize_readings_above_threshold,
    walk_temporal_chain,
)
from graph_time_series.plotting import plot_time_series_graph

LOG_FORMAT = "%(message)s"  # bare report lines, no timestamps, so output.log is reproducible
VALUE_DECIMALS = 1  # readings are reported to 0.1 sensor units
CHAIN_ARROW = " -> "

logger = logging.getLogger(__name__)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse command line options; every default is the article's value.

    Args:
        argv: Arguments to parse; ``sys.argv[1:]`` when None.

    Returns:
        Parsed options.
    """
    defaults = RunConfig()
    parser = argparse.ArgumentParser(prog="graph_time_series", description=__doc__)
    parser.add_argument(
        "--threshold",
        type=float,
        default=defaults.query.threshold,
        help="Anomaly threshold in sensor units (article: 110).",
    )
    parser.add_argument("--seed", type=int, default=defaults.simulation.seed)
    parser.add_argument(
        "--n-hours",
        type=int,
        default=defaults.simulation.n_hours,
        help="Hourly readings per simulated sensor.",
    )
    parser.add_argument("--figures-dir", type=Path, default=defaults.plot.figures_dir)
    parser.add_argument("--show", action="store_true", help="Display the figure after saving.")
    parser.add_argument(
        "--output-log",
        type=Path,
        default=OUTPUT_LOG,
        help=f"File that receives a copy of every reported line (default: {OUTPUT_LOG.name}).",
    )
    return parser.parse_args(argv)


def build_config(args: argparse.Namespace) -> RunConfig:
    """Turn parsed options into a ``RunConfig``.

    Args:
        args: Output of ``parse_args``.

    Returns:
        Configuration with command line overrides applied.
    """
    defaults = RunConfig()
    return replace(
        defaults,
        query=replace(defaults.query, threshold=args.threshold),
        simulation=replace(defaults.simulation, seed=args.seed, n_hours=args.n_hours),
        plot=replace(defaults.plot, figures_dir=args.figures_dir, show=args.show),
    )


def describe_path(path: Path) -> str:
    """Return a path relative to the repository root when it lies inside it.

    Args:
        path: Any path.

    Returns:
        Repo-relative POSIX path, or the path unchanged when it is outside the repo.
    """
    try:
        return path.resolve().relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return str(path)


def log_table(table: pd.DataFrame, empty_text: str) -> None:
    """Log a table indented by four spaces, or a placeholder when it has no rows.

    Args:
        table: Table to log.
        empty_text: Line logged instead of an empty table.
    """
    if table.empty:
        logger.info("    %s", empty_text)
        return
    text = table.to_string(index=False, float_format=lambda v: f"{v:.{VALUE_DECIMALS}f}")
    for line in text.splitlines():
        logger.info("    %s", line)


def log_graph_summary(graph_name: str, graph: nx.DiGraph, n_sensors: int, n_readings: int) -> None:
    """Log node and edge counts of a time series graph.

    Args:
        graph_name: Heading for the block.
        graph: Output of ``build_time_series_graph``.
        n_sensors: Number of sensors in the graph.
        n_readings: Number of readings in the graph.
    """
    counts = count_edges_by_type(graph)
    edge_text = ", ".join(f"{n} {edge_type}" for edge_type, n in counts.items())
    logger.info("%s", graph_name)
    logger.info("  Nodes: %d (%d Sensor, %d Time)", graph.number_of_nodes(), n_sensors, n_readings)
    logger.info("  Edges: %d (%s)", graph.number_of_edges(), edge_text)


def run_analysis(config: RunConfig) -> dict[str, object]:
    """Build both graphs, run the article's queries, save the figure, log the results.

    Args:
        config: Run settings.

    Returns:
        Key results: graphs, chain, anomaly tables, summary table, figure path.
    """
    threshold = config.query.threshold
    article = build_article_readings(config.article)
    article_graph = build_time_series_graph(article)
    chain = walk_temporal_chain(article_graph, config.article.sensor_id)
    article_anomalies = find_anomalies(article_graph, threshold)

    log_graph_summary(
        f"Article series ({config.article.sensor_id}, {len(article)} hourly readings)",
        article_graph,
        n_sensors=1,
        n_readings=len(article),
    )
    logger.info("  Temporal chain: %s", CHAIN_ARROW.join(chain))
    logger.info("  MATCH (t:Time) WHERE t.value > %g:", threshold)
    log_table(article_anomalies[[TIMESTAMP, VALUE]], "no rows")

    sim = config.simulation
    readings = simulate_iot_readings(sim)
    iot_graph = build_time_series_graph(readings, sim.relations)
    iot_anomalies = find_anomalies(iot_graph, threshold)
    summary = summarize_readings_above_threshold(readings, threshold)

    logger.info("")
    log_graph_summary(
        f"Simulated IoT network ({len(sim.sensor_ids)} sensors x {sim.n_hours} hourly "
        f"readings, seed {sim.seed})",
        iot_graph,
        n_sensors=len(sim.sensor_ids),
        n_readings=len(readings),
    )
    logger.info("  MATCH (t:Time) WHERE t.value > %g:", threshold)
    log_table(iot_anomalies, "no rows")
    logger.info("  SELECT time_series_id, AVG(value), MAX(value) ... GROUP BY time_series_id:")
    log_table(summary, "no rows")
    logger.info("  Sensors downstream of each anomalous sensor (RELATES_TO):")
    for sensor_id in iot_anomalies[SENSOR].unique():
        downstream = find_downstream_sensors(iot_graph, sensor_id)
        logger.info("    %s: %s", sensor_id, ", ".join(downstream) or "none")

    figure = plot_time_series_graph(
        extract_temporal_subgraph(article_graph, config.article.sensor_id), config.plot
    )
    logger.info("")
    logger.info("Figure: %s", describe_path(figure))
    return {
        "article_graph": article_graph,
        "chain": chain,
        "article_anomalies": article_anomalies,
        "iot_graph": iot_graph,
        "iot_anomalies": iot_anomalies,
        "summary": summary,
        "figure": figure,
    }


def configure_logging(output_log: Path) -> logging.FileHandler:
    """Send report lines to stdout and to ``output_log`` (rewritten each run).

    Library warnings use the ``warnings`` module and go to stderr, so they stay
    out of the file.

    Args:
        output_log: File that receives a copy of every reported line.

    Returns:
        The file handler, for the caller to remove and close when the run ends.
    """
    output_log.parent.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(output_log, mode="w", encoding="utf-8")
    file_handler.setFormatter(logging.Formatter(LOG_FORMAT))
    logging.basicConfig(
        level=logging.INFO,
        format=LOG_FORMAT,
        handlers=[logging.StreamHandler(sys.stdout), file_handler],
    )
    root = logging.getLogger()
    if file_handler not in root.handlers:  # basicConfig is a no-op once root has handlers
        root.addHandler(file_handler)
    return file_handler


def main(argv: Sequence[str] | None = None) -> None:
    """Run the article's examples from the command line.

    Args:
        argv: Arguments to parse; ``sys.argv[1:]`` when None.
    """
    args = parse_args(argv)
    file_handler = configure_logging(args.output_log)
    try:
        run_analysis(build_config(args))
    finally:
        logging.getLogger().removeHandler(file_handler)
        file_handler.close()


if __name__ == "__main__":
    main()

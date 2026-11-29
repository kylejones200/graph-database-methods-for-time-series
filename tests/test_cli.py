"""Tests for the command line entry point."""

import logging
import re

from graph_time_series.cli import build_config, main, parse_args


def test_cli_overrides_reach_config(tmp_path):
    config = build_config(
        parse_args(["--threshold", "105", "--seed", "3", "--figures-dir", str(tmp_path)])
    )
    assert config.query.threshold == 105.0
    assert config.simulation.seed == 3
    assert config.plot.figures_dir == tmp_path


def test_cli_writes_log_and_figure(caplog, tmp_path):
    caplog.set_level(logging.INFO)
    output_log = tmp_path / "logs" / "output.log"
    main(["--figures-dir", str(tmp_path / "fig"), "--output-log", str(output_log)])
    text = output_log.read_text(encoding="utf-8")
    assert "Nodes: 4 (1 Sensor, 3 Time)" in text  # article series graph
    assert "Edges: 5 (2 NEXT, 3 MEASURES, 0 RELATES_TO)" in text
    assert "2023-01-01T00:00 -> 2023-01-01T01:00 -> 2023-01-01T02:00" in text
    assert (tmp_path / "fig" / "time_series_graph.png").stat().st_size > 0
    assert text == "".join(f"{record.getMessage()}\n" for record in caplog.records)


def test_threshold_below_article_values_returns_rows(caplog, tmp_path):
    caplog.set_level(logging.INFO)
    main(
        [
            "--threshold",
            "101",
            "--n-hours",
            "4",
            "--figures-dir",
            str(tmp_path),
            "--output-log",
            str(tmp_path / "o.log"),
        ]
    )
    assert re.search(r"2023-01-01T01:00\s+102\.0", caplog.text)
    assert re.search(r"2023-01-01T02:00\s+105\.0", caplog.text)

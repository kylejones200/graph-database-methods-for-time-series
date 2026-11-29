"""Tests for the readings tables."""

import pytest

from graph_time_series.config import ArticleSeriesConfig, SimulationConfig
from graph_time_series.data import build_article_readings, simulate_iot_readings


def test_article_readings_match_article_values():
    table = build_article_readings(ArticleSeriesConfig())
    assert table["timestamp"].tolist() == [
        "2023-01-01T00:00",
        "2023-01-01T01:00",
        "2023-01-01T02:00",
    ]
    assert table["value"].tolist() == [100.0, 102.0, 105.0]  # article's values list
    assert set(table["sensor_id"]) == {"Sensor1"}


def test_article_readings_reject_mismatched_lengths():
    with pytest.raises(ValueError):
        build_article_readings(ArticleSeriesConfig(values=(1.0,)))


def test_simulation_is_seeded_and_shaped():
    config = SimulationConfig(n_hours=10)
    first = simulate_iot_readings(config)
    assert first.equals(simulate_iot_readings(config))
    assert len(first) == len(config.sensor_ids) * 10
    assert first.groupby("sensor_id")["timestamp"].is_monotonic_increasing.all()
    assert first["timestamp"].iloc[1] == "2023-01-01T01:00"


def test_simulation_spikes_add_spike_size():
    calm = simulate_iot_readings(SimulationConfig(spike_probability=0.0, noise_sd=0.0))
    spiky = simulate_iot_readings(SimulationConfig(spike_probability=1.0, noise_sd=0.0))
    assert (calm["value"] == 100.0).all()
    assert (spiky["value"] == 115.0).all()  # baseline 100 + spike 15

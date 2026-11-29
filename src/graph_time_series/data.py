"""Readings tables: the article's three-point series and a seeded IoT network."""

import numpy as np
import pandas as pd

from graph_time_series.config import ArticleSeriesConfig, SimulationConfig

SENSOR = "sensor_id"  # column: sensor that took the reading
TIMESTAMP = "timestamp"  # column: ISO reading time, YYYY-MM-DDTHH:MM
VALUE = "value"  # column: reading in sensor units
TIMESTAMP_FORMAT = "%Y-%m-%dT%H:%M"  # the article's timestamp text format
HOURLY = "h"  # pandas frequency alias for one hour


def build_article_readings(config: ArticleSeriesConfig) -> pd.DataFrame:
    """Return the article's readings as a long table.

    Args:
        config: Sensor, timestamps and values from the article.

    Returns:
        Columns ``sensor_id``, ``timestamp``, ``value``; one row per reading.

    Raises:
        ValueError: If timestamps and values differ in length.
    """
    if len(config.timestamps) != len(config.values):
        raise ValueError("timestamps and values must have the same length")
    return pd.DataFrame(
        {
            SENSOR: config.sensor_id,
            TIMESTAMP: list(config.timestamps),
            VALUE: list(config.values),
        }
    )


def simulate_iot_readings(config: SimulationConfig) -> pd.DataFrame:
    """Simulate hourly readings for each sensor: baseline plus noise plus rare spikes.

    Args:
        config: Seed, sensors, period and noise settings.

    Returns:
        Columns ``sensor_id``, ``timestamp``, ``value``; sensors in config order, each
        with ``n_hours`` readings in time order. Values are rounded to 0.1 sensor units.
    """
    rng = np.random.default_rng(config.seed)
    times = pd.date_range(config.start, periods=config.n_hours, freq=HOURLY)
    stamps = times.strftime(TIMESTAMP_FORMAT).tolist()
    frames = []
    for sensor in config.sensor_ids:
        noise = rng.normal(0.0, config.noise_sd, config.n_hours)
        spikes = rng.random(config.n_hours) < config.spike_probability
        values = config.baseline_value + noise + spikes * config.spike_size
        frames.append(pd.DataFrame({SENSOR: sensor, TIMESTAMP: stamps, VALUE: values.round(1)}))
    return pd.concat(frames, ignore_index=True)

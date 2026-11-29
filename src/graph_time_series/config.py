"""Run settings for the article's examples.

Every default is the value used in the article, so ``python -m graph_time_series``
reproduces it. Readings are in arbitrary sensor units; timestamps are hourly ISO strings
(``YYYY-MM-DDTHH:MM``) as in the article's Cypher and NetworkX code.
"""

from dataclasses import dataclass, field
from pathlib import Path

# Repository layout: this file is src/graph_time_series/config.py, so the root is two up.
REPO_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_LOG = REPO_ROOT / "output.log"  # copy of every reported line, rewritten each run
FIGURES_DIR = REPO_ROOT / "figures"  # figures written by the CLI


@dataclass(frozen=True)
class ArticleSeriesConfig:
    """The three hourly readings used in the article's Neo4j and NetworkX examples.

    Attributes:
        sensor_id: Sensor that measures the series (the article's ``Sensor1``).
        timestamps: Reading times, ISO ``YYYY-MM-DDTHH:MM``.
        values: Reading values in sensor units, one per timestamp.
    """

    sensor_id: str = "Sensor1"
    timestamps: tuple[str, ...] = ("2023-01-01T00:00", "2023-01-01T01:00", "2023-01-01T02:00")
    values: tuple[float, ...] = (100.0, 102.0, 105.0)


@dataclass(frozen=True)
class SimulationConfig:
    """Seeded IoT network for the anomaly and aggregation queries.

    The article's Step 2 loads "simulated IoT data"; this generator produces a few
    sensors with hourly readings around a baseline and occasional spikes.

    Attributes:
        seed: Seed for ``numpy.random.default_rng``.
        sensor_ids: Sensors in the network.
        relations: Directed sensor-to-sensor dependencies (relational edges), as in the
            article's ``Sensor1 -> Sensor2`` schema.
        start: First reading time, ISO ``YYYY-MM-DDTHH:MM``.
        n_hours: Number of hourly readings per sensor.
        baseline_value: Mean reading in sensor units.
        noise_sd: Standard deviation of reading noise, in sensor units.
        spike_probability: Chance that a reading carries a spike (0 to 1).
        spike_size: Value added to a spiked reading, in sensor units.
    """

    seed: int = 0
    sensor_ids: tuple[str, ...] = ("Sensor1", "Sensor2", "Sensor3")
    relations: tuple[tuple[str, str], ...] = (("Sensor1", "Sensor2"), ("Sensor2", "Sensor3"))
    start: str = "2023-01-01T00:00"
    n_hours: int = 24
    baseline_value: float = 100.0
    noise_sd: float = 3.0
    spike_probability: float = 0.05
    spike_size: float = 15.0


@dataclass(frozen=True)
class QueryConfig:
    """Settings for the anomaly queries.

    Attributes:
        threshold: Readings strictly above this value (sensor units) are anomalies;
            110 in the article's ``WHERE t.value > 110``.
    """

    threshold: float = 110.0


@dataclass(frozen=True)
class PlotConfig:
    """Settings for the time-series-as-a-graph figure.

    Attributes:
        figures_dir: Directory that receives the figure.
        layout_seed: Seed for ``networkx.spring_layout`` so the figure is repeatable.
        node_size: Node marker area in points squared (500 in the article).
        arrow_size: Arrow head size in points (20 in the article).
        show: Display the figure after saving it.
    """

    figures_dir: Path = FIGURES_DIR
    layout_seed: int = 0
    node_size: int = 500
    arrow_size: int = 20
    show: bool = False


@dataclass(frozen=True)
class RunConfig:
    """All settings for one CLI run."""

    article: ArticleSeriesConfig = field(default_factory=ArticleSeriesConfig)
    simulation: SimulationConfig = field(default_factory=SimulationConfig)
    query: QueryConfig = field(default_factory=QueryConfig)
    plot: PlotConfig = field(default_factory=PlotConfig)

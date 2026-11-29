"""Draw a time series as a graph, in the shared article style."""

from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx

from graph_time_series.config import PlotConfig

STYLE_PATH = Path(__file__).with_name("article.mplstyle")  # shared Medium article style
NODE_FACE_COLOR = "white"  # nodes are outlined, not filled, so labels stay readable
NODE_EDGE_COLOR = "black"
EDGE_COLOR = "black"
LABEL_FONT_SIZE = 9  # points; timestamps are long labels
AXES_MARGIN = 0.3  # fraction of the data range left around nodes so labels are not clipped
FIGURE_NAME = "time_series_graph.png"
TITLE = "Time Series as a Graph"  # the article's figure title


def plot_time_series_graph(temporal: nx.DiGraph, config: PlotConfig) -> Path:
    """Draw timestamps as nodes joined by sequential edges, save, then optionally show.

    Args:
        temporal: Output of ``graph.extract_temporal_subgraph``.
        config: Output directory, layout seed and marker sizes.

    Returns:
        Path of the saved figure.
    """
    plt.style.use(STYLE_PATH)
    fig, ax = plt.subplots()
    pos = nx.spring_layout(temporal, seed=config.layout_seed)
    nx.draw(
        temporal,
        pos,
        ax=ax,
        with_labels=True,
        node_size=config.node_size,
        node_color=NODE_FACE_COLOR,
        edgecolors=NODE_EDGE_COLOR,
        edge_color=EDGE_COLOR,
        arrowsize=config.arrow_size,
        font_family="serif",
        font_size=LABEL_FONT_SIZE,
    )
    ax.margins(AXES_MARGIN)
    ax.set_title(TITLE)
    path = config.figures_dir / FIGURE_NAME
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    if config.show:
        plt.show()
    plt.close(fig)
    return path

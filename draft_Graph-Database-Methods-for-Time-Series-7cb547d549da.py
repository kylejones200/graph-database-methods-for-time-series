# Description: Short example for Graph Database Methods for Time Series.


import matplotlib.pyplot as plt
import networkx as nx


def main():
    # CREATE (:Time {timestamp: "2023-01-01T00:00", value: 100})-[:NEXT]->(:Time {timestamp: "2023-01-01T01:00", value: 102})
    # CREATE (:Sensor {id: "Sensor1"})-[:MEASURES]->(:Time {timestamp: "2023-01-01T00:00"});

    # MATCH (t:Time)
    # WHERE t.value > 110
    # RETURN t.timestamp, t.value

    # SELECT time_series_id, AVG(value) as avg_value, MAX(value) as max_value
    # FROM time_series
    # WHERE value > threshold
    # GROUP BY time_series_id


    # Create a directed graph
    G = nx.DiGraph()

    # Add nodes (timestamps) and edges (sequential relationships)
    timestamps = ["2023-01-01T00:00", "2023-01-01T01:00", "2023-01-01T02:00"]
    values = [100, 102, 105]
    for i in range(len(timestamps) - 1):
        G.add_edge(timestamps[i], timestamps[i + 1])

    # Plot the graph
    pos = nx.spring_layout(G)
    nx.draw(G, pos, with_labels=True, node_size=500, node_color="skyblue", arrowsize=20)
    plt.title("Time Series as a Graph")
    plt.show()


if __name__ == "__main__":
    main()

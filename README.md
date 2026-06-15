# Graph Database Methods for Time Series

Published: draft
Medium: [https://medium.com/@kyle-t-jones/graph-database-methods-for-time-series-7cb547d549da](https://medium.com/@kyle-t-jones/graph-database-methods-for-time-series-7cb547d549da)

## Business context

Time series data, traditionally stored in relational or time-series-specific databases, can also benefit from the flexibility and expressiveness of graph databases. While graph databases like Neo4j, ArangoDB, and TigerGraph are not inherently designed for time series data, they can be adapted to model and analyze such data effectively. The use of graph databases for time series provides new opportunities for complex queries, relationships, and insights, especially when time series data is interconnected with other entities.

Graph databases are a good fit when:

1. Relationships are key — there are complex relationships between time series or with other entities (e.g., sensors in IoT networks or financial transactions).
2. Dynamic queries — you need to perform exploratory queries involving relationships, such as "find all time series related to a specific event or anomaly."
3. Network analysis — you want to analyze the influence of one time series on another, like propagation of trends or anomalies.
4. Time relationships — temporal relationships, like sequential events or causal chains, are essential.

Time series can be modeled in a graph database using nodes and edges, such as:

- Time Nodes: Represent individual timestamps or time intervals.
- Entity Nodes: Represent entities associated with the time series (e.g., sensors, devices, financial instruments).

## Companion code

Companion materials for the Medium article on graph database methods for time series — see `article.md` for the full narrative, and `draft_Graph-Database-Methods-for-Time-Series-7cb547d549da.py` for a small NetworkX example visualizing a time series as a sequence of connected timestamp nodes.

## Disclaimer

Educational/demo code only. Not financial, safety, or engineering advice. Use at your own risk. Verify results independently before any production or operational use.

## License

MIT — see [LICENSE](LICENSE).
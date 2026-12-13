# Executable analytical SQL

These eight read-only examples run against the same validated SQLite database as the local application. Parameters are bound, never interpolated from user input. They complement the [synthetic operational queries](../../operational-case/sql/) and [case reproduction query](../../case-study/reproduce.sql).

| Query | Technique | Check or interpretation |
|---|---|---|
| 01 exact-period benchmark | CTE, joins, aggregation | Rideout HF 22.0; CA mean 21.4102564, numeric n 273 |
| 02 missingness | Conditional aggregation | Numeric plus missing equals supported rows; genuine zeros counted separately |
| 03 unmatched identifiers | Left join and anti-match | 38 unmatched CCNs and 275 quarantined source rows |
| 04 duplicate grain | GROUP BY / HAVING | No duplicate facility-measure-period-snapshot records |
| 05 lineage | Fact-to-source join | Original CSV row, source URL and immutable checksum |
| 06 observation inventory | LAG window | Earlier-period inventory only; no automatic change calculation |
| 07 official reference | Correlated latest-source selection | CMS US 21.3, official CA unavailable for this measure-period |
| 08 query plan | SQLite EXPLAIN QUERY PLAN | Fact composite key supports facility/measure/period lookup |

Run `python -m scripts.verify_sql_library` after ingestion. [Executed results](../../reports/sql-library-verification.json) include parameters, every query hash, result rows and the actual plan. Verification independently checks the clinical baseline, peer count/mean, missingness balance and unresolved identifier totals. Full original-row reconciliation is separate: `python -m etl.reconcile`.

Queries 01-07 use broadly portable relational constructs; 08 is SQLite-specific. The PostgreSQL/dbt verification path is documented in [engineering validation](../../ENGINEERING_VERIFICATION.md). Portability is not claimed from text inspection alone. The current snapshot contains one current comparable period for most measures, so LAG can return null. Adding history does not itself establish method comparability or authorize SPC.

The key plan is evidence of index selection, not a measured production SLA. Performance depends on workload, cardinality, concurrency and database configuration. Additional indexes should follow measured queries and write-cost review.

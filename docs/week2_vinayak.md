# Week 2 write-up: Vinayak Badola (FOCUS, ClickHouse, dbt)

## Done this week
- Converted the AWS data to the 14 shared FOCUS columns with service categories.
- Created the ClickHouse FOCUS table, partitioned by month, and loaded 10 million rows.
- Speed test: monthly SUM(EffectiveCost) over 10M rows, slowest of 10 runs 0.08 seconds.
- Added a schema checker, a 10M-row scale script and 13 mapping tests.
- Wrote the README and the demo outline.
- Took over the dbt work: cost by day, account and service category, with tests, plus 5 sample queries.

## Challenges
ClickHouse ran out of memory on large batches, so I loaded smaller ones. A merge conflict broke the AWS generator, and I restored it from the last good commit.

## Next
Add the Azure data, run the full pipeline from main and rehearse the demo.

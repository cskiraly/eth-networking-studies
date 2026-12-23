-- Share of one hour's mainnet block transactions that each Xatu mempool sentry saw before the
-- block's slot started, by count, by size and by gas limit. {T0} and {T1} bound the blocks' slot
-- start times; the mempool lookback starts {LOOKBACK} before {T0}. Not run by run.sh; its output for
-- 2026-12-08 10:00-11:00 UTC with a 2-hour lookback is out/2026-12-08_10-00-00/coverage_per_sentry.json,
-- from: panda clickhouse query-raw clickhouse-raw "<this file with the placeholders filled, comments removed>".
WITH bt AS (
  SELECT hash, any(size) AS size, any(gas) AS gas, any(type) AS type, min(slot_start_date_time) AS t0
  FROM canonical_beacon_block_execution_transaction
  WHERE meta_network_name = 'mainnet'
    AND slot_start_date_time >= toDateTime('{T0}') AND slot_start_date_time < toDateTime('{T1}')
  GROUP BY hash
),
seen AS (
  SELECT meta_client_name AS sentry, meta_client_implementation AS impl, hash, min(event_date_time) AS first_seen
  FROM mempool_transaction
  WHERE meta_network_name = 'mainnet'
    AND event_date_time >= toDateTime('{T0}') - INTERVAL {LOOKBACK}
    AND event_date_time < toDateTime('{T1}')
    AND hash GLOBAL IN (SELECT hash FROM bt)
  GROUP BY sentry, impl, hash
)
SELECT sentry, impl,
  countIf(first_seen < t0) AS n_seen,
  sumIf(size, first_seen < t0) AS bytes_seen,
  sumIf(gas, first_seen < t0) AS gas_seen,
  (SELECT count() FROM bt) AS n_all,
  (SELECT sum(size) FROM bt) AS bytes_all,
  (SELECT sum(gas) FROM bt) AS gas_all
FROM seen GLOBAL INNER JOIN bt USING (hash)
GROUP BY sentry, impl
ORDER BY bytes_seen DESC

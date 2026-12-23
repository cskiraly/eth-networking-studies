-- Share of one hour's mainnet block transactions that any Xatu mempool sentry saw, by transaction
-- type, at three cutoffs: before the slot's start, before 4 s into the slot, and at any time in the
-- window. {T0} and {T1} bound the blocks' slot start times; the mempool lookback starts {LOOKBACK}
-- before {T0}. A transaction no sentry saw gets first_seen 1970 from the LEFT JOIN, so every
-- "seen" condition also requires first_seen after 2001.
WITH bt AS (
  SELECT hash, any(size) AS size, any(gas) AS gas, any(type) AS type, min(slot_start_date_time) AS t0
  FROM canonical_beacon_block_execution_transaction
  WHERE meta_network_name = 'mainnet'
    AND slot_start_date_time >= toDateTime('{T0}') AND slot_start_date_time < toDateTime('{T1}')
  GROUP BY hash
),
seen AS (
  SELECT hash, min(event_date_time) AS first_seen
  FROM mempool_transaction
  WHERE meta_network_name = 'mainnet'
    AND event_date_time >= toDateTime('{T0}') - INTERVAL {LOOKBACK}
    AND event_date_time < toDateTime('{T1}') + INTERVAL 1 MINUTE
    AND hash GLOBAL IN (SELECT hash FROM bt)
  GROUP BY hash
)
SELECT type,
  count() AS n_all, sum(size) AS bytes_all, sum(gas) AS gas_all,
  countIf(first_seen > toDateTime64('2001-01-01', 3) AND first_seen < t0) AS n_before_slot,
  sumIf(size, first_seen > toDateTime64('2001-01-01', 3) AND first_seen < t0) AS bytes_before_slot,
  sumIf(gas, first_seen > toDateTime64('2001-01-01', 3) AND first_seen < t0) AS gas_before_slot,
  countIf(first_seen > toDateTime64('2001-01-01', 3) AND first_seen < t0 + INTERVAL 4 SECOND) AS n_before_4s,
  sumIf(size, first_seen > toDateTime64('2001-01-01', 3) AND first_seen < t0 + INTERVAL 4 SECOND) AS bytes_before_4s,
  countIf(first_seen > toDateTime64('2001-01-01', 3)) AS n_ever,
  sumIf(size, first_seen > toDateTime64('2001-01-01', 3)) AS bytes_ever
FROM bt GLOBAL LEFT JOIN seen USING (hash)
GROUP BY type
ORDER BY type

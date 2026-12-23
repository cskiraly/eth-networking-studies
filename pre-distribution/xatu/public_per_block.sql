-- Per block of one hour: the transactions any Xatu sentry saw before the slot started (the public
-- set), their count and size, and the block's totals. {T0}, {T1}, {LOOKBACK} as in the other files.
WITH bt AS (
  SELECT hash, any(size) AS size, min(slot) AS slot, min(slot_start_date_time) AS t0
  FROM canonical_beacon_block_execution_transaction
  WHERE meta_network_name = 'mainnet'
    AND slot_start_date_time >= toDateTime('{T0}') AND slot_start_date_time < toDateTime('{T1}')
  GROUP BY hash
),
u AS (
  SELECT hash, min(event_date_time) AS first_seen
  FROM mempool_transaction
  WHERE meta_network_name = 'mainnet'
    AND event_date_time >= toDateTime('{T0}') - INTERVAL {LOOKBACK}
    AND event_date_time < toDateTime('{T1}')
    AND hash GLOBAL IN (SELECT hash FROM bt)
  GROUP BY hash
)
SELECT slot, count() AS n_all, sum(size) AS bytes_all,
  countIf(first_seen > toDateTime64('2001-01-01', 3) AND first_seen < t0) AS n_pub,
  sumIf(size, first_seen > toDateTime64('2001-01-01', 3) AND first_seen < t0) AS bytes_pub
FROM bt GLOBAL LEFT JOIN u USING (hash)
GROUP BY slot
ORDER BY slot

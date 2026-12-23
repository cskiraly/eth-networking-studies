-- Per sentry and block of one hour: how many of the block's public transactions (seen by any
-- sentry before the slot started) this sentry saw before the slot started, and their size.
-- A node's miss in a block is the block's public count less this count. {T0}, {T1}, {LOOKBACK}
-- as in the other files.
WITH bt AS (
  SELECT hash, any(size) AS size, min(slot) AS slot, min(slot_start_date_time) AS t0
  FROM canonical_beacon_block_execution_transaction
  WHERE meta_network_name = 'mainnet'
    AND slot_start_date_time >= toDateTime('{T0}') AND slot_start_date_time < toDateTime('{T1}')
  GROUP BY hash
),
sv AS (
  SELECT meta_client_name AS sentry, meta_client_implementation AS impl, hash, min(event_date_time) AS first_seen
  FROM mempool_transaction
  WHERE meta_network_name = 'mainnet'
    AND event_date_time >= toDateTime('{T0}') - INTERVAL {LOOKBACK}
    AND event_date_time < toDateTime('{T1}')
    AND hash GLOBAL IN (SELECT hash FROM bt)
  GROUP BY sentry, impl, hash
)
SELECT sentry, impl, slot, count() AS n_seen, sum(size) AS bytes_seen
FROM sv GLOBAL INNER JOIN bt USING (hash)
WHERE first_seen < t0
GROUP BY sentry, impl, slot
ORDER BY sentry, impl, slot

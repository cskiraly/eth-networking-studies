-- The Xatu mempool sentries of one hour with the country Xatu records for each (its geo field,
-- from the client's address), and how many transactions each reported. {T0} and {T1} bound the
-- hour; run as in run.sh. Its outputs are out/<hour>/sentry_geo.json.
SELECT meta_client_name AS sentry, meta_client_implementation AS impl,
  meta_client_geo_country_code AS country, count() AS events, uniqExact(hash) AS txs
FROM mempool_transaction
WHERE meta_network_name = 'mainnet'
  AND event_date_time >= toDateTime('{T0}') AND event_date_time < toDateTime('{T1}')
GROUP BY sentry, impl, country
ORDER BY sentry, impl, country

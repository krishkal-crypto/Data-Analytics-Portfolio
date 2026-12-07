CREATE VIEW alarm_events AS
WITH transitions AS (
    SELECT *,
           lag(alarm, 1, '') OVER (PARTITION BY scenario ORDER BY tick) AS previous
    FROM telemetry
), episodes AS (
    SELECT *,
           sum(alarm <> previous) OVER (PARTITION BY scenario ORDER BY tick) AS event
    FROM transitions
)
SELECT scenario, alarm, min(tick) AS first_second, max(tick) AS last_second,
       count(*) AS samples
FROM episodes
WHERE alarm <> ''
GROUP BY scenario, alarm, event;

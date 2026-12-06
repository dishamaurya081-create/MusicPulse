
-- ------------------------------------------------------------
-- 11. EXPLICIT VS NON-EXPLICIT TRACK ANALYSIS
-- ------------------------------------------------------------

SELECT
    CASE
        WHEN EXPLICIT_FLAG = 1 THEN 'Explicit'
        WHEN EXPLICIT_FLAG = 0 THEN 'Non-Explicit'
        ELSE 'Unknown'
    END AS CONTENT_TYPE,
    COUNT(*) AS TOTAL_TRACKS,
    ROUND(AVG(POPULARITY), 2) AS AVG_POPULARITY,
    SUM(STREAM_COUNT) AS TOTAL_STREAMS
FROM FACT_TRACKS
GROUP BY EXPLICIT_FLAG
ORDER BY TOTAL_STREAMS DESC;

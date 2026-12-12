-- DuckDB, run from the folder containing each downloaded release.
-- No extension, network access, disease ancestry expansion or model output needed.
SET threads = 2;
SELECT studyId, traitFromSource, traitFromSourceMappedIds, diseaseIds, nCases, nControls
FROM read_parquet('study/*.parquet')
WHERE regexp_matches(studyId, '^FINNGEN_R[0-9]+_(CARDIAC_ARRHYTM|J10_COPD)$')
ORDER BY studyId;

WITH suspect AS (
    SELECT DISTINCT id AS studyLocusId
    FROM read_parquet('credible_set/*.parquet')
    WHERE regexp_matches(studyId, '^FINNGEN_R[0-9]+_CARDIAC_ARRHYTM$')
),
selected AS (
    SELECT e.targetId, c.cutoff, count(*) AS n,
           count(s.studyLocusId) AS from_arrhythmia
    FROM read_parquet('evidence_gwas_credible_sets/*.parquet') e
    CROSS JOIN (VALUES (0.0), (0.5), (0.8)) AS c(cutoff)
    LEFT JOIN suspect s USING(studyLocusId)
    WHERE e.diseaseId = 'MONDO_0005002' AND e.score >= c.cutoff
    GROUP BY e.targetId, c.cutoff
)
SELECT cutoff, sum(n) AS records, count(*) AS targets,
       sum(from_arrhythmia) AS matched_records,
       count(*) FILTER (WHERE from_arrhythmia > 0) AS matched_targets,
       count(*) FILTER (WHERE from_arrhythmia = n) AS only_this_source,
       count(*) FILTER (WHERE from_arrhythmia < n) AS after_exclusion
FROM selected GROUP BY cutoff ORDER BY cutoff;

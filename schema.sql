CREATE TABLE projects (project TEXT PRIMARY KEY);
CREATE TABLE subjects (
    subject TEXT PRIMARY KEY, project TEXT NOT NULL REFERENCES projects,
    condition TEXT NOT NULL, age INTEGER NOT NULL, sex TEXT NOT NULL,
    treatment TEXT NOT NULL, response TEXT CHECK(response IN ('yes','no'))
);
CREATE TABLE samples (
    sample TEXT PRIMARY KEY, subject TEXT NOT NULL REFERENCES subjects,
    sample_type TEXT NOT NULL, time_from_treatment_start INTEGER NOT NULL
);
CREATE TABLE populations (population TEXT PRIMARY KEY);
CREATE TABLE counts (
    sample TEXT NOT NULL REFERENCES samples, population TEXT NOT NULL REFERENCES populations,
    count INTEGER NOT NULL CHECK(count >= 0), PRIMARY KEY(sample,population)
);
CREATE VIEW frequencies AS
WITH totals AS (SELECT sample, SUM(count) AS total_count FROM counts GROUP BY sample)
SELECT sample,total_count,population,count,100.0*count/NULLIF(total_count,0) AS percentage
FROM counts JOIN totals USING(sample);
CREATE VIEW trial_samples AS
SELECT * FROM samples JOIN subjects USING(subject)
WHERE condition='melanoma' AND treatment='miraclib' AND sample_type='PBMC';
CREATE VIEW baseline AS SELECT * FROM trial_samples WHERE time_from_treatment_start=0;

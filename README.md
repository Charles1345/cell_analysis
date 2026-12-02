# Loblaw Bio immune cell analysis

This project follows 3,500 subjects across 10,500 blood samples. The dashboard shows the composition of each sample, compares response groups in the melanoma trial, and lets you inspect the day-zero cohort.

## Run in GitHub Codespaces

Open a Codespace on the repository and run these commands from its root with Python 3.10 or later and Make installed.

```sh
make setup
make pipeline
make dashboard
```

Open port **8000** from the Codespaces **Ports** panel using **Open in Browser**. The forwarded URL is specific to your Codespace. On your own machine, open the [local dashboard](http://localhost:8000/). You can also open [the generated dashboard](results/index.html) directly from disk after running the pipeline. The charts and filters work offline. CSV download links point to sibling files in the results directory.

## Data and outputs

Running `python load_data.py` reads the CSV and creates `trial.db` next to the script. The loader checks that each subject’s metadata is consistent across visits and replaces the database only after a successful import. In the source, the sample ID is named `sample`, indication is `condition`, and gender is recorded as `sex`. Blank response values become SQL NULL. The recorded treatment values are miraclib, phauximab, and none.

The [schema](schema.sql) links projects to subjects and subjects to samples. Each count references a sample and a population, with that pair as its primary key. The frequencies view sums the five counts within each sample and divides each count by that total. A sample with a zero total would have an undefined percentage.

The pipeline runs the loader followed by `analysis.py`. The latter queries SQLite and exports the dashboard plus these tables under `results/`.

| File | Contents |
| --- | --- |
| frequencies.csv | One row per sample and population, 52,500 rows |
| statistics.csv | Subject counts, group means and medians, t and U statistics, raw and Holm-adjusted p-values |
| baseline.csv | All qualifying melanoma PBMC day-zero samples from miraclib-treated subjects |
| baseline_by_project.csv | Sample counts per project |
| baseline_by_response.csv, baseline_by_sex.csv | Distinct subject counts |
| baseline_male_b_cells.csv | Mean baseline B-cell count for male melanoma responders across all treatments and sample types |

## What the response comparison shows

The comparison includes 1,968 melanoma PBMC samples from 656 miraclib-treated subjects with a known response. Each subject provided samples on days 0, 7, and 14. For each population, we average each subject’s three sample percentages before comparing responders with non-responders. This gives each person one observation and equal weight. The five boxplots show those same subject-level values.

Welch’s two-sample t-test compares mean frequencies, while Mann–Whitney U compares ranks. Both are two-sided. We apply Holm correction across all ten comparisons at a family-wise threshold of 0.05. Responders had a higher mean CD4 T-cell frequency (30.54% versus 29.90%, t = 2.85, raw p = 0.00451, adjusted p = 0.0451). The rank test for CD4 T cells did not reach that threshold (U = 59,855, raw p = 0.0124, adjusted p = 0.1118). Neither test detected a significant difference for the other four populations. Because the averages include post-treatment visits, these results describe an association over follow-up and do not establish baseline predictive accuracy.

## Day-zero results

There were 384 qualifying samples from prj1 and 272 from prj3. The cohort contained 331 responders and 325 non-responders, with 344 male and 312 female subjects.

The final question broadens the cohort to all sample and treatment types. Across the 485 day-zero samples from male melanoma responders, the mean B-cell count was **10,206.15**.

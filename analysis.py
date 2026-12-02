import csv
import json
import sqlite3
from contextlib import closing
from statistics import mean, median

from scipy.stats import mannwhitneyu, ttest_ind

from load_data import DB, POPULATIONS, ROOT

OUT = ROOT / "results"


def records(conn, sql):
    return [dict(row) for row in conn.execute(sql)]


def export(name, rows):
    with (OUT / name).open("w", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def compare(conn):
    rows = records(conn, """
        SELECT population, subject, response, AVG(percentage) AS frequency
        FROM frequencies JOIN trial_samples USING(sample)
        WHERE response IN ('yes','no') GROUP BY population,subject,response
    """)
    stats, groups = [], {}
    for pop in POPULATIONS:
        groups[pop] = {r: [x['frequency'] for x in rows if x['population'] == pop
                           and x['response'] == r] for r in ('yes', 'no')}
        yes, no = groups[pop].values()
        test = mannwhitneyu(yes, no, alternative="two-sided", method="asymptotic")
        welch = ttest_ind(yes, no, equal_var=False)
        stats.append(dict(population=pop, responders=len(yes), nonresponders=len(no),
                          median_yes=median(yes), median_no=median(no),
                          mean_yes=mean(yes), mean_no=mean(no),
                          welch_t=welch.statistic, welch_p=float(welch.pvalue),
                          U=test.statistic, p=float(test.pvalue)))
    comparisons = [(row[key], row, adjusted) for row in stats
                   for key, adjusted in [('p', 'holm_p'), ('welch_p', 'welch_holm_p')]]
    bound = 0
    for i, (p_value, row, adjusted) in enumerate(sorted(comparisons, key=lambda entry: entry[0])):
        bound = max(bound, min(1, (len(comparisons) - i) * p_value))
        row[adjusted] = bound
    for row in stats:
        row['significant'] = row['holm_p'] < 0.05
        row['welch_significant'] = row['welch_holm_p'] < 0.05
    return stats, groups


def build():
    OUT.mkdir(exist_ok=True)
    with closing(sqlite3.connect(f"{DB.as_uri()}?mode=ro", uri=True)) as conn:
        conn.row_factory = sqlite3.Row
        freq = records(conn, "SELECT * FROM frequencies ORDER BY sample,population")
        base = records(conn, "SELECT * FROM baseline ORDER BY project,sample")
        stats, groups = compare(conn)
        summaries = {}
        for column, measure in [('project','COUNT(*)'), ('response','COUNT(DISTINCT subject)'),
                                ('sex','COUNT(DISTINCT subject)')]:
            summaries[column] = records(conn, f"SELECT {column}, {measure} AS n FROM baseline GROUP BY {column}")
        mean = conn.execute("""
            SELECT AVG(count) FROM counts JOIN samples USING(sample) JOIN subjects USING(subject)
            WHERE population='b_cell' AND condition='melanoma' AND sex='M'
            AND response='yes' AND time_from_treatment_start=0
        """).fetchone()[0]
    export("frequencies.csv", freq)
    export("statistics.csv", stats)
    export("baseline.csv", base)
    for key, rows in summaries.items():
        export(f"baseline_by_{key}.csv", rows)
    export("baseline_male_b_cells.csv", [dict(mean_b_cells=f"{mean:.2f}")])
    data = dict(freq=[list(x.values()) for x in freq], base=base, stats=stats,
                groups=groups, summaries=summaries, mean=f"{mean:,.2f}")
    html = (ROOT / "dashboard.html").read_text().replace(
        "/*DATA*/", json.dumps(data, separators=(',', ':')).replace("<", r"\u003c"))
    (OUT / "index.html").write_text(html)
    print("Results written to results/")


if __name__ == "__main__":
    build()

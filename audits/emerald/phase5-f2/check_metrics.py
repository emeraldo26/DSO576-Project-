"""Independent F2 arithmetic audit using only committed CSVs and the stdlib.

Run from the repository root:
    python audits/emerald/phase5-f2/check_metrics.py
No application/cleaning/backend code is imported. Output is JSON on stdout.
"""
import csv
import hashlib
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def audit(clean_dir=ROOT / 'data' / 'cleaned'):
    files = [clean_dir / 'occupation_clean_merged.csv', clean_dir / 'occupation_task_matches.csv']
    tables = []
    for path in files:
        with path.open(encoding='utf-8', newline='') as source:
            tables.append(list(csv.DictReader(source)))
    occupations, tasks = tables
    grouped = defaultdict(list)
    keys = set()
    for task in tasks:
        key = (task['soc_code'], task['task_normalized'])
        if key in keys:
            raise ValueError(f'Duplicate SOC/task key: {key}')
        keys.add(key)
        value = float(task['penetration'])
        if not math.isfinite(value) or not 0 <= value <= 1:
            raise ValueError(f'Invalid penetration: {key}')
        grouped[key[0]].append(value)
    errors, mismatch, cases, zero_count = [], [], {}, 0
    for occupation in occupations:
        soc = occupation['soc_code']
        values = grouped.get(soc, [])
        exposure = float(occupation['observed_exposure']) if occupation['observed_exposure'] else None
        stored = float(occupation['average_task_penetration']) if occupation['average_task_penetration'] else None
        independent = statistics.mean(values) if values else None
        if exposure is not None and (not math.isfinite(exposure) or not 0 <= exposure <= 1):
            errors.append(f'{soc}: invalid exposure')
        if stored is None or independent is None:
            if stored is not independent:
                errors.append(f'{soc}: missing task mean mismatch')
        elif not math.isclose(stored, independent, rel_tol=0, abs_tol=1e-12):
            errors.append(f'{soc}: stored task mean {stored} != independent {independent}')
        if int(occupation['matched_task_count']) != len(values):
            errors.append(f'{soc}: matched-task count differs')
        if exposure == 0:
            zero_count += 1
            if independent is not None and independent > 0:
                mismatch.append(soc)
        if occupation['title'] in ['Family Medicine Physicians', 'Chiropractors', 'Computer Programmers']:
            cases[soc] = {
                'title': occupation['title'], 'exposure_fraction': exposure,
                'stored_depth_fraction': stored, 'independent_depth_fraction': independent,
                'matched_tasks': len(values), 'positive_tasks': sum(v > 0 for v in values),
                'top_five_mean_fraction': statistics.mean(sorted(values, reverse=True)[:5]) if values else None,
            }
    if errors:
        raise ValueError('\n'.join(errors))
    return {
        'scope': 'Committed clean tables only; raw-source accuracy and exposure formula not independently verified.',
        'input_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
        'occupations_checked': len(occupations), 'task_pairs_checked': len(tasks),
        'mean_absolute_tolerance': 1e-12, 'mean_mismatches': 0,
        'zero_exposure_occupations': zero_count,
        'zero_exposure_positive_depth_count': len(mismatch),
        'zero_exposure_positive_depth_socs': sorted(mismatch), 'cases': cases,
    }


if __name__ == '__main__':
    print(json.dumps(audit(), indent=2))

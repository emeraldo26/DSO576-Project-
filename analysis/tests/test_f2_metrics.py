"""F2 regressions: independent arithmetic, actual UI values, and interpretation."""
import csv
import statistics
import unittest
from collections import defaultdict
from pathlib import Path

from analysis.backend import load_clean_data
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[2]


class F2MetricChecks(unittest.TestCase):
    def test_task_depth_uses_every_matched_task_including_zeros(self):
        # Independent oracle: no cleaning/groupby/score implementation is used.
        values = defaultdict(list)
        with (ROOT / 'data/cleaned/occupation_task_matches.csv').open(newline='') as f:
            for row in csv.DictReader(f):
                values[row['soc_code']].append(float(row['penetration']))
        occupations, _ = load_clean_data(ROOT / 'data/cleaned')
        mismatch_cases = []
        for row in occupations.itertuples():
            with self.subTest(soc=row.soc_code):
                mean = statistics.mean(values[row.soc_code])
                self.assertAlmostEqual(row.average_task_penetration, mean, delta=1e-12)
                self.assertEqual(row.matched_task_count, len(values[row.soc_code]))
                if row.observed_exposure == 0 and mean > 0:
                    mismatch_cases.append(row.soc_code)
        self.assertEqual(len(mismatch_cases), 52)  # snapshot fact, not a universal rule
        self.assertIn('29-1215', mismatch_cases)
        self.assertIn('29-1011', mismatch_cases)

    @staticmethod
    def open_prioritize():
        at = AppTest.from_file(str(ROOT / 'app.py'), default_timeout=90).run()
        at.button_group(key='step').set_value('prioritize').run()
        return at

    def test_zero_exposure_job_card_explains_positive_depth(self):
        at = self.open_prioritize()
        for soc, depth, n in [('29-1215', '13.13%', 12), ('29-1011', '9.09%', 11)]:
            with self.subTest(soc=soc):
                at.selectbox(key='detail_soc').select(soc).run()
                self.assertFalse(at.exception)
                captions = ' '.join(c.value for c in at.caption)
                self.assertIn(f'Task AI depth: **{depth}**', captions)
                self.assertIn(f'**{n} matched tasks**', captions)
                self.assertIn('including zero-valued matches', captions)
                self.assertIn('5 highest-penetration matched tasks', captions)
                self.assertTrue(any('0% AI exposure does not mean' in i.value for i in at.info))
                details = [d.value for d in at.dataframe if 'Measure' in d.value.columns][0].set_index('Measure')
                self.assertEqual(details.loc['Task AI depth', 'Value'], depth)
                self.assertEqual(details.loc['AI exposure', 'Value'], '0.00%')

    def test_positive_exposure_card_does_not_show_zero_exposure_warning(self):
        at = self.open_prioritize()
        at.selectbox(key='detail_soc').select('15-1251').run()
        self.assertFalse(at.exception)
        captions = ' '.join(c.value for c in at.caption)
        self.assertIn('Task AI depth: **53.09%**', captions)
        self.assertIn('**17 matched tasks**', captions)
        self.assertFalse(any('0% AI exposure does not mean' in i.value for i in at.info))

    def test_sort_and_table_keep_exposure_and_depth_separate(self):
        at = self.open_prioritize()
        at.toggle(key='hide_zero').set_value(False).run()
        for label, column in [('AI exposure', 'observed_exposure'), ('Task AI depth', 'average_task_penetration')]:
            with self.subTest(sort=label):
                at.selectbox(key='sort_label').select(label).run()
                self.assertFalse(at.exception)
                table = [d.value for d in at.dataframe if d.key and d.key.startswith('rank_table')][0]
                self.assertTrue(table[column].is_monotonic_decreasing)
                physician = table.loc[table.soc_code.eq('29-1215')].iloc[0]
                self.assertEqual(physician.observed_exposure, 0)
                self.assertAlmostEqual(physician.average_task_penetration, 13.134166666666666)


if __name__ == '__main__':
    unittest.main()

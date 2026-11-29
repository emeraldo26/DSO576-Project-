"""Checks that use only the committed Phase 2 clean tables."""
from pathlib import Path
import unittest

from analysis.backend import (
    comparison_data, filter_occupations, load_clean_data, occupation_details,
    rank_occupations, shortlist_data, summary_metrics,
)

ROOT = Path(__file__).resolve().parents[2]


class BackendOnlyChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.occupations, cls.tasks = load_clean_data(ROOT / "data" / "cleaned")

    def test_clean_tables_load_and_score(self):
        self.assertEqual((len(self.occupations), len(self.tasks)), (755, 17760))
        self.assertEqual(rank_occupations(self.occupations).iloc[0].soc_code, "43-4111")

    def test_summary_and_chart_use_clean_data(self):
        metrics = summary_metrics(self.occupations)
        self.assertEqual(metrics["occupation_count"], 755)
        self.assertEqual(metrics["employment_2025"], 154223400.0)
        self.assertEqual(len(comparison_data(self.occupations)), 755)

    def test_filters_details_and_shortlist(self):
        frame = filter_occupations(self.occupations, query="43-9021")
        self.assertEqual(frame.soc_code.tolist(), ["43-9021"])
        self.assertEqual(occupation_details(self.occupations, self.tasks, "11-1011")["occupation"]["employment_2025"], 291600)
        self.assertEqual(len(shortlist_data(self.occupations, ["11-1011", "43-9021", "43-9021"])), 2)

    def search(self, query):
        return filter_occupations(self.occupations, query=query).title.tolist()

    def test_search_matches_word_starts_not_inside_words(self):
        # F11: "AI" used to match 85 titles through words like "Training".
        self.assertEqual(self.search("AI"), [])
        self.assertTrue(all("Nurse" in t for t in self.search("nurse")))
        self.assertEqual(len(self.search("nurse")), 6)
        self.assertEqual(self.search("nurses"), self.search("nurse"))
        self.assertEqual(self.search("Nurse!"), self.search("nurse"))
        self.assertEqual(self.search("software developer"), ["Software Developers"])

    def test_search_synonyms_and_soc_prefix(self):
        doctors = self.search("doctor")
        self.assertIn("Family Medicine Physicians", doctors)
        self.assertTrue(all("Physician" in t or "Surgeon" in t for t in doctors))
        self.assertTrue(all(t.startswith("Human Resources") for t in self.search("hr")))
        codes = filter_occupations(self.occupations, query="43-90").soc_code
        self.assertTrue(len(codes) > 1 and codes.str.startswith("43-90").all())
        self.assertEqual(self.search("!!!"), [])


if __name__ == "__main__":
    unittest.main()

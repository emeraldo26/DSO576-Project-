"""Headless UI checks for app.py with Streamlit's AppTest (no browser needed)."""
import unittest
from pathlib import Path

try:
    from streamlit.testing.v1 import AppTest
except ImportError:  # pragma: no cover
    AppTest = None

APP = str(Path(__file__).resolve().parents[2] / "app.py")


@unittest.skipIf(AppTest is None, "streamlit is not installed")
class AppTests(unittest.TestCase):
    def start(self):
        at = AppTest.from_file(APP, default_timeout=90).run()
        self.assertFalse(at.exception)
        return at

    def test_default_view(self):
        at = self.start()
        values = {m.label: m.value for m in at.metric}
        self.assertEqual(values["Jobs shown"], "755")
        self.assertEqual(values["Workers in these jobs"], "154.2M")
        self.assertTrue(any("21.8M workers are in high-exposure, shrinking jobs" in m.value for m in at.markdown))
        at.button_group(key="step").set_value("prioritize").run()
        self.assertFalse(at.exception)
        self.assertTrue(any("39 jobs are high-exposure and shrinking" in m.value for m in at.markdown))
        sort_options = at.selectbox(key="sort_label").options
        self.assertIn("AI exposure", sort_options)
        self.assertIn("Task AI depth", sort_options)
        self.assertNotIn("Observed AI exposure", sort_options)
        self.assertNotIn("Average task penetration", sort_options)

    def test_no_match_search(self):
        at = self.start()
        at.text_input(key="search").input("zzzz").run()
        self.assertFalse(at.exception)
        self.assertEqual(at.metric[0].value, "0")
        self.assertTrue(any("No jobs match" in i.value for i in at.info))
        self.assertTrue(any("search keyword or filters" in i.value for i in at.info))
        at.button_group(key="step").set_value("prioritize").run()
        self.assertFalse(at.exception)
        self.assertFalse(any("Try a lower" in m.value for m in at.markdown))
        self.assertFalse(any("Try a lower" in c.value for c in at.caption))

    def test_invalid_bounds_suppress_views(self):
        at = self.start()
        at.checkbox(key="exp_lower_on").check().run()
        at.number_input(key="exp_lower").set_value(50.0).run()
        at.checkbox(key="exp_upper_on").check().run()
        at.number_input(key="exp_upper").set_value(10.0).run()
        self.assertTrue(any("bigger than its maximum" in e.value for e in at.error))
        self.assertEqual(len(at.metric), 0)

    def test_reset_persists_after_next_interaction(self):  # audit B2-01
        at = self.start()
        at.checkbox(key="exp_lower_on").check().run()
        at.number_input(key="exp_lower").set_value(50.0).run()
        self.assertEqual(at.metric[0].value, "11")
        at.button(key="reset_btn").click().run()
        self.assertFalse(at.checkbox(key="exp_lower_on").value)
        at.button_group(key="step").set_value("prioritize").run()
        at.selectbox(key="sort_label").select("Median annual wage").run()
        self.assertEqual(at.metric[0].value, "755")

    def test_decline_in_percentage_points(self):  # audit B5-01
        at = self.start()
        at.button_group(key="step").set_value("prioritize").run()
        at.selectbox(key="detail_soc").select("23-2011").run()
        rows = [d.value for d in at.dataframe if "Measure" in d.value.columns][0]
        self.assertFalse(at.exception)
        value = rows.set_index("Measure").loc["Projected decline (percentage points)", "Value"]
        self.assertEqual(value, "0.3 pp")


if __name__ == "__main__":
    unittest.main()


@unittest.skipIf(AppTest is None, "streamlit is not installed")
class QuickViewTests(unittest.TestCase):
    def test_preset_fills_filters(self):
        at = AppTest.from_file(APP, default_timeout=90).run()
        at.text_input(key="search").input("zzzz").run()
        at.button_group(key="preset").set_value("Office & admin").run()
        self.assertFalse(at.exception)
        self.assertEqual(at.text_input(key="search").value, "")
        self.assertEqual(len(at.multiselect(key="groups").value), 1)
        self.assertEqual(at.metric[0].value, "50")


@unittest.skipIf(AppTest is None, "streamlit is not installed")
class FlowTests(unittest.TestCase):
    def test_shortlist_flow_and_sticky_detail(self):
        at = AppTest.from_file(APP, default_timeout=90).run()
        at.button_group(key="step").set_value("prioritize").run()
        at.selectbox(key="detail_soc").select("43-9021").run()
        [b for b in at.button if "Add to shortlist" in b.label][0].click().run()
        self.assertEqual(at.session_state["saved_socs"], ["43-9021"])
        at.button_group(key="step").set_value("shortlist").run()
        self.assertFalse(at.exception)
        self.assertEqual(len(at.get("download_button")), 1)
        at.button_group(key="step").set_value("prioritize").run()
        self.assertEqual(at.selectbox(key="detail_soc").value, "43-9021")  # selection survives step changes

    def test_job_size_filter(self):
        at = AppTest.from_file(APP, default_timeout=90).run()
        at.selectbox(key="size").select("Large (500K+)").run()
        self.assertFalse(at.exception)
        self.assertTrue(at.checkbox(key="emp_lower_on").value)
        self.assertLess(int(at.metric[0].value), 755)


@unittest.skipIf(AppTest is None, "streamlit is not installed")
class RankingTableTests(unittest.TestCase):
    """Phase 5 fixes for the ② Prioritize ranking table."""

    def open_healthcare_ranking(self):
        at = AppTest.from_file(APP, default_timeout=90).run()
        at.button_group(key="preset").set_value("Healthcare").run()
        at.button_group(key="step").set_value("prioritize").run()
        at.selectbox(key="sort_label").select("AI exposure").run()
        self.assertFalse(at.exception)
        return at

    @staticmethod
    def table(at):
        return [d for d in at.dataframe if d.key and d.key.startswith("rank_table")][0].value

    @staticmethod
    def table_key(at):
        return [d for d in at.dataframe if d.key and d.key.startswith("rank_table")][0].key

    @staticmethod
    def notice(at):
        return " ".join(m.value for m in at.markdown if "0% AI exposure" in m.value)

    def test_healthcare_exposure_sort_is_never_blank(self):  # F1, instructor feedback
        at = self.open_healthcare_ranking()
        self.assertEqual(at.metric[0].value, "81")
        for order in ("Descending", "Ascending"):
            at.selectbox(key="direction").select(order).run()
            rows = self.table(at)
            # By default the shared switch hides 0% jobs, so the first rows always show AI exposure.
            self.assertEqual(len(rows), 30)
            self.assertGreater(rows["observed_exposure"].iloc[0], 0)
            self.assertIn("51 of 81 jobs", self.notice(at))
        at.button(key="zero_notice_btn").click().run()  # "Show them"
        rows = self.table(at)
        self.assertEqual(len(rows), 81)
        self.assertEqual(rows["observed_exposure"].iloc[0], 0)  # ascending: zeros first...
        self.assertIn("fill the top of the list", self.notice(at))  # ...and the notice says so
        self.assertFalse(at.toggle(key="hide_zero").value)  # chart and table share one switch

    def test_job_card_stays_after_sort(self):  # F3
        at = AppTest.from_file(APP, default_timeout=90).run()
        at.button_group(key="step").set_value("prioritize").run()
        old_key = self.table_key(at)
        at.session_state[old_key] = {"selection": {"rows": [1], "columns": [], "cells": []}}  # click row 2
        at.run()
        self.assertEqual(at.session_state["detail_soc"], "43-9021")
        at.selectbox(key="sort_label").select("Median annual wage").run()
        self.assertFalse(at.exception)
        self.assertEqual(at.session_state["detail_soc"], "43-9021")  # used to jump to the new row 2
        new_key = self.table_key(at)
        self.assertNotEqual(old_key, new_key)  # fresh table: no stale selection, scrolled to the top


@unittest.skipIf(AppTest is None, "streamlit is not installed")
class Phase5LayoutTests(unittest.TestCase):
    """F5 filter visibility, F6 table layout, F12 chart labels."""

    @staticmethod
    def filter_line(at):
        return " ".join(m.value for m in at.markdown if m.value.startswith("<div class=\"active-filters\">"))

    def test_active_quick_view_and_filters_are_visible(self):  # F5
        at = AppTest.from_file(APP, default_timeout=90).run()
        self.assertEqual(at.button_group(key="preset").value, "All jobs")
        self.assertEqual(self.filter_line(at), "")
        at.button_group(key="preset").set_value("Healthcare").run()
        self.assertEqual(at.button_group(key="preset").value, "Healthcare")  # pill stays lit
        line = self.filter_line(at)
        self.assertIn("Healthcare (doctors, nurses…)", line)  # both industries listed, none hidden
        self.assertIn("Healthcare support", line)
        at.text_input(key="search").input("nurse").run()
        self.assertIsNone(at.button_group(key="preset").value)  # no longer exactly the quick view
        self.assertIn("Search: “nurse”", self.filter_line(at))

    def test_ranking_table_is_readable(self):  # F6
        at = AppTest.from_file(APP, default_timeout=90).run()
        at.button_group(key="step").set_value("prioritize").run()
        table = [d for d in at.dataframe if d.key and d.key.startswith("rank_table")][0].value
        self.assertNotIn("task_match_rate", table.columns)
        self.assertTrue(any(f"{len(table)} jobs" in c.value for c in at.caption))  # job count is shown

    def test_chart_labels_do_not_mislead(self):  # F12
        at = AppTest.from_file(APP, default_timeout=90).run()
        self.assertTrue(any("Top 10 of 22 industries" in c.value for c in at.caption))
        import importlib.util
        spec = importlib.util.spec_from_file_location("dashboard_app", APP)
        app = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(app)
        self.assertEqual(app.share_text(0.001), "<1%")
        self.assertEqual(app.share_text(0), "0%")
        self.assertEqual(app.share_text(0.49), "49%")

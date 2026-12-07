import copy
import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path

from openpyxl import load_workbook

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None

from woodpecker_tracker.server import Handler, read_data, write_json


def training_set(identifier, start, scored=False):
    return {
        "id": identifier, "name": "Easy", "first": 1, "last": 1,
        "cycles": [
            {"cycle": n, "start": start if n == 1 else "", "finish": "",
             "targetDays": 28 if n == 1 else None}
            for n in range(1, 8)
        ],
        "exercises": [
            {"cycle": n, "position": 1, "date": start if n == 1 else "",
             "seconds": 43 if scored and n == 1 else None,
             "score": 0 if scored and n == 1 else None,
             "maximum": 2 if scored and n == 1 else None, "note": ""}
            for n in range(1, 8)
        ],
    }


@unittest.skipUnless(sync_playwright, "Playwright is required for browser tests")
class TrackerBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        Handler.data_path = Path(self.tmp.name) / "records.json"
        self.data = {
            "version": 2,
            "sets": [training_set("empty", "2026-12-07"),
                     training_set("recorded", "2026-12-06", scored=True)],
            "activeSetId": "empty",
            "profiles": {"example": {"games": [], "ratings": [{"date": "2026-12-06", "rating": 1108}]}},
            "activeUser": "example",
        }
        write_json(Handler.data_path, self.data)
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.state_lock = threading.Lock()
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.page = self.browser.new_page(timezone_id="UTC")
        self.page.goto(f"http://127.0.0.1:{self.server.server_port}/")
        self.page.wait_for_selector("#set-select option", state="attached")

    def tearDown(self):
        self.page.close()
        self.server.shutdown()
        self.thread.join()
        self.server.server_close()
        self.tmp.cleanup()

    def saved_data(self):
        return read_data(Handler.data_path)[0]

    def confirm(self, accept):
        messages = []

        def handle(dialog):
            messages.append(dialog.message)
            dialog.accept() if accept else dialog.dismiss()

        self.page.once("dialog", handle)
        self.page.locator("#delete-set").click()
        return messages

    def test_cancel_then_delete_empty_set_preserves_other_records(self):
        labels = self.page.locator("#set-select option").all_text_contents()
        self.assertIn("2026-12-07", labels[0])
        self.assertIn("0 scored", labels[0])
        self.assertIn("2026-12-06", labels[1])
        self.assertIn("1 scored", labels[1])
        messages = self.confirm(False)
        self.assertIn("Set ID: empty", messages[0])
        self.assertIn("2026-12-07", messages[0])
        self.assertIn("0 scored and 0 timed", messages[0])
        self.assertEqual(self.saved_data(), self.data)

        self.confirm(True)
        self.page.wait_for_selector("#notice:not([hidden])")
        self.assertEqual(self.saved_data()["sets"], [self.data["sets"][1]])
        self.assertEqual(self.saved_data()["profiles"], self.data["profiles"])
        self.assertEqual(self.saved_data()["activeSetId"], "recorded")
        self.assertTrue(self.page.locator("#delete-set").is_disabled())
        self.page.reload()
        self.page.wait_for_selector("#set-select option", state="attached")
        self.assertEqual(self.page.locator("#set-select").input_value(), "recorded")
        self.assertEqual(self.page.locator("#cycle-select").input_value(), "2")
        self.page.select_option("#cycle-select", "1")
        self.assertEqual(self.page.locator('[data-field="score"]').input_value(), "0")
        self.assertTrue(self.page.locator("#delete-set").is_disabled())

    def test_delete_recorded_set_only_after_confirmation(self):
        self.page.select_option("#set-select", "recorded")
        self.page.wait_for_function("document.querySelector('#set-select').disabled === false")
        self.page.select_option("#cycle-select", "3")
        messages = self.confirm(True)
        self.assertIn("Set ID: recorded", messages[0])
        self.assertIn("1 scored and 1 timed", messages[0])
        self.page.wait_for_function("document.querySelector('#set-select').value === 'empty'")
        self.assertEqual(self.page.locator("#cycle-select").input_value(), "1")
        self.assertEqual(self.saved_data()["sets"], [self.data["sets"][0]])
        self.assertEqual(self.saved_data()["profiles"], self.data["profiles"])

    def test_unsaved_exercise_cycle_and_timer_block_deletion(self):
        note = self.page.locator('[data-field="note"]')
        note.fill("unsaved")
        self.page.locator("#delete-set").click()
        self.assertIn("Save or discard unsaved edits", self.page.locator("#notice").inner_text())
        self.assertEqual(note.input_value(), "unsaved")
        note.fill("")
        self.page.locator("#cycle-target").fill("20")
        self.page.locator("#delete-set").click()
        self.assertIn("Save or discard unsaved edits", self.page.locator("#notice").inner_text())
        self.page.locator("#cycle-target").fill("28")
        self.page.locator(".timer-button").click()
        self.page.locator("#delete-set").click()
        self.assertIn("Stop the exercise timer", self.page.locator("#notice").inner_text())
        self.page.locator(".timer-button").click()
        self.assertEqual(self.saved_data(), self.data)

    def test_stale_write_does_not_delete_or_replace_newer_data(self):
        changed = copy.deepcopy(self.data)
        changed["sets"][1]["exercises"][0]["note"] = "newer data"
        write_json(Handler.data_path, changed)
        self.confirm(True)
        self.page.wait_for_function("document.querySelector('#notice').textContent.includes('another tab')")
        self.assertEqual(self.saved_data(), changed)
        self.assertEqual(self.page.locator("#set-select").input_value(), "empty")
        self.assertEqual(self.page.locator("#set-select option").count(), 2)
        self.assertTrue(self.page.locator("#delete-set").is_enabled())

    def test_export_names_include_scored_range_and_keep_all_data(self):
        self.data["activeSetId"] = "recorded"
        selected = self.data["sets"][1]
        selected["last"] = 8
        exercise = selected["exercises"][0]
        selected["exercises"] = [
            {**exercise, "position": position} for position in range(1, 9)
        ] + selected["exercises"][1:]
        write_json(Handler.data_path, self.data)
        self.page.clock.install(time="2026-12-06T12:00:00Z")
        self.page.reload()
        self.page.wait_for_selector("#set-select option", state="attached")
        self.page.select_option("#cycle-select", "1")
        self.page.locator('[data-tab="data"]').click()

        with self.page.expect_download() as backup_event:
            self.page.locator("#backup-button").click()
        backup = backup_event.value
        self.assertEqual(backup.suggested_filename, "woodpecker-backup-061226-E00010008-C1.json")
        with open(backup.path(), encoding="utf-8") as file:
            self.assertEqual(json.load(file), self.data)

        with self.page.expect_download() as workbook_event:
            self.page.locator("#export-button").click()
        workbook = workbook_event.value
        self.assertEqual(workbook.suggested_filename, "woodpecker-export-061226-E00010008-C1.xlsx")
        with open(workbook.path(), "rb") as file:
            exported = load_workbook(file)
        sheet = exported["Recorded exercises"]
        self.assertEqual([sheet.cell(row, 2).value for row in range(2, 10)], list(range(1, 9)))
        self.assertEqual(exported["Exercises"].max_row, 22)

    def test_export_names_show_exact_sparse_ranges_and_selected_cycle(self):
        selected = self.data["sets"][0]
        exercise = selected["exercises"][1]
        positions = [1, 3, 222, 223, 984, 985, 1129]
        selected["last"] = 1129
        selected["exercises"] = selected["exercises"][:1] + [
            {**exercise, "position": position, "score": 0} for position in positions
        ] + selected["exercises"][2:]
        write_json(Handler.data_path, self.data)
        self.page.clock.install(time="2026-12-06T12:00:00Z")
        self.page.reload()
        self.page.wait_for_selector("#set-select option", state="attached")
        self.page.select_option("#cycle-select", "2")
        self.page.locator('[data-tab="data"]').click()
        with self.page.expect_download() as event:
            self.page.locator("#backup-button").click()
        self.assertEqual(
            event.value.suggested_filename,
            "woodpecker-backup-061226-E00010001-E00030003-E02220222-I02230223-I09840984-A09850985-X11291129-C2.json",
        )

    def test_export_names_handle_empty_and_long_range_lists(self):
        self.page.clock.install(time="2026-12-06T12:00:00Z")
        self.page.locator('[data-tab="data"]').click()
        with self.page.expect_download() as event:
            self.page.locator("#backup-button").click()
        self.assertEqual(event.value.suggested_filename, "woodpecker-backup-061226-no-scored-C1.json")

        selected = self.data["sets"][0]
        exercise = selected["exercises"][0]
        selected["last"] = 99
        selected["exercises"] = [
            {**exercise, "position": position, "score": 0} for position in range(1, 100, 2)
        ] + selected["exercises"][1:]
        write_json(Handler.data_path, self.data)
        self.page.reload()
        self.page.wait_for_selector("#set-select option", state="attached")
        self.page.select_option("#cycle-select", "1")
        self.page.locator('[data-tab="data"]').click()
        with self.page.expect_download() as event:
            self.page.locator("#backup-button").click()
        name = event.value.suggested_filename
        self.assertTrue(name.endswith("-more-C1.json"))
        self.assertLess(len(name), 220)

    def test_startup_finds_first_unscored_group_without_changing_records(self):
        selected = self.data["sets"][0]
        selected["first"], selected["last"] = 400, 416
        selected["exercises"] = [
            {"cycle": cycle, "position": position, "date": "", "seconds": None,
             "score": 0 if cycle == 1 and position < 410 else None,
             "maximum": None, "note": ""}
            for cycle in range(1, 8) for position in range(400, 417)
        ]
        write_json(Handler.data_path, self.data)
        self.page.reload()
        self.page.wait_for_selector("#set-select option", state="attached")
        self.assertEqual(self.page.locator("#cycle-select").input_value(), "1")
        self.assertEqual(self.page.locator("#group-label").inner_text(), "Group 2 of 3")
        self.assertEqual(self.page.locator("#exercise-rows tr").first.get_attribute("data-position"), "408")
        self.assertEqual(self.saved_data(), self.data)
        self.page.locator("#prev-group").click()
        self.assertEqual(self.page.locator("#group-label").inner_text(), "Group 1 of 3")

    def test_startup_moves_to_next_incomplete_cycle_and_handles_all_complete(self):
        selected = self.data["sets"][0]
        selected["last"] = 9
        selected["exercises"] = [
            {"cycle": cycle, "position": position, "date": "", "seconds": None,
             "score": 0 if cycle == 1 or (cycle == 2 and position <= 8) else None,
             "maximum": None, "note": ""}
            for cycle in range(1, 8) for position in range(1, 10)
        ]
        write_json(Handler.data_path, self.data)
        self.page.reload()
        self.page.wait_for_selector("#set-select option", state="attached")
        self.assertEqual(self.page.locator("#cycle-select").input_value(), "2")
        self.assertEqual(self.page.locator("#group-label").inner_text(), "Group 2 of 2")
        self.assertEqual(self.page.locator("#exercise-rows tr").first.get_attribute("data-position"), "9")
        self.assertEqual(self.saved_data(), self.data)

        for exercise in selected["exercises"]:
            exercise["score"] = 0
        write_json(Handler.data_path, self.data)
        self.page.reload()
        self.page.wait_for_selector("#set-select option", state="attached")
        self.assertEqual(self.page.locator("#cycle-select").input_value(), "7")
        self.assertEqual(self.page.locator("#group-label").inner_text(), "Group 2 of 2")
        self.assertEqual(self.saved_data(), self.data)


if __name__ == "__main__":
    unittest.main()

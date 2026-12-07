"""Tests for the lab. Run from the repo folder:

    python -m unittest
"""
import unittest
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from unittest import mock

from lab import results, server
from lab.client import TooManyRequests, fetch_board, fetch_politely, list_boards
from lab.data import NUM_BOARDS, make_boards, make_postings
from lab.scoring import score_posting
from step3_threads import fetch_all


def setUpModule():
    server.ensure_running()


class TestData(unittest.TestCase):
    def test_same_data_every_time(self):
        self.assertEqual(make_boards(), make_boards())

    def test_sizes(self):
        self.assertEqual(len(make_boards()), NUM_BOARDS)
        postings = make_postings()
        self.assertEqual(len(postings), 1000)
        self.assertEqual(len({p["id"] for p in postings}), 1000)


class TestServer(unittest.TestCase):
    def test_too_many_at_once_get_429(self):
        ids = [b["id"] for b in list_boards()]
        refused = 0
        with ThreadPoolExecutor(max_workers=len(ids)) as pool:
            for future in [pool.submit(fetch_board, i) for i in ids]:
                try:
                    future.result()
                except TooManyRequests:
                    refused += 1
        self.assertGreater(refused, 0)
        self.assertLessEqual(len(ids) - refused, server.MAX_AT_ONCE)

    def test_polite_threads_get_everything(self):
        fetched = fetch_all(list_boards())
        self.assertEqual([b["id"] for b in fetched], [b["id"] for b in make_boards()])

    def test_polite_fetch_gives_up_eventually(self):
        error = TooManyRequests("/boards/b01", 0)
        with mock.patch("lab.client.fetch_board", side_effect=error) as fake:
            with self.assertRaises(TooManyRequests):
                fetch_politely("b01", max_tries=3)
        self.assertEqual(fake.call_count, 3)


class TestScoring(unittest.TestCase):
    def test_same_answer_every_time(self):
        posting = make_postings()[0]
        self.assertEqual(score_posting(posting), score_posting(posting))

    def test_close_spellings_count(self):
        posting = {"id": "x", "title": "Trainings", "description": "We onboard customers."}
        self.assertEqual(score_posting(posting)["matched"], ["customer", "onboarding", "training"])

    def test_processes_match_one_at_a_time(self):
        postings = make_postings()[:60]
        with ProcessPoolExecutor(max_workers=2) as pool:
            in_parallel = list(pool.map(score_posting, postings, chunksize=10))
        self.assertEqual(in_parallel, [score_posting(p) for p in postings])


class TestCheck(unittest.TestCase):
    def setUp(self):
        self.backup = results.RESULTS_FILE.read_bytes() if results.RESULTS_FILE.exists() else None

    def tearDown(self):
        if self.backup is None:
            results.clear()
        else:
            results.RESULTS_FILE.write_bytes(self.backup)

    def test_complete_results_pass(self):
        results.save_all(make_boards())
        self.assertEqual(results.check(), [])

    def test_missing_board_is_reported(self):
        results.save_all(make_boards()[1:])
        problems = results.check()
        self.assertTrue(any("Missing: b01" in p for p in problems))


if __name__ == "__main__":
    unittest.main()

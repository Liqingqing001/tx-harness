"""Negative fixtures are in memory only. No sealed files are rewritten."""
import unittest
from copy import deepcopy
from unittest.mock import patch

import replay_w9 as w


class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = w.replay()

    def test_one_missing_original(self):
        old, _, _, diag, _ = self.data
        partial = old.copy()
        partial.pop(('T02-workbuddy-3', '1', 'E05'))
        with self.assertRaises((KeyError, ValueError)):
            w.human(partial, diag)

    def test_wrong_diagnostic_item(self):
        old, _, _, diag, _ = self.data
        fake = deepcopy(diag)
        fake['D04-workbuddy-A2']['primary'] = 'pass'
        with self.assertRaises(ValueError):
            w.human(old, fake)

    def test_switch_adjudication_evidence(self):
        _, _, disputes, _, page = self.data
        fake = deepcopy(disputes)
        ids = list(fake)
        fake[ids[0]]['decision_evidence'] = fake[ids[1]]['decision_evidence']
        sources = {s['id']: w.ROOT / s['repository_path'] for s in w.read(w.P/'index.json')['source_records']}
        with self.assertRaises(ValueError):
            w.check_report(w.report_lines(*self.data[:4]), w.dispute_page(fake, sources))

    def test_nonmandatory_failure_counts_toward_score(self):
        old = deepcopy(self.data[0])
        old['T02-workbuddy-3', '1', 'E05']['status'] = 'pass'
        original = w.scores(self.data[0])['workbuddy']
        altered = w.scores(old)['workbuddy']
        self.assertEqual(original[0], altered[0])
        self.assertNotEqual(original[1], altered[1])

    def test_review_02_keeps_frozen_decisions(self):
        from verify_followup import verify_followup
        old, sample, decisions, diag, _ = self.data
        before = deepcopy(old)
        block = w.report_lines(old, sample, decisions, diag)
        verify_followup(w, old, decisions, diag, block)
        self.assertEqual(before, old)

    def test_review_02_rejects_swapped_labels(self):
        import verify_followup as follow
        old, sample, decisions, diag, _ = self.data
        block = w.report_lines(old, sample, decisions, diag)
        with patch.dict(follow.LABELS, codex='产品乙', yuanbao='产品丙'):
            with self.assertRaisesRegex(ValueError, 'formal'):
                follow.verify_followup(w, old, decisions, diag, block)

    def test_inflated_human_coverage(self):
        report = w.REPORT.read_text('utf8').replace('517 项未人审', '0 项未人审')
        with patch.object(w, 'REPORT') as mock:
            mock.read_text.return_value = report
            with self.assertRaises(ValueError):
                w.check_report(w.report_lines(*self.data[:4]), self.data[-1])


if __name__ == '__main__':
    unittest.main()

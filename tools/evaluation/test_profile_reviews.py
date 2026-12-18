import copy
import json
from pathlib import Path
import unittest

import verify_profile_reviews as review

CASES = json.loads(review.DEFAULT.read_text())['cases']


class SyntheticEngineerReviewTest(unittest.TestCase):
    def case(self, name):
        return copy.deepcopy(next(c for c in CASES if c['id'] == name))

    def test_all_four_scenarios_match_expected_review(self):
        for case in CASES:
            with self.subTest(case=case['id']):
                result = review.simulate(case)
                self.assertEqual(result['mapper_status'], case['expected_mapper'])
                self.assertEqual(result['review_verdict'], case['expected_review'])
                self.assertEqual(result['actual_human_approval'], 'Not run')
                self.assertEqual(result['ci_eligibility'], 'Not evaluated')
                self.assertTrue(all(x['target_revision'] == result['target']['revision'] for x in result['observations']))

    def test_no_go_takes_precedence_over_pending(self):
        case = self.case('agentic')
        self.assertTrue(case['observation_overrides']['pending'])
        self.assertEqual(review.simulate(case)['review_verdict'], 'No-Go')

    def test_unknown_trigger_holds_without_failure(self):
        case = self.case('harness')
        case['assessment']['profiles']['PROF-SENSITIVE']['state'] = 'unknown'
        self.assertEqual(review.simulate(case)['review_verdict'], 'Hold')

    def test_rejects_live_mode_and_unmapped_observations(self):
        case = self.case('harness')
        case['release']['mode'] = 'offline-replay'
        with self.assertRaises(ValueError):
            review.simulate(case)
        case = self.case('harness')
        case['observation_overrides']['fail'] = ['CHECK-NOT-MAPPED']
        with self.assertRaises(ValueError):
            review.simulate(case)

if __name__ == '__main__':
    unittest.main()

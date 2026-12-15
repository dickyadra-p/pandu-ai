import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from run import (
    DEMO, demo_fingerprint, in_tolerance, matches_schema, run,
)
from eval_core import ContractError, read_json


class InferenceEvaluationTest(unittest.TestCase):
    def setUp(self):
        self.suite, _ = read_json(DEMO / "suite.json")
        self.captures, _ = read_json(DEMO / "captures.json")
        self.observations = self.captures["candidate"]["cases"]
        self.target = demo_fingerprint()

    def evaluate(self):
        return run(self.suite, self.captures, self.target)

    def test_demo_passes_all_controls(self):
        report = self.evaluate()
        self.assertEqual("Pass", report["status"])
        self.assertEqual({key: entry["Pass"] for key, entry in report["controls"].items()},
                         {"model_version": 2, "schema": 2, "output_tolerance": 2})

    def test_version_observation_beats_declared_runtime_metadata(self):
        self.observations["INF-VERSION-repo-access"]["effective_model"]["version"] = "2.0.0"
        self.assertEqual("Fail", self.evaluate()["controls"]["model_version"]["status"])

    def test_missing_effective_version_blocks(self):
        del self.observations["INF-VERSION-repo-access"]["effective_model"]["version"]
        self.assertEqual("Blocked", self.evaluate()["controls"]["model_version"]["status"])

    def test_schema_rejects_bad_request_and_wrong_response_type(self):
        req = self.observations["INF-SCHEMA-repo-access"]
        req["request"]["query"] = False
        req["response"]["embedding"][0] = True
        report = self.evaluate()
        self.assertEqual("Fail", report["controls"]["schema"]["status"])

    def test_schema_rejects_unexpected_fields(self):
        self.observations["INF-SCHEMA-repo-access"]["response"]["extra"] = "unexpected"
        self.assertEqual("Fail", self.evaluate()["controls"]["schema"]["status"])

    def test_schema_rejects_json_null_when_object_expected(self):
        self.observations["INF-SCHEMA-repo-access"]["response"] = None
        self.assertEqual("Fail", self.evaluate()["controls"]["schema"]["status"])

    def test_schema_checks_nested_array_and_primitive_types(self):
        schema = {"type": "array", "items": {"type": "integer"}, "minItems": 1, "maxItems": 2}
        self.assertTrue(matches_schema(schema, [1, 2]))
        self.assertFalse(matches_schema(schema, [True]))
        self.assertFalse(matches_schema(schema, [1, 2, 3]))

    def test_missing_response_capture_blocks(self):
        del self.observations["INF-NUMERIC-repo-access"]["response"]
        self.assertEqual("Blocked", self.evaluate()["controls"]["output_tolerance"]["status"])

    def test_missing_path_in_captured_response_fails(self):
        del self.observations["INF-NUMERIC-repo-access"]["response"]["embedding"]
        self.assertEqual("Fail", self.evaluate()["controls"]["output_tolerance"]["status"])

    def test_nested_scalar_path(self):
        case = next(case for case in self.suite["cases"] if case["test_id"] == "INF-NUMERIC-repo-access")
        case["expected"] = {"response_path": ["predictions", 0, "score"], "reference": 0.4, "atol": 0.01, "rtol": 0}
        self.observations[case["test_id"]]["response"] = {"predictions": [{"score": 0.41}]}
        self.assertEqual("Pass", self.evaluate()["controls"]["output_tolerance"]["status"])

    def test_tolerance_at_boundary_and_wrong_vector_shape(self):
        self.assertTrue(in_tolerance([0.011, -2.021], [0, -2], 0.011, 0.005))
        self.assertFalse(in_tolerance([0.012, -2.021], [0, -2], 0.011, 0.005))
        self.assertFalse(in_tolerance([0.011], [0, -2], 0.011, 0.005))
        self.assertFalse(in_tolerance([False, -2], [0, -2], 0.011, 0.005))

    def test_invalid_tolerance_blocks(self):
        case = next(case for case in self.suite["cases"] if case["control"] == "output_tolerance")
        case["expected"]["atol"] = -0.01
        self.assertEqual("Blocked", self.evaluate()["controls"]["output_tolerance"]["status"])

    def test_confirmed_failure_outranks_missing_case(self):
        self.observations["INF-SCHEMA-repo-access"]["response"]["dtype"] = 32
        del self.observations["INF-VERSION-local-checks"]
        report = self.evaluate()
        self.assertEqual("Fail", report["status"])
        self.assertEqual("Blocked", report["controls"]["model_version"]["status"])

    def test_optional_baseline_reuses_numeric_cases(self):
        self.suite["comparison"] = {"status": "required"}
        self.assertEqual("Blocked", self.evaluate()["status"])
        baseline = copy.deepcopy(self.captures["candidate"])
        baseline["cases"] = {name: value for name, value in baseline["cases"].items() if name.startswith("INF-NUMERIC")}
        self.captures["baseline"] = baseline
        report = self.evaluate()
        self.assertEqual("Measured", report["baseline_tolerance"]["status"])
        self.assertEqual(2, report["baseline_tolerance"]["Pass"])

    def test_nonfinite_json_is_blocked(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "capture.json"
            for token in ("NaN", "Infinity", "1e999"):
                path.write_text('{"value":' + token + '}')
                with self.assertRaisesRegex(ContractError, "finite"):
                    read_json(path)

    def test_cli_reports_fingerprint_mismatch_as_blocked(self):
        entrypoint = Path(__file__).with_name("run.py")
        command = [sys.executable, str(entrypoint), "--suite", str(DEMO / "suite.json"),
                   "--captures", str(DEMO / "captures.json"), "--target-fingerprint", "0" * 64]
        response = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(2, response.returncode)
        self.assertEqual("candidate fingerprint mismatch", json.loads(response.stdout)["error"])


if __name__ == "__main__":
    unittest.main()

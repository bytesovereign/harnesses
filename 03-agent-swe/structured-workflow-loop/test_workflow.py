import json
import unittest
from unittest.mock import Mock

from workflow import Plan, run

VALID = '{"summary":"Audit DNS","steps":["Inspect MX"],"needs_review":true}'


class WorkflowTests(unittest.TestCase):
    def test_first_attempt(self):
        model = Mock(return_value=VALID)
        plan = run("Review routing", model)
        self.assertTrue(plan.needs_review)
        self.assertEqual(model.call_count, 1)
        self.assertIn(json.dumps(Plan.model_json_schema()), model.call_args.args[0])

    def test_third_retry_can_succeed_without_echoing_model_data(self):
        model = Mock(
            side_effect=[
                "untrusted text",
                VALID.replace("true", '"true"'),
                VALID.replace("}", ',"command":"unsafe"}'),
                VALID,
            ]
        )
        self.assertEqual(run("Audit", model).steps, ["Inspect MX"])
        self.assertEqual(model.call_count, 4)
        correction = model.call_args_list[1].args[0]
        self.assertIn("json_invalid", correction)
        self.assertNotIn("untrusted text", correction)
        self.assertNotIn("unsafe", model.call_args.args[0])

    def test_limit(self):
        for invalid in [
            "{}",
            VALID.replace('"Inspect MX"', ""),
            VALID.replace("Audit DNS", " "),
        ]:
            model = Mock(return_value=invalid)
            with self.assertRaisesRegex(ValueError, "4 attempts"):
                run("Review", model)
            self.assertEqual(model.call_count, 4)

    def test_transport_failure_stops_immediately(self):
        model = Mock(side_effect=TimeoutError)
        with self.assertRaises(TimeoutError):
            run("Review", model)
        self.assertEqual(model.call_count, 1)

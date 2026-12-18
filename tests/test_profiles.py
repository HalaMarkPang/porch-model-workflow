import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


SCRIPT = (Path(__file__).resolve().parents[1]
          / 'skills/porch-model-workflow/scripts/run_workflow.py')
SPEC = importlib.util.spec_from_file_location('porch_workflow', SCRIPT)
workflow = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(workflow)


class ProfileTests(unittest.TestCase):
    def load_overrides(self, overrides):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'override.json'
            path.write_text(json.dumps({'agents': overrides}), encoding='utf-8')
            return workflow.load_profiles(path)

    def test_default_configuration(self):
        defaults = workflow.load_profiles(None)
        self.assertEqual(
            {stage: (profile['backend'], profile['model'], profile['effort'])
             for stage, profile in defaults.items()},
            {
                'plan': ('codex-cli', 'gpt-6.3-astra', 'medium'),
                'review': ('antigravity-cli', 'gemini-4-hydrogen', 'high'),
                'execute': ('grok-build', 'grok-4.7', 'high'),
            },
        )

    def test_only_supplied_fields_change(self):
        profiles = self.load_overrides({'review': {'effort': 'low'}})
        defaults = workflow.load_profiles(None)
        self.assertEqual(profiles['plan'], defaults['plan'])
        self.assertEqual(profiles['execute'], defaults['execute'])
        self.assertEqual(profiles['review']['model'], defaults['review']['model'])
        self.assertEqual(profiles['review']['effort'], 'low')

    def test_backend_and_model_can_be_reassigned(self):
        profiles = self.load_overrides({'plan': {'backend': 'grok-build', 'model': 'grok-4.7'}})
        self.assertEqual(profiles['plan']['backend'], 'grok-build')
        self.assertEqual(profiles['plan']['model'], 'grok-4.7')
        self.assertEqual(profiles['plan']['effort'], workflow.load_profiles(None)['plan']['effort'])

    def test_antigravity_can_use_a_model_without_an_effort_argument(self):
        profiles = self.load_overrides({'review': {'model': 'gemini-4-hydrogen-high', 'effort': ''}})
        self.assertEqual(profiles['review']['effort'], '')

    def test_invalid_overrides_are_rejected(self):
        cases = (
            {'work': {'model': 'grok-4.7'}},
            {'review': {'backend': 'codex-cli'}},
            {'review': {'backend': 'unknown', 'model': 'unknown'}},
            {'plan': {'effort': ''}},
            {'execute': {'enabled': False}},
        )
        for overrides in cases:
            with self.subTest(overrides=overrides), self.assertRaises(workflow.WorkflowError):
                self.load_overrides(overrides)

"""Verify archive-series-search through the installed command."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


class CommandTests(unittest.TestCase):
    """Compare command results with independently specified cases."""

    def test_examples(self):
        """Check valid outputs and diagnostic failures through JSON and process status."""
        cases = [('visible typo match', {'series': [{'id': 'a', 'published': True, 'title': 'Cedar Grove', 'description': 'ceramic kiln repair'}, {'id': 'b', 'published': True, 'title': 'Burnished Clay', 'description': 'ceramic kiln repair'}, {'id': 'd', 'published': True, 'title': 'Glazed Pots', 'description': 'ceramic kiln repair'}, {'id': 'c', 'published': False, 'title': 'Cedar Grov', 'description': 'ceramic kiln repair'}, {'id': 'e', 'published': True, 'title': 'Night Recordings', 'description': 'audio field synthesis'}], 'query': 'Cedar Grov', 'page': 1, 'page_size': 2}, {'mode': 'title_similarity', 'total': 1, 'page': 1, 'results': [{'id': 'a', 'title': 'Cedar Grove'}]}, None), ('text page one', {'series': [{'id': 'a', 'published': True, 'title': 'Cedar Grove', 'description': 'ceramic kiln repair'}, {'id': 'b', 'published': True, 'title': 'Burnished Clay', 'description': 'ceramic kiln repair'}, {'id': 'd', 'published': True, 'title': 'Glazed Pots', 'description': 'ceramic kiln repair'}, {'id': 'c', 'published': False, 'title': 'Cedar Grov', 'description': 'ceramic kiln repair'}, {'id': 'e', 'published': True, 'title': 'Night Recordings', 'description': 'audio field synthesis'}], 'query': 'ceramic kiln repair', 'page': 1, 'page_size': 2}, {'mode': 'description_text', 'total': 3, 'page': 1, 'results': [{'id': 'a', 'title': 'Cedar Grove'}, {'id': 'b', 'title': 'Burnished Clay'}]}, None), ('text page two reversed input', {'series': [{'id': 'e', 'published': True, 'title': 'Night Recordings', 'description': 'audio field synthesis'}, {'id': 'c', 'published': False, 'title': 'Cedar Grov', 'description': 'ceramic kiln repair'}, {'id': 'd', 'published': True, 'title': 'Glazed Pots', 'description': 'ceramic kiln repair'}, {'id': 'b', 'published': True, 'title': 'Burnished Clay', 'description': 'ceramic kiln repair'}, {'id': 'a', 'published': True, 'title': 'Cedar Grove', 'description': 'ceramic kiln repair'}], 'query': 'ceramic kiln repair', 'page': 2, 'page_size': 2}, {'mode': 'description_text', 'total': 3, 'page': 2, 'results': [{'id': 'd', 'title': 'Glazed Pots'}]}, None), ('page boundary', {'series': [{'id': 'a', 'published': True, 'title': 'Cedar Grove', 'description': 'ceramic kiln repair'}, {'id': 'b', 'published': True, 'title': 'Burnished Clay', 'description': 'ceramic kiln repair'}, {'id': 'd', 'published': True, 'title': 'Glazed Pots', 'description': 'ceramic kiln repair'}, {'id': 'c', 'published': False, 'title': 'Cedar Grov', 'description': 'ceramic kiln repair'}, {'id': 'e', 'published': True, 'title': 'Night Recordings', 'description': 'audio field synthesis'}], 'query': 'Cedar Grov', 'page': 2, 'page_size': 2}, {'mode': 'title_similarity', 'total': 1, 'page': 2, 'results': []}, None)]
        with tempfile.TemporaryDirectory() as work:
            scenario = Path(work) / "scenario.json"
            for name, payload, expected, diagnostic in cases:
                with self.subTest(case=name):
                    scenario.write_text(json.dumps(payload), encoding="utf-8")
                    result = subprocess.run(["archive-series-search", scenario], capture_output=True,
                                            text=True, timeout=8)
                    if diagnostic is None:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(json.loads(result.stdout), expected)
                    else:
                        self.assertEqual(result.returncode, 2)
                        self.assertEqual(result.stdout, "")
                        self.assertIn(diagnostic, result.stderr)

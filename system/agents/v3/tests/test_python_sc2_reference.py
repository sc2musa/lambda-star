"""Frozen adapter text must reproduce its declared byte hash on Windows."""
import hashlib
from pathlib import Path
import tempfile
import unittest

from agents.v3.python_sc2_reference import build_reference


class PythonSc2ReferenceTests(unittest.TestCase):
    def test_crlf_adapter_source_preserves_its_hash(self):
        with tempfile.TemporaryDirectory() as directory:
            runtime = Path(directory)
            adapter = runtime / 'sc2_zvz/policy_bot.py'
            adapter.parent.mkdir()
            source = b'# Windows adapter fixture\r\ndef adapter():\r\n    pass\r\n'
            adapter.write_bytes(source)
            reference = build_reference(runtime)
            self.assertEqual(reference['adapter_source'].encode('utf-8'), source)
            self.assertEqual(reference['adapter_source_sha256'],
                             hashlib.sha256(reference['adapter_source'].encode('utf-8')).hexdigest())


if __name__ == '__main__':
    unittest.main()

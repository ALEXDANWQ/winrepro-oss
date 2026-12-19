import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from winrepro.cli import main
from winrepro.core import demo

class VerificationTests(unittest.TestCase):
    def invoke(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
            code = main(args)
        return code, out.getvalue(), err.getvalue()

    def test_verify_sanitizes_and_preserves_synthetic_label(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            fixture = demo()
            fixture['private'] = 'SYNTHETIC_OMIT_ME'
            fixture['probes'][0]['finding'] = 'both_pass'
            incoming = root / 'incoming.json'
            incoming.write_text(json.dumps(fixture), encoding='utf-8')
            outgoing = root / 'reviewed'
            code, out, err = self.invoke('verify', str(incoming), '--out', str(outgoing))
            self.assertEqual((code, err), (0, ''))
            result = json.loads(out)
            self.assertEqual(result['kind'], 'synthetic')
            self.assertEqual(result['probe_count'], 6)
            self.assertIn('not proof', result['scope'])
            saved = (outgoing / 'snapshot.json').read_text(encoding='utf-8')
            self.assertNotIn('SYNTHETIC_OMIT_ME', saved)
            self.assertEqual(json.loads(saved)['probes'][0]['finding'], 'context_divergence')
            self.assertEqual(self.invoke('verify', str(incoming), '--out', str(outgoing))[0], 1)

    def test_verify_rejects_invalid_input_without_export(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            incoming = root / 'bad.json'
            incoming.write_text('{"schema":999}', encoding='utf-8')
            output = root / 'untouched'
            self.assertEqual(self.invoke('verify', str(incoming), '--out', str(output))[0], 1)
            self.assertFalse(output.exists())

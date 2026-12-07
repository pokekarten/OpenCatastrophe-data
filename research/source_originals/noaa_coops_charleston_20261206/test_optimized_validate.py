# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Exercise the CLI's actual optimization boundary with synthetic data."""
import copy, json, os, pathlib, subprocess, sys, tempfile, unittest
from test_validate import Test

class OptimizedValidator(unittest.TestCase):
    def test_cli_optimized(self):
        base = json.loads(Test().sample())
        cases = [('station', lambda d: d['metadata'].update(id='wrong')),
                 ('coordinates', lambda d: d['metadata'].update(lat='33')),
                 ('count', lambda d: d['data'].pop()),
                 ('cadence', lambda d: d['data'][1].update(t=d['data'][0]['t'])),
                 ('quality', lambda d: d['data'][0].update(q='p')),
                 ('range', lambda d: d['data'][0].update(v='999')),
                 ('nonfinite', lambda d: d['data'][0].update(v='NaN'))]
        script = pathlib.Path(__file__).with_name('validate.py')
        env = dict(os.environ, PYTHONOPTIMIZE='1')
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / 'fixture.json'
            for name, mutate in [('valid', None)] + cases:
                with self.subTest(case=name):
                    doc = copy.deepcopy(base)
                    if mutate: mutate(doc)
                    path.write_text(json.dumps(doc), encoding='utf-8')
                    result = subprocess.run([sys.executable, '-O', str(script), str(path), '--no-pinned-sha'], env=env, capture_output=True, text=True, timeout=10)
                    if mutate:
                        self.assertNotEqual(result.returncode, 0)
                        self.assertIn('ValueError', result.stderr)
                    else:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(json.loads(result.stdout)['rows'], 240)
            duplicate = json.dumps(base).replace('"v": "1.234"', '"v": "1.234", "v": "999"', 1)
            path.write_text(duplicate, encoding='utf-8')
            result = subprocess.run([sys.executable, '-O', str(script), str(path), '--no-pinned-sha'], env=env, capture_output=True, text=True, timeout=10)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('duplicate JSON key', result.stderr)
            result = subprocess.run([sys.executable, '-O', str(script), str(path)], env=env, capture_output=True, text=True, timeout=10)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('original byte SHA mismatch', result.stderr)

if __name__ == '__main__': unittest.main()

import tempfile
import unittest
from pathlib import Path
from harness.reference import score, expected
from run import simulate, ROOT

class Tests(unittest.TestCase):
    def test_wrap_and_signed(self):
        self.assertEqual(expected(0, 15, 1), 0)
        self.assertEqual(expected(1, 0, 1), 15)
        self.assertEqual(expected(4, 8, 7), 1)
        self.assertEqual(expected(4, 7, 8), 0)

    def test_trace(self):
        rows = score("VECTOR 0 0 0 0000\nVECTOR 0 0 1 xxx1\nVECTOR 0 0 2 z010\n"
                     "VECTOR 0 0 3 0011\nVECTOR 0 0 3 0011")
        self.assertEqual(len(rows), 2048)
        self.assertEqual([r['status'] for r in rows[:5]], ['pass','unknown','unknown','duplicate','missing'])

    def test_invalid_source(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / 'broken.v'
            file.write_text('module alu4 ( ; endmodule')
            state,rows,_ = simulate(file)
            self.assertEqual(state, 'compile error')
            self.assertFalse(rows)

    def test_controls(self):
        for name in ['correct','unsigned']:
            state,rows,_ = simulate(ROOT / 'controls' / (name+'.v'))
            self.assertEqual(state,'scored')
            for r in rows:
                fault = name == 'unsigned' and r['op']=='SLT' and (r['a'] < 8) != (r['b'] < 8)
                self.assertEqual(r['status'], 'mismatch' if fault else 'pass')

if __name__ == '__main__':
    unittest.main()

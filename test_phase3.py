import unittest
from htmai.backend import auto_context
from htmai.onboarding import dependencies


class PhaseThree(unittest.TestCase):
    def test_context_respects_available_ram(self):
        for gib,expected in [(2,1024),(6,2048),(9,4096)]:
            self.assertEqual(auto_context(4096,gib*2**30),expected)
        self.assertEqual(auto_context(1024,12*2**30),1024)
        self.assertEqual(auto_context(4096,None),2048)

    def test_offline_sqlite(self):
        self.assertTrue(dependencies()['SQLite FTS5'])

import unittest

from tokens.export import export_tokens
from tokens.importer import import_tokens


class RoundTripTests(unittest.TestCase):
    def test_colors_round_trip(self):
        tokens = {"color.accent": "#3366ff", "color.text": "#111111"}
        self.assertEqual(import_tokens(export_tokens(tokens)), tokens)


if __name__ == "__main__":
    unittest.main()

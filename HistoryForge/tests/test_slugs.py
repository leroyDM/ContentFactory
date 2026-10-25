"""Acceptance checks prepared before the framework's real engineer task."""

import unittest


class SlugAcceptance(unittest.TestCase):
    def test_series_names(self):
        from historyforge.slugs import slugify
        self.assertEqual(slugify('  Maratha   Empire  '), 'maratha_empire')
        self.assertEqual(slugify('Series-01'), 'series-01')
        self.assertEqual(slugify('मराठा साम्राज्य'), 'मराठा_साम्राज्य')

    def test_rejects_unsafe_names(self):
        from historyforge.slugs import slugify
        for value in ['', ' ', '.', '..', '../outside', 'a/b', 'a\\b', 'C:drive', 'name.', 'CON', 'nul', 'LPT1', 'bad\x00name', 'a'*201, 1, None]:
            with self.subTest(value=repr(value)), self.assertRaises(ValueError):
                slugify(value)


if __name__ == '__main__':
    unittest.main()

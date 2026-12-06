"""Tests for the readability and content-decay helpers."""

import unittest

from python_runtime.content import count_syllables, decay_priority, readability


class SyllableTests(unittest.TestCase):
    def test_counts(self):
        cases = {"the": 1, "make": 1, "table": 2, "readability": 5, "cat": 1, "agree": 2}
        for word, n in cases.items():
            with self.subTest(word=word):
                self.assertEqual(count_syllables(word), n)


class ReadabilityTests(unittest.TestCase):
    def test_flesch_kincaid_grade(self):
        # 6 words, 1 sentence, 6 syllables: 0.39*6 + 11.8*1 - 15.59 = -1.45
        r = readability("The cat sat on the mat.")
        self.assertEqual((r.words, r.sentences, r.syllables), (6, 1, 6))
        self.assertAlmostEqual(r.grade, -1.45, delta=0.06)

    def test_harder_text_scores_higher(self):
        easy = readability("We fix bugs fast. You get a reply in an hour.")
        hard = readability(
            "Organizational interoperability necessitates comprehensive "
            "infrastructure modernization initiatives."
        )
        self.assertGreater(hard.grade, easy.grade + 10)

    def test_flags_long_sentences(self):
        long_one = " ".join(["word"] * 26) + "."
        r = readability("Short one. " + long_one)
        self.assertEqual(len(r.long_sentences), 1)

    def test_rejects_empty_text(self):
        with self.assertRaises(ValueError):
            readability("  ... ")


class DecayTests(unittest.TestCase):
    def test_priority_formula(self):
        # 4,000 visits/mo, down 35%, 18 months old: 4000 * 0.35 * 1.5
        self.assertEqual(decay_priority(4000, 0.35, 18), 2100.0)

    def test_below_threshold_is_not_queued(self):
        self.assertEqual(decay_priority(50000, 0.10, 30), 0.0)

    def test_older_pages_rank_higher_at_equal_loss(self):
        self.assertGreater(decay_priority(1000, 0.3, 30), decay_priority(1000, 0.3, 3))

    def test_rejects_bad_decline(self):
        with self.assertRaises(ValueError):
            decay_priority(100, 1.5, 6)


if __name__ == "__main__":
    unittest.main()

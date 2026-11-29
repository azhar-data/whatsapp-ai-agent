import unittest
from backend.sentiment import analyze_sentiment


class SentimentTests(unittest.TestCase):
    def test_positive_message(self):
        self.assertEqual(analyze_sentiment("Thank you, great work")["sentiment"], "positive")

    def test_negative_message(self):
        self.assertEqual(analyze_sentiment("I have a problem and complaint")["sentiment"], "negative")

    def test_urgent_message(self):
        self.assertTrue(analyze_sentiment("Please help urgently")["urgent"])


if __name__ == "__main__":
    unittest.main()


import unittest
from unittest.mock import patch, Mock

import requests

from Tools.search_engine import AerialSearchEngine


class TestAerialSearchEngine(unittest.TestCase):

    def setUp(self):
        self.engine = AerialSearchEngine()

    def tearDown(self):
        self.engine.close()

    def test_empty_query(self):

        result = self.engine.search("   ")

        self.assertIn("error", result)
        self.assertEqual(
            result["error"],
            "Please provide a search query."
        )

    def test_exact_phrase_ranks_higher(self):

        results = [
            {
                "title": "Robotics",
                "snippet": "Sensors are used in robotics.",
                "url": "https://example.com/1",
                "source": "Test"
            },
            {
                "title": "Robotics Sensors",
                "snippet": "A robotics sensor system.",
                "url": "https://example.com/2",
                "source": "Test"
            }
        ]

        ranked = self.engine.rank_results(
            "robotics sensors",
            results
        )

        self.assertEqual(
            ranked[0]["title"],
            "Robotics Sensors"
        )

    def test_stop_words_are_ignored(self):

        results = [
            {
                "title": "The Robotics System",
                "snippet": "A system for robotics.",
                "url": "https://example.com/1",
                "source": "Test"
            }
        ]

        ranked = self.engine.rank_results(
            "the robotics system",
            results
        )

        self.assertGreater(
            ranked[0]["relevance"],
            0
        )

    def test_duplicate_urls_removed(self):

        with patch.object(
            self.engine,
            "search_wikipedia",
            return_value=[
                {
                    "title": "Robotics",
                    "snippet": "Robotics information",
                    "url": "https://example.com/robotics",
                    "source": "Wikipedia"
                }
            ]
        ), patch.object(
            self.engine,
            "search_stackexchange",
            return_value=[
                {
                    "title": "Robotics discussion",
                    "snippet": "Robotics discussion",
                    "url": "https://example.com/robotics",
                    "source": "Stack Exchange Robotics"
                }
            ]
        ):

            result = self.engine.search("robotics")

        self.assertEqual(
            len(result["results"]),
            1
        )

    def test_provider_failure_preserves_other_results(self):

        with patch.object(
            self.engine,
            "search_wikipedia",
            return_value=[
                {
                    "title": "Robotics",
                    "snippet": "Robotics information",
                    "url": "https://example.com/robotics",
                    "source": "Wikipedia"
                }
            ]
        ), patch.object(
            self.engine,
            "search_stackexchange",
            side_effect=requests.RequestException(
                "Connection failed"
            )
        ):

            result = self.engine.search("robotics")

        self.assertEqual(
            len(result["results"]),
            1
        )

        self.assertEqual(
            len(result["errors"]),
            1
        )


    def test_synthesis_extracts_relevant_evidence(self):

        results = [
            {
                "title": "Robotic Sensors",
                "snippet": (
                    "Robotic sensors detect environmental "
                    "conditions. Motors produce movement."
                ),
                "url": "https://example.com/sensors",
                "source": "Test"
            }
        ]

        result = self.engine.synthesize(
            "robotic sensors",
            results
        )

        self.assertGreater(
            len(result["evidence"]),
            0
        )

        self.assertIn(
            "sensors",
            result["evidence"][0]["text"].lower()
        )

    def test_synthesis_preserves_source_information(self):

        results = [
            {
                "title": "Sensor Guide",
                "snippet": (
                    "Distance sensors measure how far "
                    "objects are from a robot."
                ),
                "url": "https://example.com/guide",
                "source": "Test Source"
            }
        ]

        result = self.engine.synthesize(
            "distance sensors",
            results
        )

        self.assertEqual(
            result["evidence"][0]["url"],
            "https://example.com/guide"
        )

        self.assertEqual(
            result["evidence"][0]["source"],
            "Test Source"
        )

    def test_synthesis_handles_irrelevant_results(self):

        results = [
            {
                "title": "Music",
                "snippet": "Music can be enjoyable for people.",
                "url": "https://example.com/music",
                "source": "Test"
            }
        ]

        result = self.engine.synthesize(
            "robotics sensors",
            results
        )

        self.assertEqual(
            result["evidence"],
            []
        )

if __name__ == "__main__":
    unittest.main()

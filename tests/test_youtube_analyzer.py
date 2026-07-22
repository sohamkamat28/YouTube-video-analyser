"""Tests for URL normalisation and prompt creation."""

import unittest

from youtube_analyzer import (
    build_analysis_prompt,
    canonical_youtube_url,
    enforce_report_guardrails,
    extract_youtube_video_id,
)


VIDEO_ID = "dQw4w9WgXcQ"


class YouTubeUrlTests(unittest.TestCase):
    def test_accepts_regular_watch_url(self):
        self.assertEqual(
            extract_youtube_video_id(
                f"https://www.youtube.com/watch?v={VIDEO_ID}&list=abc"
            ),
            VIDEO_ID,
        )

    def test_accepts_short_share_url(self):
        self.assertEqual(
            extract_youtube_video_id(f"https://youtu.be/{VIDEO_ID}?si=abc"), VIDEO_ID
        )

    def test_accepts_shorts_live_and_embed_urls(self):
        for route in ("shorts", "live", "embed"):
            with self.subTest(route=route):
                self.assertEqual(
                    extract_youtube_video_id(f"https://youtube.com/{route}/{VIDEO_ID}"),
                    VIDEO_ID,
                )

    def test_accepts_url_without_scheme(self):
        self.assertEqual(
            extract_youtube_video_id(f"youtube.com/watch?v={VIDEO_ID}"), VIDEO_ID
        )

    def test_rejects_non_youtube_and_incomplete_links(self):
        invalid_values = (
            "",
            "https://example.com/watch?v=dQw4w9WgXcQ",
            "https://youtube.com",
            "https://youtube.com/watch?v=too-short",
            "not a link",
        )
        for value in invalid_values:
            with self.subTest(value=value):
                self.assertIsNone(extract_youtube_video_id(value))

    def test_builds_a_clean_url(self):
        self.assertEqual(
            canonical_youtube_url(VIDEO_ID),
            f"https://www.youtube.com/watch?v={VIDEO_ID}",
        )

    def test_rejects_an_invalid_video_id(self):
        with self.assertRaises(ValueError):
            canonical_youtube_url("bad")

    def test_prompt_contains_requested_style_and_url(self):
        url = canonical_youtube_url(VIDEO_ID)
        prompt = build_analysis_prompt(url, "Study guide")
        self.assertIn(url, prompt)
        self.assertIn("Study guide", prompt)
        self.assertIn("leave it out instead of guessing", prompt)

    def test_report_guardrails_add_notice_and_shorten_long_quotes(self):
        report = "# Test\n\nA short “five word quote is okay” stays. A “much longer copied passage should not stay here” goes."
        guarded = enforce_report_guardrails(report)
        self.assertIn("Evidence note", guarded)
        self.assertIn("five word quote is okay", guarded)
        self.assertNotIn("much longer copied passage should not stay here", guarded)
        self.assertIn("the source passage", guarded)


if __name__ == "__main__":
    unittest.main()

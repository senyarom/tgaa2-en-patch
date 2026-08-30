import unittest

from scripts.build_3ds_official_layout import reflow_segment, visible


TAGS = "<E041 0 68><CNTR><E025 1.5>"


class CentredLayoutTests(unittest.TestCase):
    def setUp(self):
        # one unit per character keeps the arithmetic readable
        self.widths = {codepoint: 1 for codepoint in range(128)}

    def test_centred_page_within_the_box_is_left_alone(self):
        source = TAGS + "a short centred line<E023>"
        replacement, report = reflow_segment(source, self.widths, 40, 3)
        self.assertEqual(replacement, source)
        self.assertIsNone(report)

    def test_centred_page_wider_than_the_box_is_reflowed(self):
        line = "aaaa bbbb cccc dddd eeee ffff gggg hhhh"
        source = TAGS + line + "<E023>"
        replacement, report = reflow_segment(source, self.widths, 20, 3)
        self.assertNotEqual(replacement, source)
        self.assertIsNotNone(report)
        self.assertEqual(report["status"], "reflowed")
        for rendered in visible(replacement).splitlines():
            self.assertLessEqual(len(rendered), 20)

    def test_reflow_preserves_wording_and_tags(self):
        line = "aaaa bbbb cccc dddd eeee ffff gggg hhhh"
        source = TAGS + line + "<E023>"
        replacement, _ = reflow_segment(source, self.widths, 20, 3)
        self.assertEqual(
            "".join(visible(replacement).split()),
            "".join(visible(source).split()),
        )
        self.assertEqual(replacement.count("<CNTR>"), source.count("<CNTR>"))
        self.assertTrue(replacement.endswith("<E023>"))

    def test_metric_changing_tags_stay_exempt_even_when_overflowing(self):
        line = "aaaa bbbb cccc dddd eeee ffff gggg hhhh"
        for tag in ("<SIZE 12>", "<RUBY>", "<RT>"):
            with self.subTest(tag=tag):
                source = TAGS + tag + line + "<E023>"
                replacement, report = reflow_segment(source, self.widths, 20, 3)
                self.assertEqual(replacement, source)
                self.assertIsNone(report)


if __name__ == "__main__":
    unittest.main()

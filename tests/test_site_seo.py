import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class SiteSeoTests(unittest.TestCase):
    def test_homepage_contains_local_seo_and_contact(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        for phrase in (
            'lang="ru"',
            'name="description"',
            'rel="canonical"',
            "Бердянск",
            "Мариуполь",
            "Мелитополь",
            "+79900840565",
            "https://t.me/+79900840565",
            "https://max.ru/",
            "MAX — найти по номеру",
            "application/ld+json",
            "HomeAndConstructionBusiness",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, html)

    def test_sitemap_and_robots_are_valid_and_match(self):
        sitemap = ET.parse(ROOT / "sitemap.xml").getroot()
        namespace = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [
            node.text
            for node in sitemap.findall("sm:url/sm:loc", namespace)
        ]
        self.assertEqual(
            urls, ["https://vladkutspt-prog.github.io/builderandres/"]
        )
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("Allow: /", robots)
        self.assertIn("https://vladkutspt-prog.github.io/builderandres/sitemap.xml", robots)

    def test_phone_links_are_click_to_call(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertRegex(html, re.compile(r'href="tel:\+79900840565"'))


if __name__ == "__main__":
    unittest.main()

import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bot


class SiteSeoTests(unittest.TestCase):
    def test_homepage_contains_local_seo_and_contact(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        for phrase in (
            'lang="ru"',
            'name="description"',
            'rel="canonical"',
            "Бердянск",
            "Мариуполь",
            "Луначарское",
            "+79900840565",
            "https://t.me/+79900840565",
            "https://max.ru/",
            "MAX — найти по номеру",
            "application/ld+json",
            "HomeAndConstructionBusiness",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, html)
        self.assertNotIn("Мелитополь", html)

    def test_sitemap_and_robots_are_valid_and_match(self):
        sitemap = ET.parse(ROOT / "sitemap.xml").getroot()
        namespace = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [
            node.text
            for node in sitemap.findall("sm:url/sm:loc", namespace)
        ]
        self.assertEqual(
            urls, ["https://vladkutspt-prog.github.io/builderandres-kamenshchik-andrey-kuts-berdiansk/"]
        )
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("Allow: /", robots)
        self.assertIn("https://vladkutspt-prog.github.io/builderandres-kamenshchik-andrey-kuts-berdiansk/sitemap.xml", robots)

    def test_phone_links_are_click_to_call(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertRegex(html, re.compile(r'href="tel:\+79900840565"'))

    def test_site_qr_short_link_and_phone_contact_card_are_published(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        qr = ROOT / "assets" / "qr" / "site.svg"
        contact = ROOT / "andrey-kuts.vcf"
        self.assertTrue(qr.is_file())
        self.assertTrue(contact.is_file())
        self.assertIn('src="assets/qr/site.svg"', html)
        self.assertIn("https://is.gd/KOzzfT", html)
        self.assertIn('href="andrey-kuts.vcf" download', html)
        vcard = contact.read_text(encoding="utf-8")
        self.assertIn("FN:Андрей Куц", vcard)
        self.assertIn("TEL;TYPE=CELL,VOICE:+79900840565", vcard)
        self.assertIn("VERSION:3.0", vcard)

    def test_header_and_favicon_use_masonic_square_compasses_and_a(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        favicon = ET.parse(ROOT / "favicon.svg").getroot()
        self.assertIn('src="favicon.svg"', html)
        self.assertIn("циркуль, наугольник и буква А", html)
        paths = [
            element.attrib.get("d", "")
            for element in favicon.findall(
                ".//{http://www.w3.org/2000/svg}path"
            )
        ]
        self.assertGreaterEqual(len(paths), 2)
        self.assertTrue(any("29 56v29h38V56" in path for path in paths))
        letters = favicon.findall(".//{http://www.w3.org/2000/svg}text")
        self.assertEqual(len(letters), 1)
        self.assertEqual(letters[0].text, "А")

    def test_bot_offers_phone_telegram_and_max_contact(self):
        buttons = [
            button
            for row in bot.menu_markup().inline_keyboard
            for button in row
        ]
        links = {button.text: button.url for button in buttons if button.url}
        self.assertIn("tel:+79900840565", links.values())
        self.assertIn("https://t.me/+79900840565", links.values())
        self.assertIn("https://max.ru/", links.values())
        self.assertIn("https://vladkutspt-prog.github.io/builderandres-kamenshchik-andrey-kuts-berdiansk/", links.values())

    def test_site_renders_services_from_catalog_as_plain_text(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
        self.assertIn('id="workList"', html)
        self.assertIn('fetch(`catalog.json?', html)
        self.assertIn("title.textContent = service.title", html)
        self.assertNotIn("innerHTML", html)
        self.assertTrue(all(
            category["services"]
            for category in catalog["categories"]
        ))


if __name__ == "__main__":
    unittest.main()

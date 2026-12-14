import json
import html as html_lib
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bot


class SiteSeoTests(unittest.TestCase):
    SITE_URL = (
        "https://vladkutspt-prog.github.io/"
        "kamenshchik-andrey-kuts-berdiansk-muzh-na-chas/"
    )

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
            urls, [self.SITE_URL]
        )
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("Allow: /", robots)
        self.assertIn(f"{self.SITE_URL}sitemap.xml", robots)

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
        self.assertIn("https://is.gd/LzITig", html)
        self.assertNotIn("BuilderAndres", html)
        self.assertIn(f"<link rel=\"canonical\" href=\"{self.SITE_URL}\">", html)
        self.assertIn(f'"url": "{self.SITE_URL}"', html)
        self.assertIn('href="andrey-kuts.vcf" download', html)
        vcard = contact.read_text(encoding="utf-8")
        self.assertIn("FN:Андрей Куц", vcard)
        self.assertIn("TEL;TYPE=CELL,VOICE:+79900840565", vcard)
        self.assertIn("VERSION:3.0", vcard)

    def test_header_and_favicon_use_original_andrey_brand_mark(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        favicon = ET.parse(ROOT / "favicon.svg").getroot()
        self.assertIn('<span class="brand-mark" aria-hidden="true">А.</span>', html)
        paths = [
            element.attrib.get("d", "")
            for element in favicon.findall(
                ".//{http://www.w3.org/2000/svg}path"
            )
        ]
        letters = favicon.findall(".//{http://www.w3.org/2000/svg}text")
        self.assertEqual(len(letters), 1)
        self.assertEqual(letters[0].text, "А")
        self.assertIn("M32 10 54 51H10L32 10Z", paths)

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
        self.assertIn(self.SITE_URL, links.values())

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
        static_ids = re.findall(
            r'<article class="work" data-service-id="([^"]+)">',
            html,
        )
        expected_services = [
            service
            for category in catalog["categories"]
            for service in category["services"]
        ]
        self.assertEqual(static_ids, [service["id"] for service in expected_services])
        for service in expected_services:
            with self.subTest(service=service["id"]):
                self.assertIn(f"<h3>{html_lib.escape(service['title'])}</h3>", html)
                self.assertIn(f"<p>{html_lib.escape(service['description'])}</p>", html)
        self.assertIn('if (!container.querySelector(".work"))', html)
        self.assertEqual(
            catalog["categories"][-1]["title"],
            "Ремонт печи и прочистка дымохода",
        )
        self.assertEqual(
            [
                service["title"]
                for service in catalog["categories"][-1]["services"]
            ],
            ["Починка печи / прочистка"],
        )
        self.assertEqual(
            catalog["categories"][-1]["services"][0]["id"],
            "pechi-i-kaminy",
        )
        visible_services = [
            service["title"]
            for category in catalog["categories"]
            for service in category["services"]
        ]
        for expected in (
            "Черновая кладка",
            "Ремонтные работы в квартире и доме",
            "Заливка фундамента",
            "Укладка дорожек природным камнем",
            "Облицовка дома природным камнем",
            "Штукатурка стен",
            "Муж на час в Бердянске",
        ):
            with self.subTest(service=expected):
                self.assertIn(expected, visible_services)


if __name__ == "__main__":
    unittest.main()

import html
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parent
SITE_URL = "https://vladkutspt-prog.github.io/kamenshchik-andrey-kuts-berdiansk-muzh-na-chas/"
SITEMAP_NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
SERVICE_ID_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def render_page(category: dict, service: dict, page_url: str) -> str:
    service_id_json = json.dumps(service["id"])
    title = html.escape(service["title"])
    description = html.escape(service.get("description", ""))
    category_title = html.escape(category["title"])
    escaped_url = html.escape(page_url, quote=True)
    meta_description = html.escape(
        f"Андрей — каменщик в Бердянске. {service['title']}: "
        f"{service.get('description', '')} Объём и стоимость согласуются заранее."
    )
    ld_json = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "Service",
            "name": service["title"],
            "description": service.get("description", ""),
            "url": page_url,
            "provider": {
                "@type": "HomeAndConstructionBusiness",
                "name": "Андрей — каменщик",
                "telephone": "+79900840565",
                "areaServed": {"@type": "City", "name": "Бердянск"},
            },
        },
        ensure_ascii=False,
        indent=2,
    )
    ld_json = ld_json.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return f"""<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{meta_description}">
  <meta name="robots" content="index,follow">
  <link rel="canonical" href="{escaped_url}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{title} — Андрей, Бердянск">
  <meta property="og:description" content="{meta_description}">
  <meta property="og:url" content="{escaped_url}">
  <title>{title} в Бердянске — Андрей</title>
  <link rel="icon" href="../../favicon.svg" type="image/svg+xml">
  <style>
    :root {{ color-scheme: dark; --bg: #17201d; --panel: #202b26; --ink: #edf0e9; --muted: #a9b1a8; --accent: #efbd82; }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: var(--bg); color: var(--ink); font: 16px/1.65 system-ui, sans-serif; }}
    main {{ width: min(900px, calc(100% - 32px)); margin: 0 auto; padding: 36px 0 64px; }}
    a {{ color: var(--accent); }}
    .back {{ display: inline-block; margin-bottom: 30px; }}
    .eyebrow {{ color: var(--accent); font-size: 13px; font-weight: 700; }}
    h1 {{ margin: 8px 0 14px; font-size: clamp(32px, 6vw, 52px); line-height: 1.1; }}
    .intro {{ max-width: 720px; color: var(--muted); font-size: 18px; }}
    .photos {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin: 32px 0; }}
    .photo-placeholder {{ display: grid; min-height: 180px; place-content: center; padding: 18px; border: 1px dashed #647067; background: var(--panel); color: var(--muted); text-align: center; }}
    .details {{ padding: 22px; background: var(--panel); }}
    .details h2 {{ margin-top: 0; }}
    .actions {{ display: flex; flex-wrap: wrap; gap: 12px; margin-top: 28px; }}
    .button {{ display: inline-flex; min-height: 48px; align-items: center; justify-content: center; padding: 0 18px; border: 1px solid var(--accent); background: var(--accent); color: #17201d; font-weight: 700; text-decoration: none; }}
    .button-secondary {{ background: transparent; color: var(--ink); border-color: #647067; }}
    @media (max-width: 620px) {{ .photos {{ grid-template-columns: 1fr; }} .photo-placeholder {{ min-height: 145px; }} }}
  </style>
  <script type="application/ld+json">{ld_json}</script>
</head>
<body>
  <main>
    <a class="back" href="../../index.html#raboty">← Все виды работ</a>
    <div class="eyebrow" id="service-category">{category_title} · Бердянск</div>
    <h1 id="service-title">{title}</h1>
    <p class="intro" id="service-description">{description}</p>
    <div class="photos" aria-label="Фотографии выполненных работ">
      <div class="photo-placeholder">Фото этой работы добавим после съёмки реального объекта.</div>
      <div class="photo-placeholder">Здесь будет фотография процесса или результата.</div>
      <div class="photo-placeholder">Здесь будет ещё один пример этой работы.</div>
    </div>
    <section class="details">
      <h2>Обсудить задачу</h2>
      <p>Позвоните Андрею и расскажите, где находится объект и что требуется сделать. По телефону можно обсудить состояние объекта, объём работ, материалы и возможность выезда.</p>
      <p>Сроки и стоимость согласуются после уточнения задачи и до начала работ.</p>
    </section>
    <div class="actions">
      <a class="button" href="tel:+79900840565">Позвонить Андрею · +7 990 084-05-65</a>
      <a class="button button-secondary" href="../../index.html#raboty">Все работы на сайте</a>
    </div>
  </main>
  <script>
    const serviceId = {service_id_json};
    fetch("../../catalog.json?updated=" + Date.now(), {{ cache: "no-store" }})
      .then(response => {{
        if (!response.ok) throw new Error(`Catalog request failed: ${{response.status}}`);
        return response.json();
      }})
      .then(catalog => {{
        const category = catalog.categories?.find(item =>
          item.services?.some(service => service.id === serviceId)
        );
        const service = category?.services?.find(item => item.id === serviceId);
        if (!service) {{
          document.querySelector('meta[name="robots"]').content = "noindex,follow";
          document.getElementById("service-title").textContent = "Эта работа больше не указана в каталоге";
          document.getElementById("service-description").textContent = "Вернитесь к списку актуальных работ или позвоните Андрею.";
          return;
        }}
        const title = service.title;
        const description = service.description || "";
        document.getElementById("service-title").textContent = title;
        document.getElementById("service-description").textContent = description;
        document.getElementById("service-category").textContent = category.title + " · Бердянск";
        document.title = title + " в Бердянске — Андрей";
        document.querySelector('meta[name="description"]').content =
          `Андрей — каменщик в Бердянске. ${{title}}: ${{description}}`;
        document.querySelector('meta[property="og:title"]').content = document.title;
        document.querySelector('meta[property="og:description"]').content = description;
      }})
      .catch(error => console.error("Could not sync service detail with catalog.", error));
  </script>
</body>
</html>
"""


def generate(root: Path = ROOT) -> list[str]:
    catalog = json.loads((root / "catalog.json").read_text(encoding="utf-8"))
    if not isinstance(catalog, dict) or not isinstance(catalog.get("categories"), list):
        raise ValueError("Каталог должен содержать список categories.")
    service_ids: set[str] = set()
    for category in catalog["categories"]:
        if (
            not isinstance(category, dict)
            or not isinstance(category.get("title"), str)
            or not isinstance(category.get("services"), list)
        ):
            raise ValueError("У категории должны быть название и список услуг.")
        for service in category["services"]:
            if (
                not isinstance(service, dict)
                or not isinstance(service.get("id"), str)
                or not SERVICE_ID_PATTERN.fullmatch(service["id"])
                or service["id"] in service_ids
                or not isinstance(service.get("title"), str)
            ):
                raise ValueError("У каждой услуги должен быть уникальный корректный ID и название.")
            service_ids.add(service["id"])
    urls: list[str] = [SITE_URL]
    for category in catalog["categories"]:
        for service in category["services"]:
            service_id = service["id"]
            page_url = f"{SITE_URL}works/{service_id}/"
            page_path = root / "works" / service_id / "index.html"
            page_path.parent.mkdir(parents=True, exist_ok=True)
            page_path.write_text(
                render_page(category, service, page_url),
                encoding="utf-8",
            )
            urls.append(page_url)

    urlset = ET.Element(f"{{{SITEMAP_NS}}}urlset")
    for url in urls:
        url_node = ET.SubElement(urlset, f"{{{SITEMAP_NS}}}url")
        ET.SubElement(url_node, f"{{{SITEMAP_NS}}}loc").text = url
    tree = ET.ElementTree(urlset)
    ET.indent(tree, space="  ")
    tree.write(root / "sitemap.xml", encoding="utf-8", xml_declaration=True)
    return urls


if __name__ == "__main__":
    print(f"Generated {len(generate())} canonical URLs from catalog.json.")

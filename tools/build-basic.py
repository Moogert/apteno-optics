"""Build the no-script basic page from the current homepage copy.

Run from anywhere with: python tools/build-basic.py
The generated page is committed because GitHub Pages serves static files.
"""

from html import escape
from html.parser import HTMLParser
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]


class Node:
    def __init__(self, tag="", attrs=None):
        self.tag = tag
        self.attrs = dict(attrs or [])
        self.children = []

    def descendants(self):
        for child in self.children:
            if isinstance(child, Node):
                yield child
                yield from child.descendants()

    def find(self, tag=None, element_id=None, class_name=None):
        for node in self.descendants():
            if tag and node.tag != tag:
                continue
            if element_id and node.attrs.get("id") != element_id:
                continue
            if class_name and class_name not in node.attrs.get("class", "").split():
                continue
            return node
        raise ValueError("Missing source element: " + str((tag, element_id, class_name)))

    def find_all(self, tag=None, class_name=None):
        return [node for node in self.descendants()
                if (not tag or node.tag == tag)
                and (not class_name or class_name in node.attrs.get("class", "").split())]

    def text(self):
        parts = []
        for child in self.children:
            parts.append(child.text() if isinstance(child, Node) else child)
        return re.sub(r"\s+", " ", "".join(parts)).strip()


class Tree(HTMLParser):
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
            "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root")
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs)
        self.stack[-1].children.append(node)
        if tag not in self.VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].children.append(Node(tag, attrs))

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                self.stack = self.stack[:index]
                break

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def plain(value):
    return escape(value, quote=True)


def main():
    tree = Tree()
    tree.feed((ROOT / "index.html").read_text(encoding="utf-8"))
    page = tree.root

    hero = page.find(element_id="top")
    services = page.find(element_id="services")
    equipment = services.find(class_name="equipment")
    safety = page.find(element_id="safety")
    area = page.find(class_name="area-section")
    contact = page.find(element_id="contact")
    contact_intro = contact.find(class_name="section-intro")
    form_panel = contact.find(class_name="form-panel")
    channels = contact.find(class_name="contact-channels")

    service_rows = []
    for article in services.find_all(tag="article"):
        service_rows.append((article.find(tag="h3").text(), article.find(tag="p").text()))
    equipment_rows = []
    for item in equipment.find_all(class_name="equipment-item"):
        equipment_rows.append((item.find(tag="strong").text(), item.find(tag="p").text()))
    contact_rows = []
    for item in channels.find_all(tag="li"):
        link = item.find(tag="a")
        contact_rows.append((link.find(tag="span").text(), link.find(tag="small").text(), link.attrs["href"]))

    form_link = next((link.attrs["href"] for link in contact.find_all(tag="a")
                      if link.attrs.get("href", "").startswith("https://tally.so/r/")), None)
    if not form_link or len(service_rows) != 2 or len(equipment_rows) != 2 or len(contact_rows) != 4:
        raise ValueError("Homepage structure changed; review basic-page extraction before publishing")

    hero_title = hero.find(tag="h1").text()
    hero_copy = hero.find(tag="p", class_name="lead").text()
    safety_title = safety.find(tag="h2").text()
    safety_copy = safety.find_all(tag="p")[-1].text()
    area_title = area.find(tag="h2").text()
    area_copy = area.find_all(tag="p")[-1].text()
    contact_title = contact_intro.find(tag="h2").text()
    contact_copy = contact_intro.find_all(tag="p")[-1].text()
    form_copy = form_panel.find_all(tag="p")[0].text()
    parent = page.find(class_name="parent-company")

    service_html = "\n      ".join("<h3>{}</h3>\n      <p>{}</p>".format(plain(title), plain(copy))
                             for title, copy in service_rows)
    equipment_html = "\n      ".join("<h3>{}</h3>\n      <p>{}</p>".format(plain(title), plain(copy))
                               for title, copy in equipment_rows)
    contact_html = "\n      ".join('<li><a href="{}">{}</a> - {}</li>'.format(
        plain(url), plain(label), plain(detail)) for label, detail, url in contact_rows)

    output = """<!doctype html>
<html lang="en">
<head>
  <meta http-equiv="Content-Type" content="text/html; charset=utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex, follow">
  <link rel="canonical" href="https://aptenooptics.com/">
  <title>Apteno Optics - Basic HTML</title>
  <style type="text/css">
    body {{ margin: 0; padding: 0; background: #f7f9fd; color: #15243b; font-family: Arial, Helvetica, sans-serif; font-size: 18px; line-height: 1.55; }}
    .wrap {{ width: 90%; max-width: 760px; margin: 0 auto; }}
    a {{ color: #174b98; }}
    a:focus {{ outline: 2px solid #a14700; }}
    h1, h2, h3 {{ line-height: 1.25; }}
    h1 {{ font-size: 2em; margin: 0.4em 0; }}
    h2 {{ font-size: 1.5em; margin: 0 0 0.6em; }}
    h3 {{ font-size: 1.15em; margin: 1.1em 0 0.3em; }}
    p {{ margin: 0.5em 0 1em; }}
    ul {{ padding-left: 1.4em; }}
    li {{ margin: 0.4em 0; }}
    .top {{ padding: 1.2em 0; border-bottom: 2px solid #2459b6; }}
    .brand {{ font-size: 1.35em; font-weight: bold; margin: 0; }}
    .nav a {{ display: inline-block; margin: 0.5em 1em 0.2em 0; }}
    .section {{ padding: 1.6em 0; border-bottom: 1px solid #9baecb; }}
    .lead {{ font-size: 1.1em; }}
    .action {{ display: inline-block; padding: 0.65em 1em; background: #285fc4; color: #ffffff; font-weight: bold; text-decoration: none; }}
    .action:visited {{ color: #ffffff; }}
    .note {{ font-size: 0.9em; }}
    .footer {{ padding: 1.5em 0 2em; font-size: 0.9em; }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="top" id="top">
      <p class="brand">Apteno Optics</p>
      <p class="note">Basic HTML version. <a href="../">View the full site</a>.</p>
      <div class="nav"><a href="#services">Services</a><a href="#safety">Safety</a><a href="#area">Service area</a><a href="#contact">Contact</a></div>
    </div>
    <div class="section" id="content">
      <h1>{hero_title}</h1>
      <p class="lead">{hero_copy}</p>
      <p><a class="action" href="#contact">Tell us about your project</a></p>
    </div>
    <div class="section" id="services">
      <h2>What we clean</h2>
      {service_html}
      <h2>Two cleaning options</h2>
      {equipment_html}
    </div>
    <div class="section" id="safety">
      <h2>{safety_title}</h2>
      <p>{safety_copy}</p>
    </div>
    <div class="section" id="area">
      <h2>{area_title}</h2>
      <p>{area_copy}</p>
    </div>
    <div class="section" id="contact">
      <h2>{contact_title}</h2>
      <p>{contact_copy}</p>
      <p>{form_copy}</p>
      <p><a class="action" href="{form_link}">Open the project inquiry form</a></p>
      <p>If the form does not work on your device, you can email us directly.</p>
      <h3>Other ways to reach us</h3>
      <ul>
      {contact_html}
      </ul>
    </div>
    <div class="footer">
      <p><a href="{parent_link}">A Fumble Labs company</a></p>
      <p>&copy; 2026 Apteno Optics</p>
      <p>Original draft used <a href="https://html5up.net/landed">Landed by HTML5 UP</a> (<a href="https://creativecommons.org/licenses/by/3.0/">CC BY 3.0</a>). <a href="../LICENSE.txt">License</a>.</p>
    </div>
  </div>
</body>
</html>
""".format(
        hero_title=plain(hero_title), hero_copy=plain(hero_copy), service_html=service_html,
        equipment_html=equipment_html, safety_title=plain(safety_title), safety_copy=plain(safety_copy),
        area_title=plain(area_title), area_copy=plain(area_copy), contact_title=plain(contact_title),
        contact_copy=plain(contact_copy), form_copy=plain(form_copy), form_link=plain(form_link),
        contact_html=contact_html, parent_link=plain(parent.attrs["href"]),
    )
    target = ROOT / "basic" / "index.html"
    target.parent.mkdir(exist_ok=True)
    target.write_text(output, encoding="utf-8", newline="\n")
    print("Wrote", target)


if __name__ == "__main__":
    main()

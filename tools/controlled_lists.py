"""Arches Controlled Lists (SKOS RDF/XML exports) -> documentation pages.

Reads  doc/data/controlled-lists/*.xml  and writes  doc/docs/arches-model/controlled-lists/:

  index.md        overview of all lists
  <slug>.md       one page per list

Only skos:prefLabel and skos:definition are published. Hierarchical lists (those with
skos:broader / skos:narrower) are rendered as a collapsible tree (see
docs/javascripts/acl-tree.js); flat lists as a two-column table. Both are sorted
alphabetically (natural order, so "A2" comes before "A10").

Standard library only: RDF/XML nests concept descriptions inside skos:broader /
skos:narrower, so every skos:Concept element is collected and merged by rdf:about.
"""

from __future__ import annotations

import html
import pathlib
import re
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[1]          # doc/
SRC = ROOT / "data" / "controlled-lists"
OUT = ROOT / "docs" / "arches-model" / "controlled-lists"

SKOS = "{http://www.w3.org/2004/02/skos/core#}"
RDF = "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}"
DCT = "{http://purl.org/dc/terms/}"

ARCHES_DOCS_URL = ("https://arches.readthedocs.io/en/stable/developing/"
                   "extension-applications/arches-controlled-lists/")

# Lists ignored entirely (not published, not mentioned): Arches defaults not used here.
IGNORED = {
    "resource_to_resource_relationship_types",
}

# Lists mentioned on the overview page but not published (personal data).
UNPUBLISHED = {
    "users": ("Users", "people referenced in the records. It is used by the resource "
                       "models, but its values are not published here, as they are personal data."),
}


def natural_key(text: str):
    """Case-insensitive natural sort key: 'A2' < 'A10', '1.4' < '1.10'."""
    return [int(t) if t.isdigit() else t.casefold() for t in re.split(r"(\d+)", text)]


def cell(text) -> str:
    s = "" if text is None else str(text)
    return s.replace("|", "\\|").replace("\n", " ").strip()


class ControlledList:
    def __init__(self, path: pathlib.Path):
        self.slug = path.stem.replace("_", "-")
        root = ET.parse(path).getroot()
        title = next(root.iter(DCT + "title"), None)
        self.title = title.text.strip() if title is not None and title.text else path.stem
        scheme = next(root.iter(SKOS + "ConceptScheme"), None)
        # list UUID: last path segment of the scheme URI, matched against the
        # "controlledList" config of the models' reference nodes
        self.list_id = scheme.get(RDF + "about").rstrip("/").rsplit("/", 1)[-1] if scheme is not None else ""
        self.used_by: list[tuple[str, str]] = []   # (model name, model slug)
        self.concepts: dict[str, dict] = {}
        self.parent: dict[str, str] = {}
        for c in root.iter(SKOS + "Concept"):
            cid = c.get(RDF + "about")
            d = self.concepts.setdefault(cid, {})
            for prop in ("prefLabel", "definition"):
                e = c.find(SKOS + prop)
                if e is not None and e.text and e.text.strip():
                    d[prop] = e.text.strip()
            for rel in ("broader", "narrower"):
                for r in c.findall(SKOS + rel):
                    nested = r.find(SKOS + "Concept")
                    other = r.get(RDF + "resource") or (nested.get(RDF + "about") if nested is not None else None)
                    if not other:
                        continue
                    if rel == "broader":
                        self.parent[cid] = other
                    else:
                        self.parent[other] = cid
        self.children: dict[str | None, list[str]] = {}
        for cid in self.concepts:
            self.children.setdefault(self.parent.get(cid), []).append(cid)
        for kids in self.children.values():
            kids.sort(key=lambda k: natural_key(self.label(k)))

    def label(self, cid) -> str:
        return self.concepts[cid].get("prefLabel", "")

    def definition(self, cid) -> str:
        return self.concepts[cid].get("definition", "")

    @property
    def hierarchical(self) -> bool:
        return bool(self.parent)

    @property
    def depth(self) -> int:
        def d(cid):
            n = 0
            while cid in self.parent:
                cid, n = self.parent[cid], n + 1
            return n
        return 1 + max((d(c) for c in self.concepts), default=0)

    def summary(self) -> str:
        n = len(self.concepts)
        if self.hierarchical:
            return f"{n} values, hierarchical ({len(self.children[None])} top-level, {self.depth} levels)"
        return f"{n} value{'s' if n != 1 else ''}"


# ---------------- rendering ----------------

def render_tree_html(cl: ControlledList) -> str:
    """Nested <ul> read by acl-tree.js to draw the collapsible tree.

    Kept in the page (hidden once the script runs) so that the values are indexed by
    the site search and remain readable without JavaScript.
    """
    def ul(parent, depth):
        lines = []
        for cid in cl.children.get(parent, []):
            lab = html.escape(cl.label(cid))
            dfn = cl.definition(cid)
            dfn_html = f' <span class="acl-def">{html.escape(dfn)}</span>' if dfn else ""
            if cl.children.get(cid):
                lines.append(f'<li><span class="acl-label">{lab}</span>{dfn_html}')
                lines.append(ul(cid, depth + 1))
                lines.append("</li>")
            else:
                lines.append(f'<li><span class="acl-label">{lab}</span>{dfn_html}</li>')
        return "<ul>" + "".join(lines) + "</ul>"
    return f'<div class="acl-tree" data-title="{html.escape(cl.title)}">{ul(None, 0)}</div>'


def render_list_page(cl: ControlledList) -> str:
    out = [f"# {cl.title}", "",
           f"Arches controlled list *{cl.title}*: {cl.summary()}.", ""]
    if cl.used_by:
        links = ", ".join(f"[{name}](../{slug}/index.md)" for name, slug in cl.used_by)
        noun = "model" if len(cl.used_by) == 1 else "models"
        out += [f"Used by the resource {noun}: {links}.", ""]
    else:
        out += ["Not currently used by any resource model.", ""]
    if cl.hierarchical:
        out += ["The list is hierarchical. Click a value marked + to show the values below it,",
                "or use *Expand all* / *Collapse all*. Values are sorted alphabetically at each level.",
                "", render_tree_html(cl), ""]
    else:
        out += ["Values sorted alphabetically.", "",
                "| Value (skos:prefLabel) | Definition (skos:definition) |", "|---|---|"]
        for cid in sorted(cl.concepts, key=lambda k: natural_key(cl.label(k))):
            out.append(f"| {cell(cl.label(cid))} | {cell(cl.definition(cid)) or '—'} |")
        out.append("")
    out += ["[← All controlled lists](index.md)", ""]
    return "\n".join(out)


def render_index(lists: list[ControlledList]) -> str:
    rows = [(cl.title, f"[{cl.title}]({cl.slug}.md)", cl.summary()) for cl in lists]
    rows += [(title, f"{title}", "*not published*") for title, _ in UNPUBLISHED.values()]
    rows.sort(key=lambda r: natural_key(r[0]))
    out = ["# Arches Controlled Lists", "",
           "A *controlled list* is a managed vocabulary of values — campaigns, dig areas,",
           "find categories and so on — offered as a choice in Arches data-entry forms, so",
           "that the same thing is always recorded with the same term. Lists can be flat or",
           "hierarchical, and each item has its own URI. A resource-model field draws its",
           "values from a list through the *Reference* datatype: these are the fields",
           "documented as *choice from a controlled list*.", "",
           "Lists are managed with the Controlled List Manager of the Arches Controlled",
           "Lists extension and exchanged as SKOS RDF. See the",
           f"[Arches documentation on Controlled Lists]({ARCHES_DOCS_URL}){{ target=_blank rel=noopener }}.",
           "", "The lists used by this project are documented below: for each value, its label",
           "(`skos:prefLabel`) and, where present, its definition (`skos:definition`).", "",
           "| List | Values |", "|---|---|"]
    out += [f"| {link} | {cell(summary)} |" for _, link, summary in rows]
    out.append("")
    for title, note in UNPUBLISHED.values():
        out += ["!!! note", f"    The **{title}** list contains the {note}", ""]
    return "\n".join(out)


def generate(usage: dict[str, list[tuple[str, str]]] | None = None) -> list[ControlledList]:
    """Write the pages. ``usage`` maps a list UUID to the (name, slug) of the models using it."""
    OUT.mkdir(parents=True, exist_ok=True)
    lists = [ControlledList(p) for p in sorted(SRC.glob("*.xml")) if p.stem not in UNPUBLISHED and p.stem not in IGNORED]
    for cl in lists:
        cl.used_by = (usage or {}).get(cl.list_id, [])
        (OUT / f"{cl.slug}.md").write_text(render_list_page(cl), encoding="utf-8")
        print(f"generated: controlled list {cl.title} -> controlled-lists/{cl.slug}.md")
    (OUT / "index.md").write_text(render_index(lists), encoding="utf-8")
    return lists


if __name__ == "__main__":
    generate()

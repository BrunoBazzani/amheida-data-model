#!/usr/bin/env python3
"""Generate the Arches resource-model documentation from the exported graph JSON.

Reads  doc/docs/downloads/resource-models/*.json  and writes, for each model:

  docs/arches-model/<slug>/index.md        model overview
  docs/arches-model/<slug>/field-guide.md  plain-language field descriptions (deliverable 1)
  docs/arches-model/<slug>/reference.md    detailed CIDOC-CRM reference (deliverable 2)
  docs/downloads/<slug>.schema.json        conceptual JSON Schema (deliverable 3)

All generated files are git-ignored and rebuilt by CI before `mkdocs build`.
Pure standard library — no third-party dependencies.
"""
from __future__ import annotations
import itertools
import json
import math
import re
import urllib.parse
import pathlib

import controlled_lists  # sibling module: tools/controlled_lists.py

ROOT = pathlib.Path(__file__).resolve().parents[1]          # doc/
DATA = ROOT / "docs" / "downloads" / "resource-models"
ARCHES_DIR = ROOT / "docs" / "arches-model"
DOWNLOADS_DIR = ROOT / "docs" / "downloads"
DIAGRAMS_DIR = ROOT / "docs" / "diagrams"

# Fields treated as technical / audit (separated out of the field descriptions).
TECH_LEAF_NAMES = {"Recorded by", "Entered by", "Revised by", "Audited by", "Legacy id"}
TECH_GROUP_NAMES = {"People"}

# Paper form(s) per model slug (files live in docs/paper-forms/).
FORMS = {
    "photographs": [("Photo list", "photo-list.pdf")],
    "samples": [("Sample", "sample.pdf")],
    "small-finds": [("Small find", "small-find.pdf")],
    "stratigraphic-units": [("DSU", "dsu.pdf"), ("FSU", "fsu.pdf")],
}

# Datatype -> plain-language type (field descriptions). {target} filled for resource-instance.
PLAIN_SINGLE = {
    "string": "text",
    "non-localized-string": "text",
    "number": "number",
    "date": "date",
    "boolean": "yes / no",
    "url": "web link (URL)",
    "file-list": "file(s)",
    "geojson-feature-collection": "location on the map",
    "node-value": "value copied from another field",
}


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def crm_label(uri: str | None) -> str | None:
    if not uri:
        return None
    seg = uri.rstrip("/").split("/")[-1]
    return seg.replace("_", " ")


def cell(text) -> str:
    """Escape a value for use inside a Markdown table cell."""
    s = "" if text is None else str(text)
    return s.replace("|", "\\|").replace("\n", " ").strip()


def domain_options(node) -> list[str]:
    opts = (node.get("config") or {}).get("options") or []
    out = []
    for o in opts:
        t = o.get("text")
        if isinstance(t, dict):
            t = t.get("en") or next(iter(t.values()), "")
        if t:
            out.append(str(t))
    return out


def target_models(node) -> list[str]:
    graphs = (node.get("config") or {}).get("graphs") or []
    return [g.get("name") for g in graphs if isinstance(g, dict) and g.get("name")]


class Model:
    def __init__(self, graph: dict, source: str = ""):
        self.source = source  # file name of the Arches export in DATA
        self.g = graph
        self.name = graph["name"]["en"] if isinstance(graph.get("name"), dict) else graph.get("name")
        d = graph.get("description")
        self.description = (d.get("en") if isinstance(d, dict) else d) or ""
        self.slug = slugify(self.name)
        self.nodes = {n["nodeid"]: n for n in graph["nodes"]}
        self.root_id = graph["root"]["nodeid"]
        self.card = {ng["nodegroupid"]: ng.get("cardinality", "1") for ng in graph["nodegroups"]}
        # children map from edges, ordered by sortorder
        self.children: dict[str, list[str]] = {}
        self.parent_property: dict[str, str] = {}  # rangenode -> ontology property of its incoming edge
        for e in graph["edges"]:
            self.children.setdefault(e["domainnode_id"], []).append(e["rangenode_id"])
            if e.get("ontologyproperty"):
                self.parent_property[e["rangenode_id"]] = e["ontologyproperty"]
        for pid, kids in self.children.items():
            kids.sort(key=lambda nid: (self.nodes[nid].get("sortorder") or 0, self.nodes[nid]["name"]))

    def n(self, nid):
        return self.nodes[nid]

    def is_group(self, nid) -> bool:
        return self.n(nid)["datatype"] == "semantic"

    def is_technical(self, nid) -> bool:
        return self.n(nid)["name"] in TECH_LEAF_NAMES or self.n(nid)["name"] in TECH_GROUP_NAMES

    # ---- plain-language type (field descriptions) ----
    def plain_type(self, node) -> str:
        dt = node["datatype"]
        multi = bool((node.get("config") or {}).get("multiValue"))
        if dt == "reference":
            return "one or more choices from a controlled list" if multi else "choice from a controlled list"
        if dt in ("resource-instance", "resource-instance-list"):
            tgt = target_models(node)
            many = dt == "resource-instance-list"
            if tgt:
                return f"link to one or more {tgt[0]} records" if many else f"link to a {tgt[0]} record"
            return "link to one or more other records" if many else "link to another record"
        if dt == "domain-value":
            opts = domain_options(node)
            return f"choice ({', '.join(opts)})" if 0 < len(opts) <= 6 else "choice"
        return PLAIN_SINGLE.get(dt, dt)

    # ---- JSON Schema for a node ----
    def schema_for(self, nid):
        """Schema for a node, annotated with its semantics.

        ``x-ontologyProperty``: the property linking the parent node to this one, set on
        the node's own schema (for arrays, on the array: it describes the link).
        ``x-ontologyClass``: the node's class; for repeatable groups it goes on ``items``
        (it describes each entry). Unknown keywords are ignored by validators.
        """
        sch = self._schema_for(nid)
        prop = self.parent_property.get(nid)
        if prop:
            sch["x-ontologyProperty"] = prop
        cls = self.n(nid).get("ontologyclass")
        if cls:
            target = sch["items"] if self.is_group(nid) and sch.get("type") == "array" else sch
            target["x-ontologyClass"] = cls
        return sch

    def _schema_for(self, nid):
        node = self.n(nid)
        name = node["name"]
        desc = (node.get("description") or "").strip()
        if self.is_group(nid):
            props, required = {}, []
            for cid in self.children.get(nid, []):
                child = self.n(cid)
                key = child.get("alias") or slugify(child["name"])
                props[key] = self.schema_for(cid)
                if child["datatype"] != "semantic" and child.get("isrequired"):
                    required.append(key)
            obj = {"type": "object", "title": name}
            if desc:
                obj["description"] = desc
            obj["properties"] = props
            if required:
                obj["required"] = required
            obj["additionalProperties"] = False
            if self.card.get(nid) == "n":
                return {"type": "array", "items": obj}
            return obj
        # leaf
        dt = node["datatype"]
        multi = bool((node.get("config") or {}).get("multiValue"))
        base = {"title": name}
        if desc:
            base["description"] = desc
        if dt in ("string", "non-localized-string"):
            base["type"] = "string"
        elif dt == "number":
            base["type"] = "number"
        elif dt == "boolean":
            base["type"] = "boolean"
        elif dt == "date":
            base["type"] = "string"; base["format"] = "date"
        elif dt == "url":
            base["type"] = "string"; base["format"] = "uri"
        elif dt == "reference":
            item = {"type": "string", "description": "value from a controlled list"}
            return {"type": "array", "items": item, "title": name, **({"description": desc} if desc else {})} if multi else {**base, "type": "string"}
        elif dt in ("resource-instance", "resource-instance-list"):
            tgt = target_models(node)
            note = f"reference (resourceid) to a {tgt[0]} resource" if tgt else "reference (resourceid) to another resource"
            item = {"type": "string", "description": note}
            if dt == "resource-instance-list":
                return {"type": "array", "items": item, "title": name}
            base["type"] = "string"; base["description"] = note
        elif dt == "file-list":
            base["type"] = "array"; base["items"] = {"type": "string", "description": "file name / url"}
        elif dt == "geojson-feature-collection":
            base["type"] = "object"; base["description"] = "GeoJSON FeatureCollection"
        elif dt == "domain-value":
            base["type"] = "string"
            opts = domain_options(node)
            if opts:
                base["enum"] = opts
        else:
            base["type"] = "string"
        return base

    def json_schema(self) -> dict:
        root = self.schema_for(self.root_id)
        schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "title": self.name}
        if self.description:
            schema["description"] = self.description
        schema.update({k: v for k, v in root.items() if k not in ("title",)})
        return schema

    # ---- Mermaid structure diagram (nodegroup hierarchy + field counts) ----
    def mermaid_structure(self) -> str:
        counter = itertools.count()
        idmap: dict[str, str] = {}

        def nid(nodeid):
            if nodeid not in idmap:
                idmap[nodeid] = f"n{next(counter)}"
            return idmap[nodeid]

        def leaf_count(gid):
            return sum(1 for c in self.children.get(gid, []) if not self.is_group(c))

        lines = ["```mermaid", "flowchart TD"]
        lines.append(f'    {nid(self.root_id)}["{self.name}"]')

        def walk(gid):
            for c in self.children.get(gid, []):
                if self.is_group(c):
                    label = f'{self.n(c)["name"]} ({leaf_count(c)})'
                    lines.append(f'    {nid(gid)} --> {nid(c)}["{label}"]')
                    walk(c)

        walk(self.root_id)
        lines.append("```")
        return "\n".join(lines)


# ---------------- Markdown rendering ----------------

def render_field_guide(m: Model) -> str:
    out = [f"# {m.name} — field descriptions", ""]
    if m.description:
        out += [m.description, ""]
    out += [
        "!!! info \"How to read this page\"",
        "    A plain-language description of every field, for the people who fill in the records.",
        f"    For the CIDOC-CRM mapping see the [detailed reference](reference.md); a machine-readable",
        f"    JSON Schema is available under [Downloads](../../downloads/index.md).",
        "",
    ]

    root_leaves = [c for c in m.children.get(m.root_id, []) if not m.is_group(c) and not m.is_technical(c)]
    content_groups = [c for c in m.children.get(m.root_id, []) if m.is_group(c) and not m.is_technical(c)]

    def field_table(leaf_ids):
        rows = ["| Field | Type | Required | Description |", "|---|---|---|---|"]
        for lid in leaf_ids:
            nd = m.n(lid)
            rows.append(
                f"| **{cell(nd['name'])}** | {cell(m.plain_type(nd))} | "
                f"{'Yes' if nd.get('isrequired') else 'No'} | {cell(nd.get('description'))} |"
            )
        return rows

    def render_group(gid, level):
        nd = m.n(gid)
        out.append(f"{'#' * level} {nd['name']}")
        out.append("")
        if (nd.get("description") or "").strip():
            out.append(nd["description"]); out.append("")
        leaves = [c for c in m.children.get(gid, []) if not m.is_group(c)]
        subgroups = [c for c in m.children.get(gid, []) if m.is_group(c)]
        if leaves:
            out.extend(field_table(leaves)); out.append("")
        for sg in subgroups:
            render_group(sg, min(level + 1, 6))

    if root_leaves:
        out += ["## General", ""]
        out.extend(field_table(root_leaves)); out.append("")

    for gid in content_groups:
        render_group(gid, 2)

    # technical section
    tech_leaves = []
    for c in m.children.get(m.root_id, []):
        if m.is_technical(c) and not m.is_group(c):
            tech_leaves.append(c)
        elif m.is_group(c) and m.n(c)["name"] in TECH_GROUP_NAMES:
            tech_leaves.extend([x for x in m.children.get(c, []) if not m.is_group(x)])
    if tech_leaves:
        out += ["## Technical & audit fields", "",
                "Bookkeeping fields, not part of the archaeological description.", ""]
        out.extend(field_table(tech_leaves)); out.append("")

    return "\n".join(out).rstrip() + "\n"


def render_reference(m: Model) -> str:
    out = [f"# {m.name} — detailed reference", ""]
    if m.description:
        out += [m.description, ""]
    root_class = crm_label(m.n(m.root_id).get("ontologyclass"))
    if root_class:
        out += [f"**Top-level CIDOC-CRM class:** `{root_class}`", ""]
    out += [
        "Each field is listed with its CIDOC-CRM class, the ontology property linking it to its",
        "parent, and its underlying Arches data type. Relationships to other resource models are",
        "noted where present.",
        "",
    ]

    def field_table(leaf_ids):
        rows = ["| Field | CIDOC-CRM class | Property (from parent) | Arches type | Req. | Description |",
                "|---|---|---|---|---|---|"]
        for lid in leaf_ids:
            nd = m.n(lid)
            note = ""
            if nd["datatype"] in ("resource-instance", "resource-instance-list"):
                tgt = target_models(nd)
                if tgt:
                    note = f" _(links to [{tgt[0]}](../{slugify(tgt[0])}/reference.md))_"
            elif nd["datatype"] == "reference":
                note = " _(controlled list)_"
            elif nd["datatype"] == "domain-value":
                opts = domain_options(nd)
                if opts:
                    note = f" _(values: {', '.join(opts)})_"
            rows.append(
                f"| **{cell(nd['name'])}** | {cell(crm_label(nd.get('ontologyclass')))} | "
                f"{cell(crm_label(nd.get('parentproperty')))} | `{cell(nd['datatype'])}` | "
                f"{'Yes' if nd.get('isrequired') else 'No'} | {cell(nd.get('description'))}{note} |"
            )
        return rows

    def render_group(gid, level):
        nd = m.n(gid)
        out.append(f"{'#' * level} {nd['name']}")
        out.append("")
        meta = []
        if crm_label(nd.get("ontologyclass")):
            meta.append(f"class `{crm_label(nd['ontologyclass'])}`")
        if crm_label(nd.get("parentproperty")) and gid != m.root_id:
            meta.append(f"linked from parent by `{crm_label(nd['parentproperty'])}`")
        if meta:
            out.append("_" + "; ".join(meta) + "_"); out.append("")
        if (nd.get("description") or "").strip():
            out.append(nd["description"]); out.append("")
        leaves = [c for c in m.children.get(gid, []) if not m.is_group(c)]
        subgroups = [c for c in m.children.get(gid, []) if m.is_group(c)]
        if leaves:
            out.extend(field_table(leaves)); out.append("")
        for sg in subgroups:
            render_group(sg, min(level + 1, 6))

    root_leaves = [c for c in m.children.get(m.root_id, []) if not m.is_group(c)]
    if root_leaves:
        out += ["## General", ""]
        out.extend(field_table(root_leaves)); out.append("")
    for gid in [c for c in m.children.get(m.root_id, []) if m.is_group(c)]:
        render_group(gid, 2)

    return "\n".join(out).rstrip() + "\n"


def render_overview(m: Model) -> str:
    out = [f"# {m.name}", ""]
    if m.description:
        out += [m.description, ""]
    out += [
        "This resource model is documented at three levels:",
        "",
        f"- **[Field descriptions](field-guide.md)** — plain-language description of every field.",
        f"- **[Detailed reference](reference.md)** — CIDOC-CRM classes, ontology properties and Arches data types.",
        f"- **[JSON Schema](../../downloads/{m.slug}.schema.json)** — machine-readable structure.",
        "",
    ]
    if m.source:
        out += [f"All three are generated from the "
                f"**[resource-model export from Arches](../../downloads/resource-models/{urllib.parse.quote(m.source)})** "
                "(graph JSON), which can be re-imported into an Arches instance.", ""]
    forms = FORMS.get(m.slug, [])
    if forms:
        links = " · ".join(f"[{label} (PDF)](../../paper-forms/{fn})" for label, fn in forms)
        out += ["## Paper form", "",
                f"The paper form used on site to record this data: {links}. "
                "See [all paper forms](../../paper-forms/index.md).", ""]
    out += [
        "## Structure",
        "",
        "The nodegroups of this model, with the number of fields in each. See the",
        "[field descriptions](field-guide.md) for the fields themselves.",
        "",
        m.mermaid_structure(),
        "",
    ]
    return "\n".join(out).rstrip() + "\n"


def build_relationships(models):
    """List cross-model links: (src_slug, dst_slug, label, inferred)."""
    name2slug = {m.name: m.slug for m in models}
    edges = []
    seen = set()
    for m in models:
        for n in m.g["nodes"]:
            if n["datatype"] not in ("resource-instance", "resource-instance-list"):
                continue
            tgts = target_models(n)
            if tgts:
                tname, inferred = tgts[0], False
            else:  # target not set in export: infer from the field name
                tname, inferred = n["name"], True
            if tname in name2slug:
                key = (m.slug, name2slug[tname], n["name"])
                if key not in seen:
                    seen.add(key)
                    edges.append((m.slug, name2slug[tname], n["name"], inferred))
    return edges


def relationships_svg(models, edges) -> str:
    """Model-relationship graph as an inline SVG.

    The most-referenced model sits in the centre, the others on an ellipse around it.
    Nodes link to each model's overview page. Colours come from CSS classes in
    docs/stylesheets/extra.css, so the graph follows the light/dark theme.
    """
    W, H, NODE_H = 760, 420, 48
    cx, cy, rx, ry = W / 2, 250, 270, 220
    slugs = [m.slug for m in models]
    names = {m.slug: m.name for m in models}
    indeg = {s: sum(1 for e in edges if e[1] == s and e[0] != s) for s in slugs}
    centre = max(slugs, key=lambda s: indeg[s])
    others = [s for s in slugs if s != centre]
    pos = {centre: (cx, cy)}
    for i, sl in enumerate(others):  # first one at the top, then clockwise
        a = math.radians(-90 + i * 360 / len(others))
        pos[sl] = (cx + rx * math.cos(a), cy + ry * math.sin(a))
    half_w = {sl: max(150, len(names[sl]) * 9 + 36) / 2 for sl in slugs}

    def border(sl, dx, dy):
        """Point where the ray from the centre of node sl in direction (dx, dy) leaves its box."""
        x, y = pos[sl]
        t = min(half_w[sl] / abs(dx) if dx else math.inf, (NODE_H / 2) / abs(dy) if dy else math.inf)
        return x + t * dx, y + t * dy

    esc = lambda t: (str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                     .replace('"', "&quot;"))
    labels: dict[tuple[str, str], list[str]] = {}
    for src, dst, label, _inferred in edges:
        labels.setdefault((src, dst), []).append(label)

    out = [f'<svg class="model-graph" viewBox="0 0 {W} {H}" role="img" '
           'aria-labelledby="model-graph-title" xmlns="http://www.w3.org/2000/svg">',
           '<title id="model-graph-title">How the resource models reference one another</title>',
           '<defs><marker id="model-graph-arrow" viewBox="0 0 10 10" refX="10" refY="5" '
           'markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
           '<path d="M0,0 L10,5 L0,10 z" class="model-graph-arrowhead"/></marker></defs>']
    for (src, dst), labs in labels.items():
        text = esc(", ".join(labs))
        if src == dst:  # self-link: loop under the node
            x, y = pos[src]
            yb = y + NODE_H / 2
            out.append(f'<path class="model-graph-edge" marker-end="url(#model-graph-arrow)" '
                       f'd="M{x - 30:.0f},{yb:.0f} C{x - 60:.0f},{yb + 80:.0f} {x + 60:.0f},{yb + 80:.0f} '
                       f'{x + 30:.0f},{yb:.0f}"/>')
            lx, ly = x, yb + 78
        else:
            (x1, y1), (x2, y2) = pos[src], pos[dst]
            dx, dy = x2 - x1, y2 - y1
            n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
            sx, sy = border(src, dx, dy)
            tx, ty = border(dst, -dx, -dy)
            out.append(f'<line class="model-graph-edge" marker-end="url(#model-graph-arrow)" '
                       f'x1="{sx:.0f}" y1="{sy:.0f}" x2="{tx:.0f}" y2="{ty:.0f}"/>')
            continue  # links between different models are unlabelled
        out.append(f'<text class="model-graph-label" x="{lx:.0f}" y="{ly:.0f}" '
                   f'text-anchor="middle" dominant-baseline="middle">{text}</text>')
    for sl in slugs:
        x, y = pos[sl]
        w = half_w[sl] * 2
        cls = "model-graph-node model-graph-centre" if sl == centre else "model-graph-node"
        out.append(f'<a href="../arches-model/{sl}/" class="{cls}">'
                   f'<title>Open the {esc(names[sl])} model</title>'
                   f'<rect x="{x - w / 2:.0f}" y="{y - NODE_H / 2:.0f}" width="{w:.0f}" height="{NODE_H}" rx="8"/>'
                   f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="middle" dominant-baseline="central">'
                   f'{esc(names[sl])}</text></a>')
    out.append("</svg>")
    return "".join(out)


def render_diagrams(models) -> str:
    edges = build_relationships(models)
    out = ["# Diagrams", "",
           "Schematic overviews of the Arches data model, generated from the resource-model",
           "definitions. Per-model structure diagrams are on each model's overview page under",
           "[Arches data model](../arches-model/index.md).", "",
           "## Model relationships", "",
           "How the resource models reference one another, through their link fields",
           "(Arches *resource-instance* nodes). Click a model to open its documentation.", "",
           relationships_svg(models, edges), ""]
    return "\n".join(out).rstrip() + "\n"


def main():
    ARCHES_DIR.mkdir(parents=True, exist_ok=True)
    DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
    models = []
    for path in sorted(DATA.glob("*.json")):
        graph = json.load(open(path, encoding="utf-8"))["graph"][0]
        models.append(Model(graph, path.name))

    for m in models:
        d = ARCHES_DIR / m.slug
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.md").write_text(render_overview(m), encoding="utf-8")
        (d / "field-guide.md").write_text(render_field_guide(m), encoding="utf-8")
        (d / "reference.md").write_text(render_reference(m), encoding="utf-8")
        (DOWNLOADS_DIR / f"{m.slug}.schema.json").write_text(
            json.dumps(m.json_schema(), ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(f"generated: {m.name} -> {m.slug}")

    DIAGRAMS_DIR.mkdir(parents=True, exist_ok=True)
    (DIAGRAMS_DIR / "index.md").write_text(render_diagrams(models), encoding="utf-8")
    print("generated: diagrams/index.md")
    # which models use each controlled list (reference nodes -> config.controlledList)
    usage: dict[str, list[tuple[str, str]]] = {}
    for m in models:
        ids = {(n.get("config") or {}).get("controlledList") for n in m.g["nodes"]
               if n["datatype"] == "reference"}
        for list_id in sorted(i for i in ids if i):
            usage.setdefault(list_id, []).append((m.name, m.slug))
    lists = controlled_lists.generate(usage)
    print(f"done: {len(models)} models, {len(lists)} controlled lists")


if __name__ == "__main__":
    main()

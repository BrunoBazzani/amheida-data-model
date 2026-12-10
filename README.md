# NYU Excavations at Amheida — Data Model Documentation

Human- and machine-readable documentation of the
**[Arches](https://www.archesproject.org/)** data model (and the legacy relational
schema) used by the **[NYU Excavations at Amheida](https://www.amheida.org/)**.

📖 **Published site:** <https://brunobazzani.github.io/amheida-data-model/>

## What's here

- **Arches data model** — the resource models (Photographs, Samples, Small finds,
  Stratigraphic units) documented as plain-language field descriptions, a detailed CIDOC-CRM reference,
  and machine-readable JSON Schema.
- **Legacy data model** — the original database schema as SQL `CREATE TABLE` files.
- **Downloads** and **diagrams**.

## Building locally

```bash
pip install mkdocs-material
python tools/generate_docs.py   # regenerate the Arches resource-model pages + JSON Schema
mkdocs serve
```

Then open <http://127.0.0.1:8000/>.

The Arches resource-model pages (`docs/arches-model/*/`) and JSON Schema
(`docs/downloads/*.schema.json`) are **generated** from `docs/downloads/resource-models/*.json`
by `tools/generate_docs.py` and are git-ignored. Run the generator before building
(CI does this automatically). To update the content, replace the exported model JSON in
`docs/downloads/resource-models/` and regenerate.

The site is built and deployed to GitHub Pages automatically on every push to
`main` (see `.github/workflows/deploy.yml`).

## License

Content is licensed under [CC BY 4.0](LICENSE).

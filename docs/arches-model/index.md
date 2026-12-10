# Arches data model

The current excavation records are organised into four **resource models** in Arches.
Each is documented at three levels: plain-language **field descriptions**, a **detailed
reference** with the CIDOC-CRM mapping, and a machine-readable **JSON Schema**.

| Resource model | What it records | Documentation |
|---|---|---|
| **[Photographs](photographs/index.md)** | Photographic documentation of the excavation | [Field descriptions](photographs/field-guide.md) · [Reference](photographs/reference.md) |
| **[Samples](samples/index.md)** | Samples collected for laboratory analysis | [Field descriptions](samples/field-guide.md) · [Reference](samples/reference.md) |
| **[Small finds](small-finds/index.md)** | Discrete, individually catalogued objects | [Field descriptions](small-finds/field-guide.md) · [Reference](small-finds/reference.md) |
| **[Stratigraphic units](stratigraphic-units/index.md)** | The basic units of the site's stratigraphy | [Field descriptions](stratigraphic-units/field-guide.md) · [Reference](stratigraphic-units/reference.md) |

The three levels:

1. **Field descriptions** — a plain-language description of every field, for the people who
   fill in the records. No Arches or ontology jargon.
2. **Detailed reference** — the same, plus the CIDOC-CRM class of each node, the ontology
   property of each relationship, and how the models link to one another.
3. **Machine-readable** — a conceptual [JSON Schema](../downloads/index.md) per model.

The values of the fields that are a *choice from a controlled list* are documented under
[Arches Controlled Lists](controlled-lists/index.md).

!!! note "Generated documentation"
    These pages are generated from the Arches resource-model exports. To update them,
    edit the field descriptions in Arches, re-export the models and regenerate.

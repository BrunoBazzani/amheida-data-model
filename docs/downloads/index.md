# Downloads

Machine-readable artefacts describing the data model, for reuse and validation.

## Arches resource-model exports

The **complete resource-model definitions exported from Arches** (the graph JSON), as used
to build this documentation. These are the full Arches exports — including cards, widgets,
nodegroups and the CIDOC-CRM ontology mapping — and can be re-imported into an Arches
instance.

- [Photographs](resource-models/Photographs.json)
- [Samples](resource-models/Samples.json)
- [Small finds](resource-models/Small%20finds.json)
- [Stratigraphic units](resource-models/Stratigraphic%20units.json)

!!! note
    These exports are the single source of truth for this site: the human-readable pages and
    the JSON Schema below are generated from them.

## JSON Schema (conceptual)

A conceptual [JSON Schema](https://json-schema.org/) for each resource model: nested
objects mirroring the model's structure, with human-readable field names and simple
types. Values drawn from controlled lists are described but not enumerated.

- [Photographs](photographs.schema.json)
- [Samples](samples.schema.json)
- [Small finds](small-finds.schema.json)
- [Stratigraphic units](stratigraphic-units.schema.json)

!!! note
    SHACL/OWL formalisations may be added later. See the
    [Arches data model](../arches-model/index.md) section for the human-readable documentation.

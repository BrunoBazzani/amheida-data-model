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

## Ontologies

The **RDFS ontology files loaded into Arches** to which the resource models above are
mapped: CIDOC CRM as the base ontology, plus its extensions and the Arches-specific
additions. The [ontology configuration](ontologies/ontology_config.json) lists which files
Arches loads.

| Ontology | Version | Used in | File | Official page |
|----------|---------|---------|------|:-------------:|
| CIDOC CRM (base) | 7.1.3 | All four models | [cidoc_crm_v7.1.3.rdf](ontologies/cidoc_crm_v7.1.3.rdf) | [:material-open-in-new:](https://cidoc-crm.org/Version/version-7.1.3){ target=_blank rel=noopener title="Official page" } |
| CRMsci — scientific observation | 2.0 | Samples, Small finds, Stratigraphic units | [CRMsci_v2.0.rdf](ontologies/CRMsci_v2.0.rdf) | [:material-open-in-new:](https://cidoc-crm.org/crmsci/ModelVersion/version-2.0){ target=_blank rel=noopener title="Official page" } |
| CRMarchaeo — archaeological excavation | 2.1.1 | All four models | [CRMarchaeo_v2.1.1.rdf](ontologies/CRMarchaeo_v2.1.1.rdf) | [:material-open-in-new:](https://cidoc-crm.org/crmarchaeo/ModelVersion/version-2.1.1){ target=_blank rel=noopener title="Official page" } |
| CRMgeo — spatio-temporal | 1.2 | *Not used* | [CRMgeo_v1.2.rdfs.xml](ontologies/CRMgeo_v1.2.rdfs.xml) | [:material-open-in-new:](https://cidoc-crm.org/crmgeo/ModelVersion/version-1.2){ target=_blank rel=noopener title="Official page" } |
| CRMdig — digital provenance | 3.2.1 | Photographs | [CRMdig_v3.2.1.rdfs.xml](ontologies/CRMdig_v3.2.1.rdfs.xml) | [:material-open-in-new:](https://cidoc-crm.org/crmdig/ModelVersion/version-3.2.1){ target=_blank rel=noopener title="Official page" } |
| CRMinf — argumentation and inference | 0.7 | *Not used* | [CRMinf_v0.7.rdfs.xml](ontologies/CRMinf_v0.7.rdfs.xml) | [:material-open-in-new:](https://cidoc-crm.org/crminf/ModelVersion/version-0.7){ target=_blank rel=noopener title="Official page" } |
| Arches CRM enhancements | — | All four models | [arches_crm_enhancements.xml](ontologies/arches_crm_enhancements.xml) | [:material-open-in-new:](https://arches.readthedocs.io/en/stable/administering/ontologies-in-arches/){ target=_blank rel=noopener title="Official page" } |

!!! info "Ontologies used by the project's resource models"
    The **Used in** column shows which of the four resource models (Photographs, Samples,
    Small finds, Stratigraphic units) map at least one node or edge to a class or property of
    that ontology. Besides CIDOC CRM, the models use:

    - **CRMarchaeo**: `A1` Excavation Processing Unit and `A8` Stratigraphic Unit, plus the
      properties `AP1i`, `AP5`/`AP5i` and `AP11`.
    - **CRMsci**: `S4` Observation, `S10` Material Substantial, `S11` Amount of Matter,
      `S13` Sample, plus the properties `O8i`, `O16`, `O17i` and `O25`.
    - **CRMdig**: `D1` Digital Object, in the Photographs model only.
    - **Arches CRM enhancements**: `E62` String (all models) and `E94` Space Primitive
      (Samples, Small finds).

    CRMgeo and CRMinf are loaded into Arches but are not currently used by any model.

!!! note
    A newer [CRMsci 3.2](ontologies/CRMsci_v3.2.rdf) file is also provided for reference,
    but it is not listed in the ontology configuration: Arches loads CRMsci 2.0.

## JSON Schema (conceptual)

A conceptual [JSON Schema](https://json-schema.org/) for each resource model: nested
objects mirroring the model's structure, with human-readable field names and simple
types. Values drawn from controlled lists are described but not enumerated.

Each object and field carries its semantic mapping in Arches as full CIDOC CRM (or
extension) URIs, in two keywords:

- `x-ontologyProperty` — the property linking the parent to this node. For repeatable
  groups it is given on the array, as it describes the link itself.
- `x-ontologyClass` — the class of the node. For repeatable groups it is given on
  `items`, as it describes each entry.

JSON Schema validators ignore these keywords.

For example, the *Analysis* group of the Samples model:

```json
"analysis": {
  "type": "object",
  "title": "Analysis",
  "x-ontologyProperty": "http://www.cidoc-crm.org/cidoc-crm/P17i_motivated",
  "x-ontologyClass": "http://www.cidoc-crm.org/extensions/crmsci/S4_Observation"
}
```

- [Photographs](photographs.schema.json)
- [Samples](samples.schema.json)
- [Small finds](small-finds.schema.json)
- [Stratigraphic units](stratigraphic-units.schema.json)

!!! note
    SHACL/OWL formalisations may be added later. See the
    [Arches data model](../arches-model/index.md) section for the human-readable documentation.

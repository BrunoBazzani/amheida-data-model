# NYU Excavations at Amheida — Data Model Documentation

Welcome. This site documents the **data model** used to record the archaeological
work of the [NYU Excavations at Amheida](https://www.amheida.org/) in the Dakhla
Oasis, Egypt.

The excavation records are managed in **[Arches](https://www.archesproject.org/)**,
an open-source platform for cultural heritage data. This documentation makes the
underlying data model **human-readable** and **machine-readable**, independently of
the Arches software, so that the meaning of every field is clear to archaeologists,
data managers and external researchers alike.

## Origin and future of the data model

This first version of the Arches data model is derived from the
[legacy data model](legacy-model/index.md): the relational database used by the
project before the migration to Arches. Its structure and fields were carried over
largely as they were, mapped to CIDOC-CRM, without major redesign or improvement.

We hope to extend and improve the data model in the near future, taking fuller
advantage of what Arches and CIDOC-CRM make possible. This documentation will be
updated as the model evolves.

The legacy database is open to the public and can be consulted at
[www.amheida.com](https://www.amheida.com){ target=_blank rel=noopener }.

## What you will find here

<div class="grid cards" markdown>

- :material-sitemap: **[Arches data model](arches-model/index.md)**

    The current resource models — Photographs, Samples, Small finds and
    Stratigraphic units — documented at three levels of detail, from plain
    field descriptions to a full CIDOC-CRM mapping.

- :material-database: **[Legacy data model](legacy-model/index.md)**

    The original relational database schema, published as SQL `CREATE TABLE`
    definitions of the relevant tables.

- :material-download: **[Downloads](downloads/index.md)**

    Machine-readable artefacts (JSON Schema and more) for reuse and validation.

- :material-image-multiple: **[Diagrams](diagrams/index.md)**

    Schematic overviews of the data model.

</div>

## Status

!!! note "Work in progress"
    This documentation is being actively built. Sections marked *in preparation*
    will be populated as the underlying documents are finalised.

## License & citation

Content is released under [CC BY 4.0](about.md#license). See
**[About & citation](about.md)** for how to cite this documentation.

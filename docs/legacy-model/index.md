# Legacy data model

Before migrating to [Arches](https://www.archesproject.org/), the Amheida excavation
data lived in a **relational (MySQL/MariaDB) database**. This section preserves the
provenance of the current model by publishing the original schema of the relevant
tables as SQL `CREATE TABLE` definitions, together with an entity–relationship diagram.

## Entity–relationship diagram

The diagram shows the main tables and the relationships between them.

[:material-open-in-new: Open the E/R diagram in full screen](schema.html){ target=_blank }

<iframe src="schema.html" title="Amheida — E/R diagram of the legacy data model"
        style="width:100%; height:80vh; border:1px solid var(--md-default-fg-color--lightest); border-radius:4px;"
        loading="lazy"></iframe>

## Tables

Each page below reproduces the original `CREATE TABLE` definition of one table, exactly
as it was in the legacy database.

### Main entities

- [campaigns](main-tables/campaigns.md) — excavation campaigns (field seasons)
- [photos](main-tables/photos.md) — photographic records
- [samples](main-tables/samples.md) — samples collected for analysis
- [findings](main-tables/findings.md) — small finds
- [units](main-tables/units.md) — stratigraphic units

### Categories

- [findings_categories](main-tables/findings_categories.md)
- [suq1_categories](main-tables/suq1_categories.md)
- [suq2_categories](main-tables/suq2_categories.md)

### Photo association tables

- [photo_contexts](main-tables/photo_contexts.md)
- [photo_findings](main-tables/photo_findings.md)
- [photo_squares](main-tables/photo_squares.md)
- [photo_units](main-tables/photo_units.md)

### Stratigraphic unit tables

- [unit_bricks](main-tables/unit_bricks.md)
- [unit_contexts](main-tables/unit_contexts.md)
- [unit_coordinates](main-tables/unit_coordinates.md)
- [unit_dimensions](main-tables/unit_dimensions.md)
- [unit_elevations](main-tables/unit_elevations.md)
- [unit_inclusions](main-tables/unit_inclusions.md)
- [unit_relationships](main-tables/unit_relationships.md)
- [unit_squares](main-tables/unit_squares.md)
- [unit_suq1](main-tables/unit_suq1.md)
- [unit_suq2](main-tables/unit_suq2.md)
- [unit_suq3](main-tables/unit_suq3.md)
- [units_relationships](main-tables/units_relationships.md)

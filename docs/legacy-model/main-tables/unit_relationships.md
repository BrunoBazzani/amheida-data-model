# unit_relationships

```sql
CREATE TABLE `unit_relationships` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `unit_id` int(11) NOT NULL,
  `related_unit_id` int(11) NOT NULL,
  `relationship_id` int(11) NOT NULL,
  `remarks` varchar(255) DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  `created_by` int(11) DEFAULT NULL,
  `created_db` varchar(10) DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL,
  `updated_by` int(11) DEFAULT NULL,
  `updated_db` varchar(10) DEFAULT NULL,
  `lock_version` smallint(6) NOT NULL DEFAULT '0',
  `old_id` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `SecondaryKey` (`unit_id`,`related_unit_id`,`relationship_id`),
  KEY `index_unit_relationships_on_unit_id` (`unit_id`),
  KEY `index_unit_relationships_on_related_unit_id` (`related_unit_id`),
  KEY `index_unit_relationships_on_relationship_id` (`relationship_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=DYNAMIC;
```

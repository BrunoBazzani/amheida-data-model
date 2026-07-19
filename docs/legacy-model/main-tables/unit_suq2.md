# unit_suq2

```sql
CREATE TABLE `unit_suq2` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `unit_id` int(11) NOT NULL,
  `context_id` int(11) DEFAULT NULL,
  `category_id` int(11) NOT NULL,
  `weight` decimal(9,2) DEFAULT NULL,
  `quantity` smallint(5) unsigned DEFAULT NULL,
  `remarks` text,
  `created_at` datetime DEFAULT NULL,
  `created_by` int(11) DEFAULT NULL,
  `created_db` varchar(10) DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL,
  `updated_by` int(11) DEFAULT NULL,
  `updated_db` varchar(10) DEFAULT NULL,
  `lock_version` smallint(6) NOT NULL DEFAULT '0',
  `old_id` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `index_unit_suq2_on_unit_id` (`unit_id`),
  KEY `index_unit_suq2_on_suq2_category_id` (`category_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=DYNAMIC;
```

# unit_suq3

```sql
CREATE TABLE `unit_suq3` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `unit_id` int(10) unsigned NOT NULL,
  `context_id` int(10) unsigned DEFAULT NULL,
  `code` char(10) NOT NULL,
  `rims` smallint(5) unsigned DEFAULT NULL,
  `handles` smallint(5) unsigned DEFAULT NULL,
  `feet` smallint(5) unsigned DEFAULT NULL,
  `bodies` smallint(5) unsigned DEFAULT NULL,
  `remarks` text,
  `created_at` datetime DEFAULT NULL,
  `created_by` int(11) DEFAULT NULL,
  `created_db` varchar(10) DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL,
  `updated_by` int(10) unsigned DEFAULT NULL,
  `updated_db` varchar(10) DEFAULT NULL,
  `lock_version` smallint(5) unsigned NOT NULL DEFAULT '0',
  `old_id` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `unit` (`unit_id`),
  KEY `context` (`context_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=DYNAMIC;
```

# photos

```sql
CREATE TABLE `photos` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `campaign_id` int(11) NOT NULL,
  `dig_area_id` int(11) DEFAULT NULL,
  `roll_number` int(11) NOT NULL DEFAULT '0',
  `photo_number` int(11) NOT NULL,
  `kind` char(1) NOT NULL,
  `origin` char(1) NOT NULL,
  `date` date NOT NULL,
  `supervisor` int(11) DEFAULT NULL,
  `photographer` int(11) DEFAULT NULL,
  `direction` varchar(255) DEFAULT NULL,
  `photogrammetry` tinyint(1) DEFAULT NULL,
  `remarks` text,
  `file_name` varchar(255) DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  `created_by` int(11) DEFAULT NULL,
  `created_db` varchar(10) DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL,
  `updated_by` int(11) DEFAULT NULL,
  `updated_db` varchar(10) DEFAULT NULL,
  `lock_version` smallint(6) DEFAULT NULL,
  `old_id` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `index_photos_on_photo_number` (`photo_number`),
  KEY `index_photos_on_dig_area_id` (`dig_area_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=DYNAMIC;
```

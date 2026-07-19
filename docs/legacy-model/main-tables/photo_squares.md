# photo_squares

```sql
CREATE TABLE `photo_squares` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `photo_id` int(11) NOT NULL,
  `square` varchar(5) NOT NULL,
  `created_at` datetime DEFAULT NULL,
  `created_by` int(11) DEFAULT NULL,
  `created_db` varchar(10) DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL,
  `updated_by` int(11) DEFAULT NULL,
  `updated_db` varchar(10) DEFAULT NULL,
  `lock_version` smallint(6) NOT NULL DEFAULT '0',
  `old_id` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `SecondaryKey` (`photo_id`,`square`),
  KEY `index_photos_squares_on_photo_id` (`photo_id`),
  KEY `index_photos_squares_on_square` (`square`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=DYNAMIC;
```

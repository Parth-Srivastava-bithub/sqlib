# 📘 SQLIB – SQL Syntax Notes

## 🔹 Database Operations

```sql
-- Create Database
CREATE DATABASE IF NOT EXISTS `database_name`;

-- Drop Database
DROP DATABASE IF EXISTS `database_name`;
```

---

## 🔹 Table Operations

```sql
-- Create Table
CREATE TABLE IF NOT EXISTS `table_name` (
    column1 datatype,
    column2 datatype,
    ...
);

-- Drop Table
DROP TABLE IF EXISTS `table_name`;

-- Truncate Table
TRUNCATE TABLE `table_name`;

-- Rename Table
RENAME TABLE `old_table_name` TO `new_table_name`;
```

---

## 🔹 Column Operations

```sql
-- Add Column
ALTER TABLE `table_name`
ADD COLUMN `column_name` datatype;

-- Drop Column
ALTER TABLE `table_name`
DROP COLUMN `column_name`;

-- Modify Column
ALTER TABLE `table_name`
MODIFY COLUMN `column_name` new_datatype;
```

---

## 🔹 Index Operations

```sql
-- Create Index
CREATE INDEX `index_name`
ON `table_name` (`col1`, `col2`, ...);

-- Create Unique Index
CREATE UNIQUE INDEX `index_name`
ON `table_name` (`col1`, `col2`, ...);

-- Drop Index
DROP INDEX `index_name` ON `table_name`;
```

---

## 🔹 Info/Utility

```sql
-- Show all tables in current database
SHOW TABLES;

-- Describe structure of table
DESC `table_name`;
```

---


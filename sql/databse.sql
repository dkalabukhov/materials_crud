-- Создание бд
CREATE DATABASE materials_crud;

-- Создание таблиц для импорта
CREATE TABLE
    materials_import (
        id SERIAL PRIMARY KEY,
        material_name VARCHAR(255),
        material_type VARCHAR(255),
        material_picture TEXT,
        price DECIMAL(10, 2),
        store_quantity INT,
        minimal_quantity INT,
        quantity_per_package INT,
        unit VARCHAR(10)
    );

CREATE TABLE
    suppliers_import (
        id SERIAL PRIMARY KEY,
        supplier_name VARCHAR(255),
        supplier_type VARCHAR(10),
        inn VARCHAR(12),
        rating INT,
        working_date DATE
    );

CREATE TABLE
    materials_suppliers_import (
        id SERiAL PRIMARY KEY,
        material_name VARCHAR(255),
        supplier_name VARCHAR(255)
    );

-- Копирование в таблицы для импорта
COPY materials_import (
    material_name,
    material_type,
    material_picture,
    price,
    store_quantity,
    minimal_quantity,
    quantity_per_package,
    unit
)
FROM
    '/Users/admin/prog/materials_crud/docs/normalized_materials.txt'
WITH
    (
        FORMAT CSV,
        HEADER FALSE,
        DELIMITER ',',
        ENCODING 'UTF8'
    );

COPY suppliers_import (
    supplier_name,
    supplier_type,
    inn,
    rating,
    working_date
)
FROM
    '/Users/admin/prog/materials_crud/docs/normalized_suppliers.txt'
WITH
    (
        FORMAT CSV,
        HEADER FALSE,
        DELIMITER ',',
        ENCODING 'UTF8'
    );

COPY materials_suppliers_import (material_name, supplier_name)
FROM
    '/Users/admin/prog/materials_crud/docs/materialsupplier_k_import 3.csv'
WITH
    (
        FORMAT CSV,
        HEADER TRUE,
        DELIMITER ';',
        ENCODING 'UTF8'
    );

-- Создание итоговых таблиц
CREATE TABLE
    material_types (
        id SERIAL PRIMARY KEY,
        material_type VARCHAR(255) UNIQUE
    );

INSERT INTO
    material_types (material_type)
SELECT DISTINCT
    material_type
FROM
    materials_import;

CREATE TABLE
    suppliers (
        id SERIAL PRIMARY KEY,
        supplier_name VARCHAR(255) UNIQUE,
        supplier_type VARCHAR(10),
        inn VARCHAR(12) UNIQUE,
        rating INT,
        working_date DATE
    );

INSERT INTO
    suppliers (
        supplier_name,
        supplier_type,
        inn,
        rating,
        working_date
    )
SELECT
    supplier_name,
    supplier_type,
    inn,
    rating,
    working_date
FROM
    suppliers_import;

CREATE TABLE
    materials (
        id SERIAL PRIMARY KEY,
        material_name VARCHAR(255) UNIQUE,
        material_type INT REFERENCES material_types (id),
        material_picture TEXT,
        price DECIMAL(10, 2),
        store_quantity INT,
        minimal_quantity INT,
        quantity_per_package INT,
        unit VARCHAR(10)
    );

INSERT INTO
    materials (
        material_name,
        material_type,
        material_picture,
        price,
        store_quantity,
        minimal_quantity,
        quantity_per_package,
        unit
    )
SELECT
    m.material_name,
    mt.id,
    m.material_picture,
    m.price,
    m.store_quantity,
    m.minimal_quantity,
    m.quantity_per_package,
    m.unit
FROM
    materials_import m
    JOIN material_types mt ON m.material_type = mt.material_type;

CREATE TABLE
    materials_suppliers (
        material_id INT REFERENCES materials (id),
        supplier_id INT REFERENCES suppliers (id),
        PRIMARY KEY (material_id, supplier_id)
    );

INSERT INTO
    materials_suppliers (material_id, supplier_id)
SELECT
    mt.id,
    su.id
FROM
    materials_suppliers_import mi
    JOIN materials mt ON mi.material_name = mt.material_name
    JOIN suppliers su ON mi.supplier_name = su.supplier_name;

ALTER TABLE materials
ADD COLUMN description TEXT;
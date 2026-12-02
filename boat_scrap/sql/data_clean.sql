use boat_scrap;
select * from boat;
SET SQL_SAFE_UPDATES = 0;

-- 1 . total record--
select count(*) as total_record from boat;
-- 2. check null value --

create or replace view null_check as 
SELECT
SUM(scraped_at IS NULL) scraped_at,
SUM(category_input IS NULL) category_input,
SUM(category_name IS NULL) category_name,
SUM(product_name IS NULL) product_name,
SUM(price IS NULL) price,
sum(mrp is null) mrp , 
SUM(discount_pct IS NULL) discount_pct,
SUM(rating IS NULL) rating,
SUM(product_url IS NULL) product_url
FROM boat;
-- mrp = 59 , dicount 63 , rating 176 

-- to fill null value
-- 1. MRP: no second price shown -> MRP equals price
UPDATE boat SET mrp = price WHERE mrp IS NULL;

-- 2. Discount: recalculate from price and MRP (no discount becomes 0)
UPDATE boat SET discount_pct = ROUND((mrp - price) / mrp * 100, 1);

-- 3 . here null let be null cause here null means be firat to do review 
-- i add a flage column and all rating that are not null move into this column
alter table boat add column has_rating tinyint(1);
UPDATE boat SET has_rating = (rating IS NOT NULL);
SET SQL_SAFE_UPDATES = 1;
select * from boat;

-- verify data tyoe
describe boat;

-- check unique value 

create or replace view unique_val as 
SELECT 'category_name' AS column_name, COUNT(DISTINCT category_name) AS unique_count,
GROUP_CONCAT(DISTINCT category_name ORDER BY category_name SEPARATOR ', ') AS unique_values
FROM boat
UNION ALL

SELECT 'product_url' AS column_name, COUNT(DISTINCT product_url) AS unique_count,
GROUP_CONCAT(DISTINCT product_url ORDER BY product_name SEPARATOR ', ') AS unique_values
FROM boat;

select * from unique_val;
SELECT
    SUM(mrp IS NULL)           AS null_mrp,        -- should be 0
    SUM(discount_pct IS NULL)  AS null_discount,   -- should be 0
    SUM(has_rating = 0)        AS products_without_rating
FROM boat;


select * from boat;
-- new clean dataset
create table clean_boat as 
select * from boat;

select * from clean_boat;

select * from boat;
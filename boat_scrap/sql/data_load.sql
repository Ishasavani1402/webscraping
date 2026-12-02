-- database creation
create database boat_scrap;
use boat_scrap;

-- table creation
create table boat(scraped_at datetime not null , 
category_input varchar(1000) , 
category_name varchar(100) , 
product_name varchar (100) , 
price decimal (10,2) not null , 
mrp decimal (10,2) ,  
discount_pct decimal (12,4) , 
rating decimal(2,1) , 
product_url varchar(1000));


-- add data into table 
set global local_infile = 1;

-- load data local infile

LOAD DATA LOCAL INFILE
'E:/webscraping/boat_scrap/boat_products.csv'

INTO TABLE boat

CHARACTER SET utf8mb4

FIELDS TERMINATED BY ','
ENCLOSED BY '"'

LINES TERMINATED BY '\r\n'

IGNORE 1 ROWS

(
@date_var,
category_input,
category_name,
product_name,
price,
@mrp,
@discount,
@rating,
product_url
)

SET
scraped_at = STR_TO_DATE(
TRIM(@date_var),
'%Y-%m-%d %H:%i:%s'
),

mrp = NULLIF(@mrp, ''),
discount_pct = NULLIF(@discount, ''),
rating = NULLIF(@rating, '');

truncate boat;
select * from boat;
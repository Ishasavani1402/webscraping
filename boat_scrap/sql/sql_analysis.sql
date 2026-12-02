select * from clean_boat;

-- kpi
-- 1 . avg discount 
select round(avg(discount_pct),2) as avg_discount from clean_boat;
-- 2 . avg price
select round(avg(price),2) as avg_price from clean_boat;
-- 3 . avg rate
select round(avg(rating),2) as avg_rate from clean_boat;
-- 4 total products
select count(distinct product_url) as total_product from clean_boat;

-- 5 what % of prodct give rate in each category
SELECT category_name, ROUND(AVG(has_rating) * 100, 1) AS pct_rated
FROM clean_boat GROUP BY category_name order by pct_rated desc;

-- 6 . what % of discount in each category
select category_name , round(avg(discount_pct),2) as avg_discount 
from clean_boat group by category_name order by avg_discount desc;

with prd_dic as (select category_name , product_name ,  round(avg(discount_pct),2) as avg_discount ,
dense_rank() over(partition by category_name order by round(avg(discount_pct),2) desc) as higest_discount_prd
from clean_boat group by category_name , product_name)
select  category_name , product_name , avg_discount from prd_dic where higest_discount_prd between 1 and 5;

-- 7 . each category wise higest priced product
with price_rnk as (select category_name , product_name , round(max(price),2) as total_price , 
dense_rank() over(partition by category_name order by round(max(price),2) desc) as higest_price_rnk
from clean_boat group by category_name , product_name)
select category_name , product_name , total_price from price_rnk where higest_price_rnk = 1 ;

-- 8. Price segments: budget vs premium split
SELECT
CASE
WHEN price < 1000 THEN 'Budget (<1000)'
WHEN price < 3000 THEN 'Mid (1000-2999)'
ELSE 'Premium (3000+)'
END AS segment,
COUNT(*) AS products,
ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM clean_boat), 2) AS pct_of_total,
ROUND(AVG(discount_pct), 1) AS avg_discount
FROM clean_boat
GROUP BY segment
ORDER BY MIN(price);

-- 9 . Does a bigger discount mean a lower rating?
SELECT CASE WHEN discount_pct < 20 THEN '0-19%'
            WHEN discount_pct < 40 THEN '20-39%'
            WHEN discount_pct < 60 THEN '40-59%'
            ELSE '60%+' END AS discount_band,
       COUNT(*)              AS products,
       ROUND(AVG(rating), 2) AS avg_rating
FROM clean_boat
GROUP BY discount_band;


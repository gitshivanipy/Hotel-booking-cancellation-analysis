-- name: overview
SELECT hotel, COUNT(*) AS bookings, ROUND(100.0*AVG(is_canceled),1) AS cancel_pct,
       ROUND(AVG(adr),1) AS avg_daily_rate
FROM bookings GROUP BY hotel;

-- name: lead_time
SELECT CASE WHEN lead_time<=7 THEN '1) 0-7 days' WHEN lead_time<=30 THEN '2) 8-30'
            WHEN lead_time<=90 THEN '3) 31-90' WHEN lead_time<=180 THEN '4) 91-180'
            ELSE '5) 181+' END AS lead_band,
       COUNT(*) AS bookings, ROUND(100.0*AVG(is_canceled),1) AS cancel_pct
FROM bookings GROUP BY lead_band ORDER BY lead_band;

-- name: segment
SELECT market_segment, COUNT(*) AS bookings, ROUND(100.0*AVG(is_canceled),1) AS cancel_pct
FROM bookings GROUP BY market_segment HAVING COUNT(*)>=500 ORDER BY cancel_pct DESC;

-- name: deposit
SELECT deposit_type, COUNT(*) AS bookings, ROUND(100.0*AVG(is_canceled),1) AS cancel_pct
FROM bookings GROUP BY deposit_type ORDER BY bookings DESC;

-- name: special_requests
SELECT MIN(total_of_special_requests,3) AS requests_3_means_3plus, COUNT(*) AS bookings,
       ROUND(100.0*AVG(is_canceled),1) AS cancel_pct
FROM bookings GROUP BY 1 ORDER BY 1;

-- name: lost_revenue
SELECT hotel, ROUND(SUM(adr*nights)) AS booked_value,
       ROUND(SUM(CASE WHEN is_canceled=1 THEN adr*nights ELSE 0 END)) AS cancelled_value,
       ROUND(100.0*SUM(CASE WHEN is_canceled=1 THEN adr*nights ELSE 0 END)/SUM(adr*nights),1) AS cancelled_pct
FROM bookings GROUP BY hotel;

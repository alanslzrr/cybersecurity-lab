-- 1. Failed logins outside working hours
SELECT COUNT(*) AS failed_out_of_hours FROM login_events WHERE success = 0 AND (TIME(happened) < '07:00' OR TIME(happened) >= '19:00');
-- 2. Which of them happened on 9 May
SELECT happened, username, country, source_ip FROM login_events WHERE success = 0 AND (TIME(happened) < '07:00' OR TIME(happened) >= '19:00') AND DATE(happened) = '2024-05-09' ORDER BY happened;
-- 3. Logins from countries where the company does not operate
SELECT country, COUNT(*) AS events, SUM(success) AS successful FROM login_events WHERE country NOT IN ('ES', 'PT', 'FR') GROUP BY country;
-- 4. Active staff in either Madrid office who work in Finance or Sales
SELECT employee_id, username, department, office FROM employees WHERE office LIKE 'Madrid-%' AND department IN ('Finance', 'Sales') AND left_on IS NULL ORDER BY department, employee_id;
-- 5. Everyone outside IT who needs the new policy notice
SELECT COUNT(*) AS recipients FROM employees WHERE NOT department = 'IT' AND left_on IS NULL;

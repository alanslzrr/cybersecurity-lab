-- 1. INNER JOIN: devices that have gone more than 180 days without patches, with their user
SELECT d.device_id, d.system_name, d.last_patched, e.username, e.department FROM devices AS d INNER JOIN employees AS e ON e.employee_id = d.employee_id WHERE d.last_patched < DATE_SUB('2024-05-13', INTERVAL 180 DAY) ORDER BY d.last_patched;
-- 2. LEFT JOIN: devices without a user
SELECT COUNT(*) AS devices, COUNT(e.employee_id) AS assigned, SUM(e.employee_id IS NULL) AS unassigned FROM devices AS d LEFT JOIN employees AS e ON e.employee_id = d.employee_id;
-- 3. RIGHT JOIN: active employees without a device
SELECT e.username, e.department, e.office FROM devices AS d RIGHT JOIN employees AS e ON e.employee_id = d.employee_id WHERE d.device_id IS NULL AND e.left_on IS NULL ORDER BY e.username;
-- 4. Accounts used after the person left the company
SELECT e.username, e.left_on, l.source_ip, l.country, COUNT(*) AS attempts, SUM(l.success) AS successful, MIN(l.happened) AS first_seen FROM login_events AS l INNER JOIN employees AS e ON e.username = l.username WHERE l.happened > e.left_on GROUP BY e.username, e.left_on, l.source_ip, l.country;
-- 5. Devices still assigned to people who have left
SELECT d.device_id, e.username, e.left_on FROM devices AS d INNER JOIN employees AS e ON e.employee_id = d.employee_id WHERE e.left_on IS NOT NULL ORDER BY d.device_id;

-- Accounts as found by the vulnerability assessment (exercise 4.7).
CREATE USER 'shop'@'%' IDENTIFIED BY 'shop';
GRANT ALL PRIVILEGES ON *.* TO 'shop'@'%';
CREATE USER 'report'@'%' IDENTIFIED BY '';
GRANT SELECT ON brisa.* TO 'report'@'%';

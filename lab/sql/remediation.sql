-- Least privilege, no empty passwords, TLS only and no remote administration.
DROP USER 'shop'@'%';
CREATE USER 'shop'@'10.20.0.%' IDENTIFIED BY 'Lab-shop-7Qv2xT9m' REQUIRE SSL;
GRANT SELECT, INSERT, UPDATE ON brisa.devices TO 'shop'@'10.20.0.%';
DROP USER 'report'@'%';
CREATE USER 'report'@'10.20.0.10' IDENTIFIED BY 'Lab-report-3Zk8pL5w' REQUIRE SSL;
GRANT SELECT ON brisa.* TO 'report'@'10.20.0.10';
DROP USER 'root'@'%';
SET GLOBAL require_secure_transport = ON;
SET GLOBAL local_infile = OFF;

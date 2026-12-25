USE brisa;
CREATE TABLE employees (
  employee_id INT PRIMARY KEY,
  username    VARCHAR(32) NOT NULL UNIQUE,
  full_name   VARCHAR(80) NOT NULL,
  department  VARCHAR(20) NOT NULL,
  office      VARCHAR(20) NOT NULL,
  left_on     DATE NULL
);
CREATE TABLE devices (
  device_id    CHAR(6) PRIMARY KEY,
  employee_id  INT NULL REFERENCES employees (employee_id),
  system_name  VARCHAR(20) NOT NULL,
  last_patched DATE NOT NULL
);
CREATE TABLE login_events (
  event_id   INT PRIMARY KEY,
  username   VARCHAR(32) NOT NULL,
  happened   DATETIME NOT NULL,
  country    CHAR(2) NOT NULL,
  source_ip  VARCHAR(15) NOT NULL,
  success    TINYINT NOT NULL
);

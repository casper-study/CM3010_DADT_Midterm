-- READ only
CREATE ROLE IF NOT EXISTS 'viewer';
GRANT SELECT ON recalls_history.* TO 'viewer';

-- READ, UPDATE
CREATE ROLE IF NOT EXISTS 'admin';
GRANT SELECT, UPDATE ON recalls_history.* TO 'admin';

-- Create accounts
CREATE USER IF NOT EXISTS 'a_user'@'localhost' 
IDENTIFIED BY 'password_of_a_user';
GRANT 'viewer' TO 'a_user'@'localhost';
SET DEFAULT ROLE 'viewer' TO 'a_user'@'localhost';

CREATE USER IF NOT EXISTS 'a_admin'@'localhost' 
IDENTIFIED BY 'password_of_a_admin';
GRANT 'admin' TO 'a_admin'@'localhost';
SET DEFAULT ROLE 'admin' TO 'a_admin'@'localhost';
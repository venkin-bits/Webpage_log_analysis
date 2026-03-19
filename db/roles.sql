-- RBAC setup: create analyst and auditor MySQL users
-- Grant analyst access to raw logs, auditor access to summary view only

USE log_analysis;

-- Create analyst user (full access to logs)
CREATE USER IF NOT EXISTS 'analyst'@'localhost' IDENTIFIED BY 'analyst_password_123';
GRANT SELECT, INSERT, UPDATE ON log_analysis.logs TO 'analyst'@'localhost';
GRANT SELECT, INSERT, UPDATE ON log_analysis.alerts TO 'analyst'@'localhost';
GRANT SELECT ON log_analysis.users TO 'analyst'@'localhost';
GRANT SELECT ON log_analysis.roles TO 'analyst'@'localhost';
FLUSH PRIVILEGES;

-- Create auditor user (read-only access to summary views)
CREATE USER IF NOT EXISTS 'auditor'@'localhost' IDENTIFIED BY 'auditor_password_123';
GRANT SELECT ON log_analysis.logs TO 'auditor'@'localhost';
GRANT SELECT ON log_analysis.alerts TO 'auditor'@'localhost';
FLUSH PRIVILEGES;

-- Insert role definitions
INSERT INTO roles (role_name, description) VALUES
('analyst', 'Full access to logs and alerts for analysis'),
('auditor', 'Read-only access to logs and alerts for auditing');

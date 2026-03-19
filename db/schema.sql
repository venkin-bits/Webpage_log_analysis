-- Create MySQL schema for a cybersecurity log analysis system
-- with 4 tables: roles, users, logs, alerts
-- Include indexes on ip_address+timestamp and foreign keys

CREATE DATABASE IF NOT EXISTS log_analysis;
USE log_analysis;

-- Roles table
CREATE TABLE IF NOT EXISTS roles (
    role_id INT PRIMARY KEY AUTO_INCREMENT,
    role_name VARCHAR(50) NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Users table
CREATE TABLE IF NOT EXISTS users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role_id INT NOT NULL,
    email VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (role_id) REFERENCES roles(role_id) ON DELETE RESTRICT
);

-- Logs table
CREATE TABLE IF NOT EXISTS logs (
    log_id INT PRIMARY KEY AUTO_INCREMENT,
    ip_address VARCHAR(15) NOT NULL,
    timestamp DATETIME NOT NULL,
    method VARCHAR(10),
    uri VARCHAR(500),
    status_code INT,
    bytes_sent INT,
    user_agent VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_ip_timestamp (ip_address, timestamp),
    INDEX idx_status_code (status_code),
    INDEX idx_timestamp (timestamp)
);

-- Alerts table
CREATE TABLE IF NOT EXISTS alerts (
    alert_id INT PRIMARY KEY AUTO_INCREMENT,
    log_id INT NOT NULL,
    alert_type VARCHAR(50) NOT NULL,
    severity ENUM('INFO', 'WARNING', 'CRITICAL') DEFAULT 'INFO',
    description TEXT,
    ip_address VARCHAR(15),
    is_resolved BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP NULL,
    FOREIGN KEY (log_id) REFERENCES logs(log_id) ON DELETE CASCADE,
    INDEX idx_severity (severity),
    INDEX idx_is_resolved (is_resolved),
    INDEX idx_created_at (created_at),
    UNIQUE KEY unique_alert (log_id, alert_type)
);

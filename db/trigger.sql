-- MySQL AFTER INSERT trigger on logs table
-- Detect brute force: >5 failed logins from same IP within 1 minute
-- Auto-insert CRITICAL alert, skip duplicates

USE log_analysis;

DELIMITER $$

CREATE TRIGGER IF NOT EXISTS brute_force_detection
AFTER INSERT ON logs FOR EACH ROW
BEGIN
    DECLARE failed_count INT;
    DECLARE window_start DATETIME;
    
    -- Only trigger on failed login attempts (status 401, 403)
    IF NEW.status_code IN (401, 403) THEN
        -- Calculate the 1-minute window
        SET window_start = DATE_SUB(NEW.timestamp, INTERVAL 1 MINUTE);
        
        -- Count failed attempts from the same IP in the last minute
        SELECT COUNT(*) INTO failed_count
        FROM logs
        WHERE ip_address = NEW.ip_address
        AND timestamp >= window_start
        AND status_code IN (401, 403);
        
        -- If more than 5 failed attempts, create CRITICAL alert
        IF failed_count > 5 THEN
            INSERT IGNORE INTO alerts (
                log_id,
                alert_type,
                severity,
                description,
                ip_address
            ) VALUES (
                NEW.log_id,
                'BRUTE_FORCE',
                'CRITICAL',
                CONCAT('Brute force attack detected: ', failed_count, ' failed login attempts from ', NEW.ip_address, ' in 1 minute'),
                NEW.ip_address
            );
        END IF;
    END IF;
END$$

DELIMITER ;

#!/usr/bin/env python3
"""
Inject 8 failed login attempts from IP 10.0.0.99
to the logs table to trigger brute force detection
"""

from datetime import datetime, timedelta
from log_parser import LogEntry
from db_insert import LogDatabaseManager
import sys


def simulate_brute_force():
    """
    Simulate a brute force attack by inserting 8 failed login attempts
    from IP 10.0.0.99 within a 1-minute window to trigger the trigger.
    """
    
    print("Starting brute force simulation...")
    print("Injecting 8 failed login attempts from IP 10.0.0.99\n")
    
    # Create database manager
    db_manager = LogDatabaseManager()
    
    # Base timestamp for the attack (start time)
    base_time = datetime.now() - timedelta(seconds=30)
    
    # Create 8 failed login attempts within 1 minute window
    failed_attempts = []
    for i in range(8):
        # Spread attempts across the minute (roughly every 7-8 seconds)
        attempt_time = base_time + timedelta(seconds=i * 8)
        
        # Create a failed login attempt (status 401 = Unauthorized)
        log_entry = LogEntry(
            ip="10.0.0.99",
            timestamp=attempt_time,
            method="POST",
            uri="/login",
            status_code=401,  # Failed login
            bytes_sent=1024,
            user_agent="Mozilla/5.0 (Attacker Tool)",
            referer="http://target.com/login"
        )
        failed_attempts.append(log_entry)
        print(f"Attempt {i+1}: {attempt_time.strftime('%H:%M:%S')} - POST /login (401 Unauthorized)")
    
    print("\nInserting failed login attempts into database...")
    
    # Insert the failed attempts
    if db_manager.batch_insert_logs(failed_attempts):
        print("\n✓ Brute force attack simulation complete!")
        print("The database trigger should have detected >5 failed attempts")
        print("and automatically created a CRITICAL alert.\n")
        print("To verify, run:")
        print("  python alert_report.py")
        return True
    else:
        print("\n✗ Failed to insert brute force attempts")
        return False
    
    db_manager.close()


def verify_trigger_fired():
    """Verify that the trigger created an alert"""
    from db_insert import LogDatabaseManager
    
    db_manager = LogDatabaseManager()
    cursor = db_manager.connection.cursor(dictionary=True)
    
    try:
        query = """
            SELECT COUNT(*) as alert_count
            FROM alerts
            WHERE alert_type = 'BRUTE_FORCE'
            AND severity = 'CRITICAL'
            AND ip_address = '10.0.0.99'
            AND created_at >= DATE_SUB(NOW(), INTERVAL 5 MINUTE)
        """
        cursor.execute(query)
        result = cursor.fetchone()
        
        if result and result['alert_count'] > 0:
            print(f"\n✓ Trigger verification SUCCESS: {result['alert_count']} CRITICAL alert(s) created")
            return True
        else:
            print("\n✗ Trigger verification FAILED: No alerts created")
            return False
            
    except Exception as e:
        print(f"Error verifying trigger: {e}")
        return False
    finally:
        cursor.close()
        db_manager.close()


if __name__ == "__main__":
    success = simulate_brute_force()
    if success:
        # Optional: verify the trigger fired
        # verify_trigger_fired()
        pass
    sys.exit(0 if success else 1)

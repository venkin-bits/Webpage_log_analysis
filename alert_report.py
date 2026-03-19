#!/usr/bin/env python3
"""
Query alerts table for unresolved entries in last 24 hours
Print formatted report grouped by severity
"""

import mysql.connector
from mysql.connector import Error
from datetime import datetime, timedelta
from typing import List, Dict
import sys


class AlertReporter:
    """Generate alert reports from the database"""
    
    def __init__(self, host: str = 'localhost', user: str = 'auditor',
                 password: str = 'auditor_password_123', database: str = 'log_analysis'):
        """Initialize database connection"""
        self.connection = None
        try:
            self.connection = mysql.connector.connect(
                host=host,
                user=user,
                password=password,
                database=database
            )
            print(f"Connected to {database} database successfully\n")
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            sys.exit(1)
    
    def get_unresolved_alerts_24h(self) -> List[Dict]:
        """
        Query alerts table for unresolved entries in last 24 hours.
        
        Returns:
            List of alert dictionaries
        """
        if not self.connection:
            print("Database connection not established")
            return []
        
        cursor = self.connection.cursor(dictionary=True)
        
        try:
            # Calculate 24 hours ago
            time_24h_ago = datetime.now() - timedelta(hours=24)
            
            query = """
                SELECT 
                    alert_id,
                    alert_type,
                    severity,
                    description,
                    ip_address,
                    created_at
                FROM alerts
                WHERE is_resolved = FALSE
                AND created_at >= %s
                ORDER BY severity DESC, created_at DESC
            """
            
            cursor.execute(query, (time_24h_ago,))
            alerts = cursor.fetchall()
            return alerts
            
        except Error as e:
            print(f"Error querying alerts: {e}")
            return []
        finally:
            cursor.close()
    
    def format_report(self, alerts: List[Dict]) -> str:
        """
        Format alerts into a readable report grouped by severity.
        
        Args:
            alerts: List of alert dictionaries
            
        Returns:
            Formatted report string
        """
        if not alerts:
            return "No unresolved alerts in the last 24 hours."
        
        # Group by severity
        severity_order = {'CRITICAL': 0, 'WARNING': 1, 'INFO': 2}
        grouped = {'CRITICAL': [], 'WARNING': [], 'INFO': []}
        
        for alert in alerts:
            severity = alert['severity']
            if severity in grouped:
                grouped[severity].append(alert)
        
        report = f"""
{'='*80}
UNRESOLVED ALERTS REPORT (Last 24 Hours)
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*80}
"""
        
        for severity in ['CRITICAL', 'WARNING', 'INFO']:
            alerts_by_severity = grouped[severity]
            if alerts_by_severity:
                report += f"\n{severity} ALERTS ({len(alerts_by_severity)}):\n"
                report += "-" * 80 + "\n"
                
                for alert in alerts_by_severity:
                    report += f"  Alert ID: {alert['alert_id']}\n"
                    report += f"  Type: {alert['alert_type']}\n"
                    report += f"  IP Address: {alert['ip_address']}\n"
                    report += f"  Created: {alert['created_at']}\n"
                    report += f"  Description: {alert['description']}\n"
                    report += "\n"
        
        report += "=" * 80 + "\n"
        return report
    
    def print_report(self):
        """Query and print the alert report"""
        alerts = self.get_unresolved_alerts_24h()
        report = self.format_report(alerts)
        print(report)
        return alerts
    
    def close(self):
        """Close database connection"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("Database connection closed")


if __name__ == "__main__":
    reporter = AlertReporter()
    reporter.print_report()
    reporter.close()

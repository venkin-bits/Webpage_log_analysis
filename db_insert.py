#!/usr/bin/env python3
"""
Batch insert log entries into MySQL using parameterized queries
Use mysql-connector-python, executemany for performance
"""

import mysql.connector
from mysql.connector import Error
from log_parser import LogEntry
from typing import List
import sys


class LogDatabaseManager:
    """Manager class for database operations"""
    
    def __init__(self, host: str = 'localhost', user: str = 'analyst', 
                 password: str = 'analyst_password_123', database: str = 'log_analysis'):
        """Initialize database connection"""
        self.connection = None
        try:
            self.connection = mysql.connector.connect(
                host=host,
                user=user,
                password=password,
                database=database
            )
            print(f"Connected to {database} database successfully")
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            sys.exit(1)
    
    def batch_insert_logs(self, log_entries: List[LogEntry], batch_size: int = 1000) -> bool:
        """
        Batch insert log entries into MySQL using executemany for performance.
        
        Args:
            log_entries: List of LogEntry objects
            batch_size: Number of records to insert per batch
            
        Returns:
            True if successful, False otherwise
        """
        if not self.connection:
            print("Database connection not established")
            return False
        
        cursor = self.connection.cursor()
        insert_query = """
            INSERT INTO logs (ip_address, timestamp, method, uri, status_code, bytes_sent, user_agent)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        
        try:
            total_inserted = 0
            
            # Process in batches
            for i in range(0, len(log_entries), batch_size):
                batch = log_entries[i:i + batch_size]
                data = [
                    (
                        entry.ip,
                        entry.timestamp,
                        entry.method,
                        entry.uri,
                        entry.status_code,
                        entry.bytes_sent,
                        entry.user_agent
                    )
                    for entry in batch
                ]
                
                cursor.executemany(insert_query, data)
                self.connection.commit()
                total_inserted += len(batch)
                print(f"Inserted {total_inserted} / {len(log_entries)} log entries")
            
            print(f"Successfully inserted {total_inserted} log entries")
            return True
            
        except Error as e:
            print(f"Error inserting logs: {e}")
            self.connection.rollback()
            return False
        finally:
            cursor.close()
    
    def insert_single_log(self, log_entry: LogEntry) -> bool:
        """
        Insert a single log entry.
        
        Args:
            log_entry: LogEntry object
            
        Returns:
            True if successful, False otherwise
        """
        if not self.connection:
            print("Database connection not established")
            return False
        
        cursor = self.connection.cursor()
        insert_query = """
            INSERT INTO logs (ip_address, timestamp, method, uri, status_code, bytes_sent, user_agent)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        
        try:
            cursor.execute(insert_query, (
                log_entry.ip,
                log_entry.timestamp,
                log_entry.method,
                log_entry.uri,
                log_entry.status_code,
                log_entry.bytes_sent,
                log_entry.user_agent
            ))
            self.connection.commit()
            return True
        except Error as e:
            print(f"Error inserting log: {e}")
            self.connection.rollback()
            return False
        finally:
            cursor.close()
    
    def close(self):
        """Close database connection"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("Database connection closed")


if __name__ == "__main__":
    # Example usage
    from log_parser import parse_log_file
    
    # Parse log file
    log_file = "access.log"
    entries = parse_log_file(log_file)
    
    if entries:
        # Insert into database
        db_manager = LogDatabaseManager()
        db_manager.batch_insert_logs(entries)
        db_manager.close()
    else:
        print("No log entries to insert")

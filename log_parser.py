#!/usr/bin/env python3
"""
Parse Apache Combined Log Format using regex
Return dataclass with: ip, timestamp, method, uri, status_code, bytes, user_agent
"""

from dataclasses import dataclass
from datetime import datetime
import re
from typing import Optional

# Apache Combined Log Format:
# 127.0.0.1 - frank [10/Oct/2000:13:55:36 -0700] "GET /apache_pb.gif HTTP/1.0" 200 2326 "http://www.example.com/start.html" "Mozilla/4.08 [en] (X11; I; Linux 2.2.6 i686)"

LOG_PATTERN = r'''
    (?P<ip>[\d.]+)\s+                                  # IP address
    (?P<remote_user>\S+)\s+                            # Remote user
    (?P<user>\S+)\s+                                   # User
    \[(?P<timestamp>[^\]]+)\]\s+                       # Timestamp
    "(?P<method>\w+)\s+(?P<uri>\S+)\s+(?P<http_version>\S+)"\s+  # Request line
    (?P<status_code>\d+)\s+                            # Status code
    (?P<bytes_sent>\d+|-)\s+                           # Bytes sent
    "(?P<referer>[^"]*)"\s+                            # Referer
    "(?P<user_agent>[^"]*)"                            # User agent
'''

COMPILE_PATTERN = re.compile(LOG_PATTERN, re.VERBOSE)


@dataclass
class LogEntry:
    """Dataclass for parsed log entries"""
    ip: str
    timestamp: datetime
    method: str
    uri: str
    status_code: int
    bytes_sent: int
    user_agent: str
    referer: str = ""


def parse_log_line(line: str) -> Optional[LogEntry]:
    """
    Parse a single Apache Combined Log Format line.
    
    Args:
        line: A single log line string
        
    Returns:
        LogEntry dataclass or None if parsing fails
    """
    match = COMPILE_PATTERN.match(line)
    if not match:
        return None
    
    try:
        # Parse timestamp: 10/Oct/2000:13:55:36 -0700
        timestamp_str = match.group('timestamp')
        timestamp = datetime.strptime(timestamp_str.split(' ')[0], '%d/%b/%Y:%H:%M:%S')
        
        # Handle bytes_sent (could be '-' for 0)
        bytes_sent = int(match.group('bytes_sent')) if match.group('bytes_sent') != '-' else 0
        
        return LogEntry(
            ip=match.group('ip'),
            timestamp=timestamp,
            method=match.group('method'),
            uri=match.group('uri'),
            status_code=int(match.group('status_code')),
            bytes_sent=bytes_sent,
            user_agent=match.group('user_agent'),
            referer=match.group('referer')
        )
    except (ValueError, AttributeError) as e:
        print(f"Error parsing log line: {e}")
        return None


def parse_log_file(filepath: str) -> list[LogEntry]:
    """
    Parse an entire Apache log file.
    
    Args:
        filepath: Path to the log file
        
    Returns:
        List of LogEntry objects
    """
    entries = []
    try:
        with open(filepath, 'r') as f:
            for line in f:
                entry = parse_log_line(line.strip())
                if entry:
                    entries.append(entry)
    except FileNotFoundError:
        print(f"File not found: {filepath}")
    
    return entries


if __name__ == "__main__":
    # Example usage
    sample_log = '127.0.0.1 - frank [10/Oct/2000:13:55:36 -0700] "GET /apache_pb.gif HTTP/1.0" 200 2326 "http://www.example.com/start.html" "Mozilla/4.08 [en] (X11; I; Linux 2.2.6 i686)"'
    entry = parse_log_line(sample_log)
    if entry:
        print(f"Parsed: {entry}")

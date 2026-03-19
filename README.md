# Webpage Log Analysis System

A cybersecurity log analysis system that parses Apache web server logs, stores them in MySQL, and automatically detects brute force attacks using database triggers.

## Project Structure

```
├── db/
│   ├── schema.sql          # Database schema (4 tables: roles, users, logs, alerts)
│   ├── roles.sql           # RBAC setup (analyst and auditor users)
│   └── trigger.sql         # Brute force detection trigger
├── log_parser.py           # Parse Apache Combined Log Format
├── db_insert.py            # Batch insert logs into MySQL
├── alert_report.py         # Query and format alert reports
├── simulate_bruteforce.py  # Inject test brute force attempts
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Features

- **Log Parsing**: Regex-based parsing of Apache Combined Log Format
- **Database Storage**: MySQL backend with normalized schema
- **RBAC**: Role-based access control (analyst and auditor)
- **Automated Detection**: MySQL trigger detects brute force attacks (>5 failed logins in 1 minute)
- **Alert System**: Critical alerts auto-generated on brute force detection
- **Reporting**: Generate formatted reports of unresolved alerts

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Database

Run the SQL scripts in order:

```bash
mysql -u root -p < db/schema.sql
mysql -u root -p log_analysis < db/roles.sql
mysql -u root -p log_analysis < db/trigger.sql
```

### 3. Verify Setup

```bash
mysql -u analyst -p log_analysis
SELECT * FROM roles;
EXIT;
```

## Usage

### Parse Logs and Insert into Database

```python
from log_parser import parse_log_file
from db_insert import LogDatabaseManager

# Parse log file
entries = parse_log_file("access.log")

# Insert into database
db_manager = LogDatabaseManager()
db_manager.batch_insert_logs(entries, batch_size=1000)
db_manager.close()
```

### Generate Alert Report

```bash
python alert_report.py
```

### Simulate Brute Force Attack

```bash
python simulate_bruteforce.py
```

This will:
1. Inject 8 failed login attempts from IP 10.0.0.99 within 1 minute
2. Trigger the database trigger to detect the attack
3. Auto-create a CRITICAL alert

Then verify with:
```bash
python alert_report.py
```

## Database Schema

### logs table
- ip_address: Source IP
- timestamp: Request time
- method: HTTP method (GET, POST, etc.)
- uri: Requested resource
- status_code: HTTP status code
- bytes_sent: Response size
- user_agent: Client user agent
- Indexes on (ip_address, timestamp) for fast brute force detection

### alerts table
- alert_type: Type of alert (BRUTE_FORCE, etc.)
- severity: INFO, WARNING, CRITICAL
- ip_address: Source of suspicious activity
- is_resolved: Alert status
- Unique constraint to prevent duplicate alerts

## Configuration

Update connection parameters in Python files:

**db_insert.py** (line ~18):
```python
LogDatabaseManager(
    host='localhost',
    user='analyst',
    password='analyst_password_123',
    database='log_analysis'
)
```

**alert_report.py** (line ~14):
```python
AlertReporter(
    host='localhost',
    user='auditor',
    password='auditor_password_123',
    database='log_analysis'
)
```

## Security Notes

- Change default passwords in production
- Use SSL for database connections
- Regularly rotate credentials
- Monitor alerts table for suspicious activity
- Archive old logs periodically

## Troubleshooting

**Connection Error**: Verify MySQL is running and credentials are correct
```bash
mysql -u analyst -p log_analysis
```

**Trigger Not Firing**: Check trigger syntax was applied correctly
```sql
SHOW TRIGGERS IN log_analysis;
```

**No Alerts Generated**: Verify logs table has 401/403 status codes
```sql
SELECT COUNT(*) FROM logs WHERE status_code IN (401, 403);
```

## License

See LICENSE file for details.

# Universal Data Copilot - Python SDK

Python client for Universal Data Copilot API.

## Installation

```bash
pip install -e .
```

## Usage

```python
from data_copilot import DataCopilot

# Initialize client
copilot = DataCopilot()

# Run a query
result = copilot.query("Show top 10 suppliers by region")

print(f"Found {result['row_count']} rows")
print(f"SQL: {result['sql']}")
print(f"Results: {result['results']}")

# Get just the results
results = copilot.get_results("Count employees by department")

# Get just the SQL
sql = copilot.get_sql("Total spend by supplier")
```

## API Reference

### DataCopilot(base_url, api_key)

Initialize the client.

**Parameters:**
- `base_url` (str): API base URL (default: "http://localhost:8000")
- `api_key` (str, optional): API key for authentication

### query(question)

Execute a natural language query.

**Returns:** Dict with keys:
- `question`: Original question
- `intent`: Extracted intent
- `sql`: Generated SQL
- `results`: Query results
- `row_count`: Number of rows
- `execution_time_ms`: Execution time

### get_results(question)

Get just the results array.

### get_sql(question)

Get just the generated SQL string.

### health()

Check API health status.

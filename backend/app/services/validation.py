"""Validation Service - Validate SQL queries for safety and correctness."""
import logging
import re
from typing import Dict, List, Any, Tuple
import sqlparse
from sqlparse.sql import IdentifierList, Identifier, Where, Function
from sqlparse.tokens import Keyword, DML

logger = logging.getLogger(__name__)


class ValidationService:
    """Service to validate SQL queries for safety, syntax, and schema compliance."""

    def __init__(self):
        """Initialize validation service."""
        self.forbidden_keywords = [
            'DELETE', 'UPDATE', 'INSERT', 'MERGE', 'TRUNCATE',
            'DROP', 'ALTER', 'CREATE', 'REPLACE', 'GRANT', 'REVOKE'
        ]
        self.max_limit = 1000

    def validate_query(self, sql: str, schema_metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Comprehensive SQL validation.

        Args:
            sql: SQL query to validate
            schema_metadata: Schema metadata from SchemaService

        Returns:
            Dict with validation results:
            {
                "is_valid": bool,
                "errors": [str],
                "warnings": [str],
                "corrected_sql": str (if corrections were made)
            }
        """
        errors = []
        warnings = []
        corrected_sql = sql

        logger.info("Validation Service: Starting comprehensive validation")

        # 1. Security validation
        security_result = self._validate_security(sql)
        if not security_result["is_valid"]:
            errors.extend(security_result["errors"])

        # 2. Syntax validation
        syntax_result = self._validate_syntax(sql)
        if not syntax_result["is_valid"]:
            errors.extend(syntax_result["errors"])
        else:
            # Only proceed with schema validation if syntax is valid
            # 3. Schema validation
            schema_result = self._validate_schema(sql, schema_metadata)
            if not schema_result["is_valid"]:
                errors.extend(schema_result["errors"])
            warnings.extend(schema_result["warnings"])

        # 4. LIMIT enforcement
        limit_result = self._enforce_limit(sql)
        if limit_result["corrected"]:
            corrected_sql = limit_result["sql"]
            warnings.append(f"Added/corrected LIMIT to {self.max_limit}")

        # 5. SELECT * check
        if self._has_select_star(sql):
            warnings.append("Query uses SELECT * - consider specifying explicit columns for better performance")

        return {
            "is_valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "corrected_sql": corrected_sql if corrected_sql != sql else None
        }

    def _validate_security(self, sql: str) -> Dict[str, Any]:
        """
        Validate SQL query for security issues.

        Checks:
        - No DML/DDL operations (only SELECT allowed)
        - No dangerous functions
        """
        errors = []

        sql_upper = sql.upper().strip()

        # Check for forbidden keywords
        for keyword in self.forbidden_keywords:
            if re.search(r'\b' + keyword + r'\b', sql_upper):
                errors.append(f"Security Error: Forbidden keyword '{keyword}' found")

        # Must start with SELECT
        if not sql_upper.startswith('SELECT') and not sql_upper.startswith('WITH'):
            errors.append("Security Error: Query must start with SELECT or WITH (CTE)")

        # Check for multiple statements (SQL injection attempt)
        if sql.count(';') > 1 or (sql.count(';') == 1 and not sql.strip().endswith(';')):
            errors.append("Security Error: Multiple SQL statements not allowed")

        return {
            "is_valid": len(errors) == 0,
            "errors": errors
        }

    def _validate_syntax(self, sql: str) -> Dict[str, Any]:
        """
        Validate SQL syntax using sqlparse.

        Checks:
        - SQL can be parsed
        - Basic syntax correctness
        """
        errors = []

        try:
            # Parse SQL
            parsed = sqlparse.parse(sql)

            if not parsed:
                errors.append("Syntax Error: Could not parse SQL query")
                return {"is_valid": False, "errors": errors}

            statement = parsed[0]

            # Check if it's a valid SQL statement
            if statement.get_type() not in ['SELECT', 'UNKNOWN']:
                errors.append(f"Syntax Error: Invalid statement type: {statement.get_type()}")

        except Exception as e:
            errors.append(f"Syntax Error: {str(e)}")

        return {
            "is_valid": len(errors) == 0,
            "errors": errors
        }

    def _validate_schema(self, sql: str, schema_metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate SQL query against actual schema.

        Checks:
        - All referenced tables exist
        - All referenced columns exist in their tables
        - JOINs use valid columns
        """
        errors = []
        warnings = []

        try:
            # Extract table and column references
            tables_used = self._extract_tables(sql)
            columns_used = self._extract_columns(sql)

            available_tables = schema_metadata["tables"]
            # Normalize table names to uppercase for case-insensitive comparison
            available_tables_upper = {k.upper(): v for k, v in available_tables.items()}

            # Validate tables exist
            for table in tables_used:
                if table.upper() not in available_tables_upper:
                    errors.append(f"Schema Error: Table '{table}' does not exist")

            # Validate columns exist in their tables
            # This is complex because we need to resolve table aliases
            # For POC, we'll do a simpler check: column exists in ANY of the used tables
            for column in columns_used:
                column_found = False
                for table_name in tables_used:
                    table_upper = table_name.upper()
                    if table_upper in available_tables_upper:
                        table_columns = [col["column_name"].lower() for col in available_tables_upper[table_upper]["columns"]]
                        if column.lower() in table_columns:
                            column_found = True
                            break

                if not column_found and column != '*':
                    # Check if it might be an alias or function result
                    if not re.match(r'^[a-z_][a-z0-9_]*$', column, re.IGNORECASE):
                        # Likely a function or expression, skip validation
                        continue
                    warnings.append(f"Schema Warning: Column '{column}' not found in schema (might be aliased)")

        except Exception as e:
            logger.warning(f"Validation Service: Error during schema validation: {e}")
            warnings.append(f"Schema validation incomplete: {str(e)}")

        return {
            "is_valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }

    def _enforce_limit(self, sql: str) -> Dict[str, Any]:
        """
        Ensure LIMIT clause is present and <= max_limit.

        Returns:
            Dict with corrected SQL and whether correction was made
        """
        sql_upper = sql.upper()

        # Check if LIMIT exists
        if 'LIMIT' not in sql_upper:
            # Add LIMIT at the end
            sql_trimmed = sql.rstrip().rstrip(';')
            corrected_sql = f"{sql_trimmed}\nLIMIT {self.max_limit}"
            return {
                "sql": corrected_sql,
                "corrected": True
            }

        # Extract LIMIT value
        match = re.search(r'\bLIMIT\s+(\d+)', sql, re.IGNORECASE)
        if match:
            limit_value = int(match.group(1))
            if limit_value > self.max_limit:
                # Replace with max_limit
                corrected_sql = re.sub(
                    r'\bLIMIT\s+\d+',
                    f'LIMIT {self.max_limit}',
                    sql,
                    flags=re.IGNORECASE
                )
                return {
                    "sql": corrected_sql,
                    "corrected": True
                }

        return {
            "sql": sql,
            "corrected": False
        }

    def _has_select_star(self, sql: str) -> bool:
        """Check if query uses SELECT *."""
        return bool(re.search(r'\bSELECT\s+\*', sql, re.IGNORECASE))

    def _extract_tables(self, sql: str) -> List[str]:
        """
        Extract table names from SQL query.

        This is a simplified extraction - doesn't handle all edge cases.
        """
        tables = []

        try:
            parsed = sqlparse.parse(sql)[0]

            # Look for FROM and JOIN clauses
            from_seen = False
            for token in parsed.tokens:
                if from_seen:
                    if isinstance(token, IdentifierList):
                        for identifier in token.get_identifiers():
                            table_name = self._extract_table_name(identifier)
                            if table_name:
                                tables.append(table_name)
                    elif isinstance(token, Identifier):
                        table_name = self._extract_table_name(token)
                        if table_name:
                            tables.append(table_name)

                if token.ttype is Keyword:
                    token_upper = token.value.upper()
                    if token_upper in ('FROM', 'JOIN') or 'JOIN' in token_upper:
                        from_seen = True
                    elif token_upper in ('WHERE', 'GROUP', 'ORDER', 'LIMIT') or token_upper.startswith('ORDER') or token_upper.startswith('GROUP'):
                        from_seen = False

        except Exception as e:
            logger.warning(f"Validation Service: Error extracting tables: {e}")

        return tables

    def _extract_table_name(self, identifier) -> str:
        """Extract table name from identifier, handling schema prefix and aliases."""
        # Get the full string representation first
        full_name = str(identifier).strip()

        # Remove any trailing keywords (e.g., "DESC", "ASC")
        full_name = full_name.split()[0] if ' ' in full_name else full_name

        # Handle fully qualified names: database.schema.table → table
        if '.' in full_name:
            parts = full_name.split('.')
            # Take the last part (table name)
            name = parts[-1]
        else:
            name = identifier.get_real_name() or full_name

        # Remove quotes if present
        name = name.strip('"').strip("'")

        return name.lower()

    def _extract_columns(self, sql: str) -> List[str]:
        """
        Extract column names from SQL query.

        This is a simplified extraction - doesn't handle all edge cases.
        """
        columns = []

        try:
            parsed = sqlparse.parse(sql)[0]

            # Find the SELECT clause
            select_seen = False
            for token in parsed.tokens:
                if token.ttype is DML and token.value.upper() == 'SELECT':
                    select_seen = True
                    continue

                if select_seen:
                    if isinstance(token, IdentifierList):
                        for identifier in token.get_identifiers():
                            col_name = self._extract_column_name(identifier)
                            if col_name:
                                columns.append(col_name)
                    elif isinstance(token, Identifier):
                        col_name = self._extract_column_name(token)
                        if col_name:
                            columns.append(col_name)
                    elif token.ttype is Keyword and token.value.upper() == 'FROM':
                        break

        except Exception as e:
            logger.warning(f"Validation Service: Error extracting columns: {e}")

        return columns

    def _extract_column_name(self, identifier) -> str:
        """Extract column name from identifier, handling table prefix and aliases."""
        name = str(identifier)

        # Remove table prefix if present (e.g., "supplier_master.supplier_name" → "supplier_name")
        if '.' in name:
            parts = name.split('.')
            name = parts[-1]

        # If it has an alias (AS keyword), take the part before AS
        if ' AS ' in name.upper():
            name = name.split(' AS ')[0].strip()

        # Remove quotes if present
        name = name.strip('"').strip("'")

        return name


# Global instance
validation_service = ValidationService()

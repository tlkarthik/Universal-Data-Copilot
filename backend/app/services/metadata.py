"""
Metadata Database Service - SQLite
Stores enriched metadata in SQLite database (no Docker/PostgreSQL needed)
"""

import logging
import sqlite3
import json
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class MetadataDBService:
    """Service for storing and retrieving enriched metadata from SQLite database."""

    def __init__(self, db_path: str = None):
        """Initialize database service."""
        if db_path is None:
            db_path = Path(__file__).parent.parent.parent / "metadata.db"

        self.db_path = str(db_path)
        self.conn = None
        self._initialize_db()

    def _get_connection(self):
        """Get database connection."""
        if self.conn is None:
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row  # Return rows as dicts
        return self.conn

    def _initialize_db(self):
        """Create database schema if not exists."""
        conn = self._get_connection()
        cursor = conn.cursor()

        # Create tables
        cursor.executescript("""
        -- Schema tables
        CREATE TABLE IF NOT EXISTS schema_tables (
            table_id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_name VARCHAR(255) NOT NULL UNIQUE,
            table_schema VARCHAR(255) DEFAULT 'PROCUREMENT',
            description TEXT,
            row_count BIGINT,
            business_domain VARCHAR(100),
            tags TEXT,  -- JSON array
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        -- Schema columns
        CREATE TABLE IF NOT EXISTS schema_columns (
            column_id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_id INTEGER NOT NULL,
            column_name VARCHAR(255) NOT NULL,
            ordinal_position INTEGER,
            data_type VARCHAR(100),
            character_maximum_length INTEGER,
            numeric_precision INTEGER,
            numeric_scale INTEGER,
            is_nullable BOOLEAN,
            column_default TEXT,

            -- Auto-enrichment fields
            sample_values TEXT,  -- JSON array
            cardinality BIGINT,
            null_percentage DECIMAL(5,2),

            -- AI-enrichment fields
            description TEXT,
            business_name VARCHAR(255),
            data_domain VARCHAR(100),
            synonyms TEXT,  -- JSON array
            common_queries TEXT,  -- JSON array

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (table_id) REFERENCES schema_tables(table_id) ON DELETE CASCADE,
            UNIQUE(table_id, column_name)
        );

        -- Indexes
        CREATE INDEX IF NOT EXISTS idx_tables_name ON schema_tables(table_name);
        CREATE INDEX IF NOT EXISTS idx_columns_table ON schema_columns(table_id);
        CREATE INDEX IF NOT EXISTS idx_columns_name ON schema_columns(column_name);
        """)

        conn.commit()
        logger.info(f"Database initialized at: {self.db_path}")

    def clear_all_data(self):
        """Clear all metadata (for re-enrichment)."""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM schema_columns")
        cursor.execute("DELETE FROM schema_tables")

        conn.commit()
        logger.info("All metadata cleared from database")

    def store_table(self, table_data: Dict) -> int:
        """
        Store table metadata.

        Returns:
            table_id
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT OR REPLACE INTO schema_tables
            (table_name, table_schema, description, row_count, business_domain, tags, last_updated)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            table_data['table_name'],
            table_data.get('table_schema', 'PROCUREMENT'),
            table_data.get('description', ''),
            table_data.get('row_count', 0),
            table_data.get('business_domain', ''),
            json.dumps(table_data.get('tags', [])),
            datetime.now()
        ))

        conn.commit()

        # Get table_id
        cursor.execute("SELECT table_id FROM schema_tables WHERE table_name = ?", (table_data['table_name'],))
        result = cursor.fetchone()

        return result[0] if result else None

    def store_column(self, table_id: int, column_data: Dict):
        """Store column metadata."""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT OR REPLACE INTO schema_columns
            (table_id, column_name, ordinal_position, data_type,
             character_maximum_length, numeric_precision, numeric_scale,
             is_nullable, column_default,
             sample_values, cardinality, null_percentage,
             description, business_name, data_domain, synonyms, common_queries)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            table_id,
            column_data['column_name'],
            column_data.get('ordinal_position'),
            column_data.get('data_type'),
            column_data.get('character_maximum_length'),
            column_data.get('numeric_precision'),
            column_data.get('numeric_scale'),
            column_data.get('is_nullable', False),
            column_data.get('column_default'),
            json.dumps(column_data.get('sample_values', [])),
            column_data.get('cardinality', 0),
            column_data.get('null_percentage', 0.0),
            column_data.get('description', ''),
            column_data.get('business_name', ''),
            column_data.get('data_domain', ''),
            json.dumps(column_data.get('synonyms', [])),
            json.dumps(column_data.get('common_queries', []))
        ))

        conn.commit()

    def get_all_tables(self) -> Dict[str, Any]:
        """
        Get all tables with their columns.

        Returns:
            Dict with format matching enriched_metadata.json
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        # Get all tables
        cursor.execute("""
            SELECT table_id, table_name, table_schema, description, row_count,
                   business_domain, tags
            FROM schema_tables
            ORDER BY table_name
        """)

        tables = {}
        for row in cursor.fetchall():
            table_id = row['table_id']
            table_name = row['table_name']

            # Get columns for this table
            cursor.execute("""
                SELECT column_name, ordinal_position, data_type,
                       character_maximum_length, numeric_precision, numeric_scale,
                       is_nullable, column_default,
                       sample_values, cardinality, null_percentage,
                       description, business_name, data_domain, synonyms, common_queries
                FROM schema_columns
                WHERE table_id = ?
                ORDER BY ordinal_position
            """, (table_id,))

            columns = []
            for col_row in cursor.fetchall():
                column = {
                    'column_name': col_row['column_name'],
                    'ordinal_position': col_row['ordinal_position'],
                    'data_type': col_row['data_type'],
                    'character_maximum_length': col_row['character_maximum_length'],
                    'numeric_precision': col_row['numeric_precision'],
                    'numeric_scale': col_row['numeric_scale'],
                    'is_nullable': bool(col_row['is_nullable']),
                    'column_default': col_row['column_default'],
                    'sample_values': json.loads(col_row['sample_values'] or '[]'),
                    'cardinality': col_row['cardinality'],
                    'null_percentage': col_row['null_percentage'],
                    'description': col_row['description'],
                    'business_name': col_row['business_name'],
                    'data_domain': col_row['data_domain'],
                    'synonyms': json.loads(col_row['synonyms'] or '[]'),
                    'common_queries': json.loads(col_row['common_queries'] or '[]')
                }
                columns.append(column)

            tables[table_name] = {
                'table_name': table_name,
                'table_schema': row['table_schema'],
                'description': row['description'],
                'row_count': row['row_count'],
                'business_domain': row['business_domain'],
                'tags': json.loads(row['tags'] or '[]'),
                'columns': columns
            }

        return tables

    def get_table_count(self) -> int:
        """Get count of tables in database."""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM schema_tables")
        result = cursor.fetchone()

        return result[0] if result else 0

    def get_column_count(self) -> int:
        """Get count of columns in database."""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM schema_columns")
        result = cursor.fetchone()

        return result[0] if result else 0

    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            self.conn = None


# Global instance
metadata_service = MetadataDBService()

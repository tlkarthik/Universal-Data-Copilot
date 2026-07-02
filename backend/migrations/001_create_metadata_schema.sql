-- Migration: Create metadata schema for enriched table/column metadata
-- Purpose: Store dynamically enriched schema information from Snowflake
-- Date: 2026-07-02

-- Drop existing schema if recreating (development only)
-- DROP SCHEMA IF EXISTS metadata CASCADE;

-- Create metadata schema
CREATE SCHEMA IF NOT EXISTS metadata;

-- Table metadata
CREATE TABLE IF NOT EXISTS metadata.schema_tables (
    table_id SERIAL PRIMARY KEY,
    table_name VARCHAR(255) NOT NULL,
    table_schema VARCHAR(255) NOT NULL DEFAULT 'PROCUREMENT',
    description TEXT,
    row_count BIGINT,
    business_domain VARCHAR(100),
    tags TEXT[],
    sample_query TEXT,
    usage_count INT DEFAULT 0,
    last_updated TIMESTAMP DEFAULT NOW(),
    custom_metadata JSONB,
    UNIQUE(table_schema, table_name)
);

-- Column metadata with full enrichment
CREATE TABLE IF NOT EXISTS metadata.schema_columns (
    column_id SERIAL PRIMARY KEY,
    table_id INT REFERENCES metadata.schema_tables(table_id) ON DELETE CASCADE,
    column_name VARCHAR(255) NOT NULL,
    ordinal_position INT,
    data_type VARCHAR(100),
    character_maximum_length INT,
    numeric_precision INT,
    numeric_scale INT,
    is_nullable BOOLEAN,
    column_default TEXT,

    -- Auto-enrichment fields (from Snowflake statistics)
    sample_values TEXT[],
    cardinality BIGINT,
    null_percentage DECIMAL(5,2),
    value_distribution JSONB,
    min_value TEXT,
    max_value TEXT,
    avg_value DECIMAL,

    -- AI-enrichment fields (from GPT-4o)
    description TEXT,
    business_name VARCHAR(255),
    data_domain VARCHAR(100),
    synonyms TEXT[],
    common_queries TEXT[],
    disambiguation_hint TEXT,
    is_pii BOOLEAN DEFAULT FALSE,

    last_updated TIMESTAMP DEFAULT NOW(),

    UNIQUE(table_id, column_name)
);

-- Relationships (foreign keys)
CREATE TABLE IF NOT EXISTS metadata.schema_relationships (
    relationship_id SERIAL PRIMARY KEY,
    from_table_id INT REFERENCES metadata.schema_tables(table_id) ON DELETE CASCADE,
    from_column VARCHAR(255),
    to_table_id INT REFERENCES metadata.schema_tables(table_id) ON DELETE CASCADE,
    to_column VARCHAR(255),
    relationship_type VARCHAR(50), -- 'foreign_key', 'one_to_many', 'many_to_many'
    confidence DECIMAL(3,2) DEFAULT 1.0,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(from_table_id, from_column, to_table_id, to_column)
);

-- Business glossary (for synonyms and entity mapping)
CREATE TABLE IF NOT EXISTS metadata.business_glossary (
    term_id SERIAL PRIMARY KEY,
    business_term VARCHAR(255) NOT NULL UNIQUE,
    synonyms TEXT[],
    target_table_id INT REFERENCES metadata.schema_tables(table_id) ON DELETE CASCADE,
    target_column VARCHAR(255),
    definition TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Indexes for fast retrieval
CREATE INDEX IF NOT EXISTS idx_tables_domain ON metadata.schema_tables(business_domain);
CREATE INDEX IF NOT EXISTS idx_tables_tags ON metadata.schema_tables USING GIN(tags);
CREATE INDEX IF NOT EXISTS idx_tables_name ON metadata.schema_tables(table_name);
CREATE INDEX IF NOT EXISTS idx_columns_table ON metadata.schema_columns(table_id);
CREATE INDEX IF NOT EXISTS idx_columns_name ON metadata.schema_columns(column_name);
CREATE INDEX IF NOT EXISTS idx_glossary_term ON metadata.business_glossary(business_term);
CREATE INDEX IF NOT EXISTS idx_glossary_synonyms ON metadata.business_glossary USING GIN(synonyms);

-- Comments for documentation
COMMENT ON SCHEMA metadata IS 'Enriched schema metadata for dynamic SQL generation';
COMMENT ON TABLE metadata.schema_tables IS 'Enriched table metadata with business context';
COMMENT ON TABLE metadata.schema_columns IS 'Enriched column metadata with statistics and AI descriptions';
COMMENT ON TABLE metadata.schema_relationships IS 'Foreign key and relationship information';
COMMENT ON TABLE metadata.business_glossary IS 'Business terms and synonyms for entity mapping';

-- Create function to update last_updated timestamp
CREATE OR REPLACE FUNCTION metadata.update_modified_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.last_updated = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Triggers to auto-update timestamps
CREATE TRIGGER update_tables_timestamp
    BEFORE UPDATE ON metadata.schema_tables
    FOR EACH ROW
    EXECUTE FUNCTION metadata.update_modified_column();

CREATE TRIGGER update_columns_timestamp
    BEFORE UPDATE ON metadata.schema_columns
    FOR EACH ROW
    EXECUTE FUNCTION metadata.update_modified_column();

-- Success message
DO $$
BEGIN
    RAISE NOTICE 'Metadata schema created successfully!';
    RAISE NOTICE 'Tables: schema_tables, schema_columns, schema_relationships, business_glossary';
END $$;

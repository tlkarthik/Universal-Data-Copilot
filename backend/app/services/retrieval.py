"""
Schema Retrieval Service
Retrieves relevant tables from enriched metadata based on user intent.
Currently uses keyword matching; can be upgraded to semantic search (FAISS) later.
"""

import logging
from typing import Dict, List, Any, Set
from pathlib import Path
import json
from app.services.metadata import metadata_service

logger = logging.getLogger(__name__)


class SchemaRetrievalService:
    """Service to retrieve relevant schema based on user intent and enriched metadata."""

    def __init__(self):
        """Initialize schema retrieval service."""
        self.enriched_metadata = None
        self._load_enriched_metadata()

    def _load_enriched_metadata(self):
        """Load enriched metadata from database (or fallback to JSON file)."""
        try:
            # Try to load from database first
            tables = metadata_service.get_all_tables()
            if tables:
                self.enriched_metadata = {
                    'database': 'PROCUREMENT_DB',
                    'schema': 'PROCUREMENT',
                    'tables': tables
                }
                logger.info(f"Loaded enriched metadata from DATABASE: {len(tables)} tables")
                return
        except Exception as e:
            logger.warning(f"Failed to load from database: {e}")

        # Fallback: Try to load from enriched_metadata.json
        metadata_file = Path(__file__).parent.parent.parent / "enriched_metadata.json"

        if metadata_file.exists():
            try:
                with open(metadata_file, 'r') as f:
                    self.enriched_metadata = json.load(f)
                logger.info(f"Loaded enriched metadata from JSON FILE: {len(self.enriched_metadata.get('tables', {}))} tables")
            except Exception as e:
                logger.warning(f"Failed to load enriched metadata from file: {e}")
                self.enriched_metadata = None
        else:
            logger.warning(f"No enriched metadata found (database or file)")
            self.enriched_metadata = None

    def reload_metadata(self):
        """Reload enriched metadata from database."""
        self._load_enriched_metadata()

    def retrieve_relevant_schema(
        self,
        question: str,
        intent: Any,
        top_k: int = 10
    ) -> Dict[str, Any]:
        """
        Retrieve top K relevant tables based on intent entities.

        Currently uses keyword matching. Future: upgrade to semantic search with FAISS.

        Args:
            question: User's natural language question
            intent: Extracted intent object with entities, dimensions, etc.
            top_k: Maximum number of tables to return

        Returns:
            {
                "tables": {table_name: table_metadata},
                "confidence": float (0-1),
                "retrieval_method": "keyword",
                "tables_retrieved": [table_names]
            }
        """
        if not self.enriched_metadata:
            # Fallback: return empty
            logger.warning("No enriched metadata available")
            return {
                "tables": {},
                "confidence": 0.0,
                "retrieval_method": "none",
                "tables_retrieved": []
            }

        # Extract search terms from intent
        search_terms = self._extract_search_terms(question, intent)

        # Find matching tables
        scored_tables = self._score_tables(search_terms)

        # Sort by score and take top K
        sorted_tables = sorted(scored_tables.items(), key=lambda x: x[1], reverse=True)
        top_tables = [name for name, score in sorted_tables[:top_k]]

        # Build result
        tables_metadata = {}
        for table_name in top_tables:
            if table_name in self.enriched_metadata['tables']:
                tables_metadata[table_name] = self.enriched_metadata['tables'][table_name]

        # Calculate confidence based on match quality
        confidence = self._calculate_confidence(scored_tables, top_tables)

        return {
            "tables": tables_metadata,
            "confidence": confidence,
            "retrieval_method": "keyword",
            "tables_retrieved": top_tables
        }

    def _extract_search_terms(self, question: str, intent: Any) -> Set[str]:
        """Extract search terms from question and intent."""
        terms = set()

        # Add entities
        if hasattr(intent, 'entities') and intent.entities:
            terms.update([e.lower() for e in intent.entities])

        # Add dimensions
        if hasattr(intent, 'dimensions') and intent.dimensions:
            terms.update([d.lower() for d in intent.dimensions])

        # Add metric
        if hasattr(intent, 'metric') and intent.metric:
            terms.add(intent.metric.lower())

        # Add aggregation
        if hasattr(intent, 'aggregation') and intent.aggregation:
            terms.add(intent.aggregation.lower())

        # Extract key words from question
        question_words = question.lower().split()
        # Filter out common words
        stop_words = {'show', 'list', 'get', 'find', 'by', 'with', 'in', 'the', 'a', 'an', 'of', 'to', 'and', 'or'}
        for word in question_words:
            if word not in stop_words and len(word) > 2:
                terms.add(word)

        return terms

    def _score_tables(self, search_terms: Set[str]) -> Dict[str, float]:
        """Score all tables based on search terms."""
        scores = {}

        for table_name, table_data in self.enriched_metadata['tables'].items():
            score = 0.0

            # Match against table name (high weight)
            table_name_lower = table_name.lower()
            for term in search_terms:
                if term in table_name_lower:
                    score += 10.0

            # Match against table description
            description = table_data.get('description', '').lower()
            for term in search_terms:
                if term in description:
                    score += 5.0

            # Match against column names (medium weight)
            for column in table_data.get('columns', []):
                col_name = column.get('column_name', '').lower()
                for term in search_terms:
                    if term in col_name:
                        score += 3.0

                # Match against business name
                business_name = column.get('business_name', '').lower()
                for term in search_terms:
                    if term in business_name:
                        score += 4.0

                # Match against synonyms
                synonyms = column.get('synonyms', [])
                for syn in synonyms:
                    for term in search_terms:
                        if term in syn.lower():
                            score += 2.0

            scores[table_name] = score

        return scores

    def _calculate_confidence(self, scored_tables: Dict[str, float], selected_tables: List[str]) -> float:
        """Calculate confidence score based on match quality."""
        if not selected_tables:
            return 0.0

        # Get scores of selected tables
        selected_scores = [scored_tables.get(t, 0) for t in selected_tables]

        if not selected_scores or max(selected_scores) == 0:
            return 0.3  # Low confidence if no matches

        avg_score = sum(selected_scores) / len(selected_scores)

        # Normalize to 0-1 range
        # Score >20 = high confidence (0.9)
        # Score 10-20 = medium confidence (0.7)
        # Score 5-10 = low-medium confidence (0.5)
        # Score <5 = low confidence (0.3)

        if avg_score >= 20:
            return 0.9
        elif avg_score >= 10:
            return 0.7
        elif avg_score >= 5:
            return 0.5
        else:
            return 0.3


# Global instance
retrieval_service = SchemaRetrievalService()

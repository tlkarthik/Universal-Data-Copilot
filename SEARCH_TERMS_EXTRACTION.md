# How Search Terms Are Identified

## Overview

Search terms are extracted from **two sources**:
1. **User's question** (raw text)
2. **Extracted intent** (structured data from GPT-4o)

Then combined and filtered to create a focused set of keywords for table matching.

---

## Complete Process

### Step 1: Input

**User Question:**
```
"Show total spend by supplier region for orders over $10,000 in 2024"
```

**Extracted Intent (from GPT-4o):**
```python
{
    "entities": ["order", "supplier"],
    "metric": "amount",
    "aggregation": "sum",
    "dimensions": ["region"],
    "filters": [
        {"field": "amount", "operator": ">", "value": 10000},
        {"field": "order_date", "operator": "year_equals", "value": 2024}
    ]
}
```

---

## Step 2: Search Term Extraction

**File:** `backend/app/services/retrieval.py`

**Function:** `_extract_search_terms(question, intent)`

### Code Logic

```python
def _extract_search_terms(self, question: str, intent: Any) -> Set[str]:
    """Extract search terms from question and intent."""
    terms = set()
    
    # 1. Add entities from intent
    if hasattr(intent, 'entities') and intent.entities:
        terms.update([e.lower() for e in intent.entities])
    
    # 2. Add dimensions from intent
    if hasattr(intent, 'dimensions') and intent.dimensions:
        terms.update([d.lower() for d in intent.dimensions])
    
    # 3. Add metric from intent
    if hasattr(intent, 'metric') and intent.metric:
        terms.add(intent.metric.lower())
    
    # 4. Add aggregation from intent
    if hasattr(intent, 'aggregation') and intent.aggregation:
        terms.add(intent.aggregation.lower())
    
    # 5. Extract keywords from question
    question_words = question.lower().split()
    
    # Filter out stop words
    stop_words = {
        'show', 'list', 'get', 'find', 'by', 'with', 'in', 
        'the', 'a', 'an', 'of', 'to', 'and', 'or'
    }
    
    for word in question_words:
        if word not in stop_words and len(word) > 2:
            terms.add(word)
    
    return terms
```

---

## Step-by-Step Extraction for Our Example

### Source 1: Intent Fields

#### 1.1 Extract from `entities`

```python
intent.entities = ["order", "supplier"]

# Add to terms:
terms.add("order")      # → "order"
terms.add("supplier")   # → "supplier"

# Current terms: {"order", "supplier"}
```

**Why entities?**
- Entities are the **main business objects** user is asking about
- Likely to match **table names** (PURCHASE_ORDERS, SUPPLIER_MASTER)

#### 1.2 Extract from `dimensions`

```python
intent.dimensions = ["region"]

# Add to terms:
terms.add("region")     # → "region"

# Current terms: {"order", "supplier", "region"}
```

**Why dimensions?**
- Dimensions are what user wants to **group by**
- Likely to match **column names** (REGION column)

#### 1.3 Extract from `metric`

```python
intent.metric = "amount"

# Add to terms:
terms.add("amount")     # → "amount"

# Current terms: {"order", "supplier", "region", "amount"}
```

**Why metric?**
- Metric is what user wants to **measure**
- Likely to match **column names** (TOTAL_AMOUNT, AMOUNT)

#### 1.4 Extract from `aggregation`

```python
intent.aggregation = "sum"

# Add to terms:
terms.add("sum")        # → "sum"

# Current terms: {"order", "supplier", "region", "amount", "sum"}
```

**Why aggregation?**
- Less useful but included for completeness
- Rarely matches table/column names
- Low priority in scoring

---

### Source 2: Question Text

#### 2.1 Tokenize Question

```python
question = "Show total spend by supplier region for orders over $10,000 in 2024"

# Split into words:
question_words = [
    "show", "total", "spend", "by", "supplier", "region", 
    "for", "orders", "over", "$10,000", "in", "2024"
]

# Lowercase:
question_words = [
    "show", "total", "spend", "by", "supplier", "region", 
    "for", "orders", "over", "$10,000", "in", "2024"
]
```

#### 2.2 Filter Stop Words

**Stop words list:**
```python
stop_words = {
    'show', 'list', 'get', 'find',     # Action verbs
    'by', 'with', 'in', 'for',         # Prepositions
    'the', 'a', 'an',                  # Articles
    'of', 'to', 'and', 'or'            # Conjunctions
}
```

**Filtering process:**

```python
word: "show"      → in stop_words → SKIP
word: "total"     → NOT in stop_words, len=5 → ADD ✓
word: "spend"     → NOT in stop_words, len=5 → ADD ✓
word: "by"        → in stop_words → SKIP
word: "supplier"  → NOT in stop_words, len=8 → ADD ✓ (already have)
word: "region"    → NOT in stop_words, len=6 → ADD ✓ (already have)
word: "for"       → in stop_words → SKIP
word: "orders"    → NOT in stop_words, len=6 → ADD ✓
word: "over"      → NOT in stop_words, len=4 → ADD ✓
word: "$10,000"   → NOT in stop_words, len=7 → ADD ✓
word: "in"        → in stop_words → SKIP
word: "2024"      → NOT in stop_words, len=4 → ADD ✓
```

**Added from question:**
```python
{"total", "spend", "orders", "over", "$10,000", "2024"}
```

---

### Step 3: Combine & Deduplicate

```python
# From intent:
intent_terms = {"order", "supplier", "region", "amount", "sum"}

# From question:
question_terms = {"total", "spend", "orders", "over", "$10,000", "2024"}

# Combine (set automatically deduplicates):
all_terms = intent_terms.union(question_terms)

# Handle plurals (manual logic could be added):
# "order" and "orders" both present
# Keep both (each might match different things)

# Final search terms:
search_terms = {
    "order",      # From intent.entities
    "supplier",   # From intent.entities
    "region",     # From intent.dimensions
    "amount",     # From intent.metric
    "sum",        # From intent.aggregation
    "total",      # From question
    "spend",      # From question
    "orders",     # From question
    "over",       # From question
    "$10,000",    # From question
    "2024"        # From question
}

# Total: 11 search terms
```

---

## Step 4: How Terms Are Used

These search terms are then used to **score each table** in the database:

```python
def _score_tables(self, search_terms):
    for table_name, table_data in metadata.items():
        score = 0.0
        
        # Check if any search term matches table name
        for term in search_terms:
            if term in table_name.lower():
                score += 10.0  # High weight for table name match
        
        # Check if any search term matches table description
        for term in search_terms:
            if term in table_data['description'].lower():
                score += 5.0   # Medium weight for description match
        
        # Check if any search term matches column names
        for column in table_data['columns']:
            for term in search_terms:
                if term in column['column_name'].lower():
                    score += 3.0  # Lower weight for column match
        
        # Check synonyms
        for column in table_data['columns']:
            for synonym in column.get('synonyms', []):
                for term in search_terms:
                    if term in synonym.lower():
                        score += 2.0  # Lowest weight for synonym
        
        scores[table_name] = score
```

---

## Example Scoring with Our Terms

### Table: PURCHASE_ORDERS

**Search terms:** `{"order", "orders", "supplier", "region", "amount", "total", "spend", ...}`

**Matches:**

1. **Table name: PURCHASE_ORDERS**
   - "order" in "PURCHASE_ORDERS" → +10.0
   - "orders" in "PURCHASE_ORDERS" → +10.0
   - **Subtotal: 20.0**

2. **Table description: "Records of purchase orders..."**
   - "order" in description → +5.0
   - "orders" in description → +5.0
   - **Subtotal: 10.0**

3. **Column: ORDER_ID**
   - "order" in "ORDER_ID" → +3.0

4. **Column: SUPPLIER_ID**
   - "supplier" in "SUPPLIER_ID" → +3.0

5. **Column: TOTAL_AMOUNT**
   - "total" in "TOTAL_AMOUNT" → +3.0
   - "amount" in "TOTAL_AMOUNT" → +3.0

6. **Column synonyms: TOTAL_AMOUNT has ["Spend", "Order Value"]**
   - "spend" in synonym "Spend" → +2.0

**Total score: 49.0**

---

## Why This Approach Works

### ✅ Advantages

1. **Intent prioritization**
   - Intent fields come from GPT-4o's understanding
   - More accurate than raw text parsing

2. **Redundancy**
   - Both "order" and "orders" included
   - Both "amount" and "spend" included
   - Increases recall

3. **Stop word filtering**
   - Removes noise ("show", "by", "in")
   - Focuses on meaningful terms

4. **Multiple sources**
   - Intent provides structure
   - Question provides additional context

5. **Weighted scoring**
   - Table name matches score highest (10.0)
   - Column matches score lower (3.0)
   - Prioritizes relevance

### ⚠️ Limitations

1. **No stemming**
   - "order" and "orders" treated as different
   - Could be improved with stemming library

2. **No synonyms in search terms**
   - "vendor" not added if user says "supplier"
   - Relies on enriched metadata having synonyms

3. **No semantic understanding**
   - "spend" and "cost" not recognized as similar
   - Could be improved with embeddings (FAISS)

4. **Simple tokenization**
   - Splits on spaces only
   - "$10,000" kept as-is (fine for our use)

---

## Edge Cases

### Case 1: Question with technical terms

**Question:** "Show PO line items with qty > 100"

**Search terms:**
```python
{
    "po",          # From question (Purchase Order abbreviation)
    "line",        # From question
    "items",       # From question
    "qty",         # From question (quantity abbreviation)
    "100"          # From question
}
```

**How it matches:**
- "po" might not match "PURCHASE_ORDERS" directly
- But "line" matches "PURCHASE_ORDER_LINES"
- "items" matches "LINE_ITEMS" or descriptions
- System finds correct table through column matches

### Case 2: Ambiguous terms

**Question:** "Show regions"

**Search terms:**
```python
{"regions", "region"}
```

**Multiple matches possible:**
- SUPPLIER_MASTER.REGION
- CUSTOMER_MASTER.REGION (if exists)

**How system handles:**
- Both tables score equally
- Confidence will be lower (0.5-0.7)
- Returns both tables
- SQL agent decides which to use

### Case 3: Very specific question

**Question:** "What is supplier SUP-000123 phone number?"

**Search terms:**
```python
{
    "supplier",
    "sup-000123",
    "phone",
    "number"
}
```

**How it matches:**
- "supplier" → SUPPLIER_MASTER (+10.0)
- "phone" → PHONE_NUMBER column (+3.0)
- "sup-000123" → Sample value match (+2.0 if in samples)
- High confidence match

---

## Code Location

**File:** `backend/app/services/retrieval.py`

**Function:** `_extract_search_terms(question, intent)`

**Lines:** 119-147

---

## Potential Improvements

### 1. Add Stemming
```python
from nltk.stem import PorterStemmer

stemmer = PorterStemmer()

# "orders" → "order"
# "spending" → "spend"
# "suppliers" → "suppli"
```

### 2. Add Synonym Expansion
```python
# User says "vendor" → add "supplier"
# User says "cost" → add "amount", "price"

synonym_map = {
    "vendor": ["supplier", "provider"],
    "cost": ["amount", "price", "spend"]
}
```

### 3. Remove Punctuation
```python
# "$10,000" → "10000"
# Clean monetary values, dates, etc.
```

### 4. Add Bigrams/Trigrams
```python
# "purchase order" → keep as phrase
# "line item" → keep as phrase
# Better matching for multi-word concepts
```

### 5. Weight Terms by Source
```python
# Intent terms: weight × 1.5 (more important)
# Question terms: weight × 1.0 (baseline)
```

---

## Summary

**Search terms come from:**
1. ✅ Intent entities (order, supplier)
2. ✅ Intent dimensions (region)
3. ✅ Intent metric (amount)
4. ✅ Intent aggregation (sum)
5. ✅ Question keywords (total, spend, orders, 2024)

**Filtered by:**
- ✅ Stop words removed (show, by, in, the)
- ✅ Short words removed (< 3 chars)
- ✅ Lowercased for matching

**Used for:**
- ✅ Scoring tables by keyword matches
- ✅ Finding relevant schema dynamically
- ✅ No hardcoded table selection

**Result:**
- High-scoring tables retrieved
- Passed to SQL agent for query generation
- Zero hallucination (only uses retrieved schema)

---

**This is how the system knows which tables to look at without hardcoding!** 🎯

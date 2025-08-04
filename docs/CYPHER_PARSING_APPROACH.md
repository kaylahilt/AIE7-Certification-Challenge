# Cypher Parsing Approach for Real Implementation

## What is Cypher Parsing?

**Cypher parsing** refers to the approach of using sophisticated pattern matching and query construction in Neo4j to handle complex relationship detection and entity resolution, rather than simple string matching.

## Current vs Real Implementation

### Current Approach (Simple Pattern Matching)
```cypher
// Basic pattern matching - what we have now
MATCH (s:Statement)-[:MENTIONS]->(drug:Entity {type: 'DRUG'})
WHERE drug.name CONTAINS 'SRP-9003'
RETURN s.text
```

### Real Implementation (Advanced Cypher Parsing)
```cypher
// Advanced pattern parsing with confidence scoring
MATCH (s:Statement)-[m:MENTIONS]->(drug:Entity)
WHERE drug.type = 'DRUG' 
  AND (
    // Exact match
    drug.primary_name = 'SRP-9003' 
    OR 
    // Alias matching with confidence
    any(alias IN keys(drug.aliases) WHERE alias =~ '.*SRP.?9003.*')
    OR
    // Fuzzy matching with edit distance
    apoc.text.distance(drug.primary_name, 'SRP-9003') <= 2
  )
// Score matches by confidence
WITH s, drug, m,
  CASE 
    WHEN drug.primary_name = 'SRP-9003' THEN 1.0
    WHEN any(alias IN keys(drug.aliases) WHERE alias = 'SRP-9003') THEN drug.aliases['SRP-9003']
    ELSE apoc.text.distance(drug.primary_name, 'SRP-9003') / 10.0
  END as match_confidence
WHERE match_confidence > 0.7
RETURN s.text, drug.primary_name, match_confidence
ORDER BY match_confidence DESC
```

## Key Components of Advanced Cypher Parsing

### 1. Temporal-Aware Entity Resolution
```cypher
// Find entity references that were valid at a specific time
MATCH (s:Statement)-[m:MENTIONS]->(e:Entity)
WHERE s.reference_date >= date('2023-01-01') 
  AND s.reference_date <= date('2023-12-31')
  AND e.valid_from <= s.reference_date 
  AND (e.valid_until IS NULL OR e.valid_until >= s.reference_date)
RETURN e.primary_name, s.text, s.reference_date
```

### 2. Multi-Hop Relationship Discovery
```cypher
// Find drug competition relationships through shared indications
MATCH (drug1:Entity {type: 'DRUG'})-[:TARGETS]->(indication:Entity {type: 'INDICATION'})<-[:TARGETS]-(drug2:Entity {type: 'DRUG'})
WHERE drug1 <> drug2
WITH drug1, drug2, count(indication) as shared_indications
WHERE shared_indications > 0
CREATE (drug1)-[:COMPETES_WITH {strength: shared_indications, discovered_via: 'shared_indications'}]->(drug2)
```

### 3. Confidence-Weighted Pattern Matching
```cypher
// Investment thesis pattern detection with confidence scoring
MATCH (s:Statement)-[:MENTIONS]->(drug:Entity {type: 'DRUG'})
MATCH (s)-[:MENTIONS]->(trial:Entity {type: 'CLINICAL_TRIAL'})
WHERE trial.phase IN ['Phase 2', 'Phase 3']
WITH s, drug, trial,
  // Calculate composite confidence
  (s.confidence + 
   avg([r IN relationships() WHERE type(r) = 'MENTIONS' | r.confidence]) + 
   drug.entity_confidence) / 3.0 as composite_confidence
WHERE composite_confidence > 0.75
RETURN drug.primary_name, trial.primary_name, s.temporal_expression, composite_confidence
ORDER BY composite_confidence DESC
```

### 4. Dynamic Schema Evolution
```cypher
// Detect and create new relationship types based on statement patterns
MATCH (s:Statement)
WHERE s.text =~ '.*\\b(competes with|competitive to|rival)\\b.*'
WITH s, extract(entity IN split(s.text, ' ') WHERE entity IN ['SRP-9003', 'Elevidys']) as entities
WHERE size(entities) >= 2
MATCH (e1:Entity {primary_name: entities[0]})
MATCH (e2:Entity {primary_name: entities[1]})
MERGE (e1)-[:COMPETITIVE_RELATIONSHIP {
  discovered_from: s.statement_id,
  confidence: s.confidence,
  temporal_context: s.temporal_expression
}]->(e2)
```

## Advanced Use Cases

### Investment Research Queries

#### 1. Timeline Evolution Analysis
```cypher
// Track how drug development narratives evolved over time
MATCH (drug:Entity {type: 'DRUG'})<-[:MENTIONS]-(s:Statement)
WHERE drug.primary_name = 'SRP-9003'
WITH drug, s, s.reference_date as stmt_date
ORDER BY stmt_date
WITH drug, collect({
  date: stmt_date,
  narrative: s.text,
  confidence: s.confidence,
  temporal_expression: s.temporal_expression
}) as timeline
UNWIND range(0, size(timeline)-2) as i
WITH timeline[i] as current, timeline[i+1] as next
WHERE apoc.text.distance(current.narrative, next.narrative) > 0.3
RETURN current.date, next.date, 
       current.narrative as before,
       next.narrative as after,
       duration.between(current.date, next.date).days as days_between
```

#### 2. Risk Signal Detection
```cypher
// Detect emerging safety signals across drug classes
MATCH (drug:Entity {type: 'DRUG'})-[:HAS_MECHANISM]->(moa:Entity)
MATCH (drug)<-[:MENTIONS]-(s:Statement)-[:MENTIONS]->(ae:Entity {type: 'ADVERSE_EVENT'})
WHERE s.reference_date >= date('2024-01-01')
WITH moa, ae, count(DISTINCT drug) as drug_count, count(DISTINCT s) as mention_count
WHERE drug_count >= 2 AND mention_count >= 3
RETURN moa.primary_name, ae.primary_name, drug_count, mention_count,
       (mention_count * 1.0 / drug_count) as signal_strength
ORDER BY signal_strength DESC
```

### 3. Competitive Intelligence
```cypher
// Map competitive landscape with confidence scoring
MATCH (company:Entity {type: 'COMPANY'})-[:DEVELOPS]->(drug:Entity {type: 'DRUG'})
MATCH (drug)-[:TARGETS]->(indication:Entity {type: 'INDICATION'})
WITH indication, collect({
  company: company.primary_name,
  drug: drug.primary_name,
  development_stage: drug.development_stage
}) as competitors
WHERE size(competitors) > 1
UNWIND competitors as comp1
UNWIND competitors as comp2
WHERE comp1.company <> comp2.company
RETURN indication.primary_name as market,
       comp1.company, comp1.drug, comp1.development_stage,
       comp2.company, comp2.drug, comp2.development_stage
```

## Implementation Architecture

### 1. Query Builder Pattern
```python
class CypherQueryBuilder:
    def __init__(self, neo4j_driver):
        self.driver = neo4j_driver
        
    def build_entity_resolution_query(self, entity_name: str, confidence_threshold: float = 0.7):
        return f"""
        MATCH (e:Entity)
        WHERE e.primary_name = $entity_name
           OR any(alias IN keys(e.aliases) WHERE alias = $entity_name)
           OR apoc.text.jaroWinkler(e.primary_name, $entity_name) > $threshold
        WITH e, 
          CASE 
            WHEN e.primary_name = $entity_name THEN 1.0
            WHEN $entity_name IN keys(e.aliases) THEN e.aliases[$entity_name]
            ELSE apoc.text.jaroWinkler(e.primary_name, $entity_name)
          END as match_score
        WHERE match_score > $threshold
        RETURN e, match_score
        ORDER BY match_score DESC
        """
        
    def build_temporal_query(self, start_date: str, end_date: str):
        return """
        MATCH (s:Statement)-[r:MENTIONS]->(e:Entity)
        WHERE s.reference_date >= date($start_date) 
          AND s.reference_date <= date($end_date)
        RETURN s, e, r, s.reference_date
        ORDER BY s.reference_date
        """
```

### 2. Pattern Detection Engine
```python
class PatternDetectionEngine:
    def __init__(self, neo4j_driver):
        self.driver = neo4j_driver
        
    def detect_competitive_relationships(self):
        query = """
        // Find drugs targeting same indication
        MATCH (d1:Entity {type: 'DRUG'})-[:TARGETS]->(ind:Entity)<-[:TARGETS]-(d2:Entity {type: 'DRUG'})
        WHERE d1 <> d2
        
        // Check if already connected
        WHERE NOT (d1)-[:COMPETES_WITH]-(d2)
        
        // Create relationship with evidence
        WITH d1, d2, collect(ind.primary_name) as shared_indications
        CREATE (d1)-[:COMPETES_WITH {
          evidence: shared_indications,
          confidence: 0.8,
          discovered_by: 'pattern_detection',
          created_at: datetime()
        }]->(d2)
        
        RETURN d1.primary_name, d2.primary_name, shared_indications
        """
        
        with self.driver.session() as session:
            return session.run(query).data()
```

## Benefits of Advanced Cypher Parsing

1. **Dynamic Relationship Discovery**: Automatically finds implicit relationships
2. **Confidence-Weighted Results**: Prioritizes high-confidence matches
3. **Temporal Awareness**: Resolves entities based on when they were referenced
4. **Fuzzy Matching**: Handles variations in entity names
5. **Pattern Recognition**: Discovers investment themes and competitive dynamics
6. **Schema Evolution**: Adapts to new relationship types as they emerge

## Real-World Application

In the SRPT example, advanced Cypher parsing would:

1. **Automatically detect** that "SRP-9003" and "bidridistrogene xeboparvovec" refer to the same entity
2. **Identify competitive relationships** between LGMD treatments based on shared patient populations
3. **Track narrative evolution** from early development through commercialization
4. **Surface risk signals** by connecting liver injury events across AAV therapies
5. **Map regulatory interactions** by parsing FDA communication patterns

This approach transforms static pattern matching into intelligent, confidence-scored relationship discovery that adapts as new information emerges.
# Prodigy Web UI Guide for Human-in-the-Loop Annotation

## Overview

Prodigy is a **web-based annotation tool** that launches a local server with an interactive UI for human annotation. When you run the bash commands, Prodigy starts a web server that you access through your browser to perform the actual annotation work.

## How Prodigy Works

### 1. **Command-Line Interface (CLI)**
The bash commands you run are **recipes** that:
- Connect to the HITL database (`data/hitl_queue.db`) 
- Load tasks that need human annotation
- Start a local web server (usually on `http://localhost:8080`)
- Serve the annotation interface in your browser

### 2. **Web-Based UI**
Once the command is running, you:
- Open your browser to the provided URL
- See an interactive annotation interface
- Make decisions by clicking buttons, selecting options, or typing
- Submit annotations that get saved back to the database

## Step-by-Step Prodigy Workflow

### Prerequisites
```bash
# 1. Ensure Prodigy is installed
uv run python scripts/setup_prodigy.py

# 2. Start the API server (if not already running)
uv run python scripts/run_api.py

# 3. Process a document to generate HITL tasks
curl -X POST "http://localhost:8000/process-srpt-document"
```

### Annotation Task 1: Statement Validation

**Command:**
```bash
prodigy validate-statements financial_statements -F src/annotation/prodigy_recipes.py
```

**What happens:**
1. 🖥️  **Terminal**: Shows "✨ Starting the web server on port 8080..."
2. 🌐 **Browser**: Open `http://localhost:8080` 
3. 📋 **UI**: You see individual statements with options:
   - **✅ Accept**: Statement boundary is correct
   - **❌ Reject**: Statement boundary is wrong  
   - **✏️ Edit**: Modify the statement text
   - **💬 Comment**: Add notes about quality issues

**Example UI Screen:**
```
┌─────────────────────────────────────────────────────────────┐
│ STATEMENT VALIDATION                                        │
├─────────────────────────────────────────────────────────────┤
│ Document: SRPT - Transcript - Special Call - 2025Q1        │
│ Statement 1 of 10                                          │
├─────────────────────────────────────────────────────────────┤
│ "We understand that there's been some questions regarding   │
│ a fatal serious adverse event in a trial for SRP-9004..."  │
├─────────────────────────────────────────────────────────────┤
│ Speaker: Douglas Ingram                                     │
│ Confidence: 0.85                                           │
├─────────────────────────────────────────────────────────────┤
│ [✅ Accept] [❌ Reject] [✏️ Edit] [💬 Comment]                │
└─────────────────────────────────────────────────────────────┘
```

### Annotation Task 2: Entity Classification

**Command:**
```bash
prodigy classify-entities financial_entities -F src/annotation/prodigy_recipes.py
```

**What happens:**
1. 🖥️  **Terminal**: Starts web server
2. 🌐 **Browser**: Open `http://localhost:8080`
3. 🏷️  **UI**: You see entities with classification options:
   - **Entity Name**: `SRP-9004`
   - **Context**: Sentence where entity appears
   - **Suggested Type**: `UNKNOWN` (needs classification)
   - **Options**: Choose from `drug_asset`, `person`, `org_company`, etc.

**Example UI Screen:**
```
┌─────────────────────────────────────────────────────────────┐
│ ENTITY CLASSIFICATION                                       │
├─────────────────────────────────────────────────────────────┤
│ Entity: "SRP-9004"                                         │
│ Predicted: UNKNOWN                                         │
├─────────────────────────────────────────────────────────────┤
│ Context: "...questions regarding a fatal serious adverse    │
│ event in a trial for SRP-9004 for LGMD type 2D..."        │
├─────────────────────────────────────────────────────────────┤
│ Choose Entity Type:                                         │
│ ⚪ drug_asset     ⚪ person        ⚪ org_company            │
│ ⚪ disease        ⚪ org_regulator ⚪ study                  │
│ ⚪ mfg_process    ⚪ location      ⚪ other                  │
├─────────────────────────────────────────────────────────────┤
│ [Submit] [Skip] [Flag for Review]                          │
└─────────────────────────────────────────────────────────────┘
```

### Annotation Task 3: Queue Review

**Command:**
```bash
prodigy review-hitl hitl_review -F src/annotation/prodigy_recipes.py
```

**What happens:**
1. 🖥️  **Terminal**: Starts web server
2. 🌐 **Browser**: Dashboard showing:
   - Total pending tasks
   - Completed annotations
   - Progress statistics
   - Batch operations

## Real-World Example with SRPT Document

Based on our test run, here's what you'd actually see:

### Current Queue Status
- **1 Statement Task**: Document with 10 statements to validate
- **11 Entity Tasks**: Entities like `SRP-9004`, `ELEVIDYS`, `FDA` to classify

### Sample Statement to Validate
```
Text: "We understand that there's been some questions regarding 
       a fatal serious adverse event in a trial for SRP-9004..."
Speaker: Douglas Ingram
Confidence: 0.85
Action Needed: Confirm this is a complete, meaningful statement
```

### Sample Entities to Classify
1. **`SRP-9004`** → Should be `drug_asset`
2. **`ELEVIDYS`** → Should be `drug_asset` 
3. **`FDA`** → Should be `org_regulator`
4. **`LGMD type 2D`** → Should be `disease`

## Prodigy UI Features

### Navigation Controls
- **Progress Bar**: Shows how many tasks completed/remaining
- **Skip Button**: Move to next task without annotating
- **Back Button**: Return to previous task if available
- **Save & Exit**: Stop session and save progress

### Keyboard Shortcuts
- **Enter**: Submit current annotation
- **Space**: Accept/next
- **Escape**: Skip current task
- **Arrow Keys**: Navigate between options

### Quality Controls
- **Confidence Scoring**: Rate your certainty about annotations
- **Comments**: Add notes about difficult cases
- **Flag for Review**: Mark problematic items for secondary review
- **Undo**: Reverse recent annotations

## Data Flow

```
1. Document Processing → HITL Queue Database
                          ↓
2. Prodigy Recipe Loads → Tasks from Database  
                          ↓
3. Web UI Displays     → Human Makes Decisions
                          ↓
4. Annotations Saved   → Back to Database
                          ↓
5. Validated Data      → Ready for Graph Storage
```

## Monitoring Progress

### Check Queue Status
```bash
curl http://localhost:8000/hitl-queue-status | jq .
```

### View Database Directly
```bash
sqlite3 data/hitl_queue.db "SELECT COUNT(*) FROM statement_validation WHERE status='pending';"
sqlite3 data/hitl_queue.db "SELECT COUNT(*) FROM entity_classification WHERE status='pending';"
```

## Tips for Effective Annotation

### Statement Validation
- **Complete Thoughts**: Ensure statements express complete ideas
- **Speaker Attribution**: Verify the speaker is correctly identified
- **Boundary Issues**: Look for run-on sentences or fragments
- **Context Matters**: Consider if statement makes sense in document context

### Entity Classification
- **Use Context**: The surrounding text helps determine entity type
- **Be Consistent**: Use the same type for similar entities
- **When Unsure**: Use "Flag for Review" rather than guessing
- **Entity Evolution**: Companies/drugs may change over time

## Advanced Features

### Batch Operations
- Process multiple similar items at once
- Apply same classification to entity variants
- Bulk accept/reject based on patterns

### Custom Patterns
- Create annotation guidelines for your specific domain
- Save commonly used classifications as templates
- Export annotations for training new models

### Integration with ML Pipeline
- Annotations feed back into the ML training loop
- Improve model accuracy over time
- Reduce manual annotation burden as system learns

## Troubleshooting

### Web Interface Not Loading
```bash
# Check if Prodigy is running
ps aux | grep prodigy

# Check port availability  
lsof -i :8080

# Restart with different port
prodigy validate-statements financial_statements -F src/annotation/prodigy_recipes.py --port 8081
```

### No Tasks Available
```bash
# Check database has tasks
sqlite3 data/hitl_queue.db "SELECT COUNT(*) FROM statement_validation WHERE status='pending';"

# Process more documents to generate tasks
curl -X POST "http://localhost:8000/process-srpt-document"
```

### Performance Issues
- **Large Batches**: Process documents in smaller chunks
- **Browser Cache**: Clear browser cache if UI seems stale
- **Database Size**: Archive completed tasks periodically

## Next Steps After Annotation

Once human annotation is complete:

1. **Export Results**: Extract validated data from HITL database
2. **Train Models**: Use annotations to improve ML accuracy  
3. **Update Entity KB**: Add new entities to knowledge base
4. **Graph Storage**: Store validated statements in Neo4j
5. **Analytics**: Generate reports on document insights

The Prodigy web interface makes the annotation process intuitive and efficient, turning raw LLM extractions into high-quality, human-validated structured data! 🚀
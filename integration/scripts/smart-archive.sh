#!/bin/bash

# Intelligent Archive Creation with Reflection Integration
# Automatically creates structured archives using historical patterns and reflection templates

set -e

if [ $# -lt 2 ]; then
    echo "Usage: $0 <task-id> <task-title> [context]"
    echo ""
    echo "Examples:"
    echo "  $0 125 'Enhanced Security Features' Backend"
    echo "  $0 70 'Design System Foundations' Frontend"
    exit 1
fi

TASK_ID="$1"
TASK_TITLE="$2" 
CONTEXT="${3:-Backend}"

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../" && pwd)"
MEMORY_BANK="$PROJECT_ROOT/.taskmaster/memory-bank"
ARCHIVE_FILE="$MEMORY_BANK/archive/archive-$TASK_ID.md"
REFLECTION_FILE="$MEMORY_BANK/reflection/reflection-$TASK_ID.md"

echo "🧠 === Intelligent Archive Creation for Task $TASK_ID === 🧠"
echo "Title: $TASK_TITLE"
echo "Context: $CONTEXT"
echo "Date: $(date '+%Y-%m-%d %H:%M:%S')"
echo ""

# Function to analyze similar tasks for template generation
analyze_similar_tasks() {
    local keywords="$1"
    local context="$2"
    
    echo "🔍 Analyzing similar tasks for pattern extraction..."
    
    # Search for similar archives based on keywords and context
    SIMILAR_ARCHIVES=()
    while IFS= read -r -d '' file; do
        SIMILAR_ARCHIVES+=("$file")
    done < <(find "$MEMORY_BANK/archive" -name "*.md" -print0 | xargs -0 grep -l -i "$keywords" | head -3)
    
    echo "Found ${#SIMILAR_ARCHIVES[@]} similar archives for pattern analysis"
    
    # Extract common patterns
    COMMON_PATTERNS=()
    if [ ${#SIMILAR_ARCHIVES[@]} -gt 0 ]; then
        echo "Similar implementations:"
        for archive in "${SIMILAR_ARCHIVES[@]}"; do
            task_name=$(basename "$archive" .md | sed 's/archive-//')
            title=$(grep -m1 "^# " "$archive" 2>/dev/null | sed 's/^# //' || echo "No title")
            echo "  📁 $task_name: $title"
            
            # Extract key achievements pattern
            if grep -q "## Key Achievements" "$archive" 2>/dev/null; then
                COMMON_PATTERNS+=("Key Achievements")
            fi
            
            # Extract technical decisions pattern
            if grep -q "## Technical Decisions" "$archive" 2>/dev/null; then
                COMMON_PATTERNS+=("Technical Decisions")
            fi
            
            # Extract challenges pattern
            if grep -q "## Challenges" "$archive" 2>/dev/null; then
                COMMON_PATTERNS+=("Challenges")
            fi
        done
        echo ""
    fi
}

# Function to generate intelligent archive template
generate_archive_template() {
    local task_id="$1"
    local task_title="$2"
    local context="$3"
    
    echo "📝 Generating intelligent archive template..."
    
    cat > "$ARCHIVE_FILE" << EOF
# Archive: Task $task_id - $task_title

## Status
- **Task ID**: $task_id
- **Title**: $task_title
- **Status**: Completed
- **Context**: $context
- **Date**: $(date '+%Y-%m-%d')
- **Archive Created**: $(date '+%Y-%m-%d %H:%M:%S')

## Implementation Overview
[TODO: Provide high-level summary of what was implemented]

## Key Achievements
[TODO: List major accomplishments and deliverables]
- ✅ [Achievement 1]
- ✅ [Achievement 2]
- ✅ [Achievement 3]

## Technical Decisions
[TODO: Document important technical choices made]

### Architecture
- **Pattern Used**: [e.g., Hexagonal Architecture, Repository Pattern]
- **Key Components**: [List main components created/modified]
- **Integration Points**: [How this integrates with existing system]

### Technology Choices
- **Languages/Frameworks**: [What was used and why]
- **Libraries/Dependencies**: [New dependencies added]
- **Tools**: [Development/testing tools used]

## Implementation Details

### Files Changed
[TODO: List key files that were created or significantly modified]
\`\`\`
backend/app/[relevant files]
frontend/src/[relevant files]
tests/[test files]
docs/[documentation]
\`\`\`

### Database Changes
[TODO: If applicable, document schema changes, migrations, etc.]

### API Changes  
[TODO: If applicable, document new endpoints, changes to existing ones]

## Testing Strategy
[TODO: Document how this was tested]
- **Unit Tests**: [Coverage and key test scenarios]
- **Integration Tests**: [End-to-end test scenarios]
- **Manual Testing**: [Manual validation performed]

## Security Considerations
[TODO: Document security aspects]
- **Authentication/Authorization**: [How security was handled]
- **Data Protection**: [Data handling and protection measures]
- **Vulnerabilities Addressed**: [Security issues resolved]

## Performance Impact
[TODO: Document performance implications]
- **Performance Improvements**: [If any performance gains]
- **Resource Usage**: [Memory, CPU, database impact]
- **Scalability**: [How this affects system scalability]

## Challenges & Solutions
[TODO: Document problems encountered and how they were solved]

### Challenge 1: [Challenge Name]
- **Problem**: [Description of the problem]
- **Solution**: [How it was resolved]
- **Lesson**: [What was learned]

### Challenge 2: [Challenge Name]
- **Problem**: [Description of the problem]
- **Solution**: [How it was resolved]
- **Lesson**: [What was learned]

## Cross-References
- **Task Master**: .taskmaster/tasks/task-$task_id.json
- **GTD**: .taskmaster/gtd/next-actions.md
- **Related Archives**: [List related archive files]
- **Related Reflections**: [List related reflection files]

## Dependencies & Impact
- **Tasks This Depends On**: [List prerequisite tasks]
- **Tasks That Depend On This**: [List tasks that build on this work]
- **System Components Affected**: [List affected system parts]

## Future Considerations
[TODO: Document future improvements, refactoring needs, or follow-up tasks]
- **Technical Debt**: [Any shortcuts taken that need future attention]
- **Potential Improvements**: [Ideas for enhancement]
- **Follow-up Tasks**: [Suggested next steps]

## Lessons Learned
[TODO: Key insights from this implementation - link to reflection document]
- See detailed reflection: [\`reflection-$task_id.md\`](.taskmaster/memory-bank/reflection/reflection-$task_id.md)

## Metrics & Impact
- **Test Coverage**: [Coverage percentage and impact]
- **Code Quality**: [Linting, complexity metrics]
- **Performance Metrics**: [If applicable, performance measurements]

---

_Archive created: $(date '+%Y-%m-%d %H:%M:%S')_  
_Integration: Task Master ↔ GTD ↔ Memory-Bank_  
_Context: $context Development_

<!-- Template auto-generated by smart-archive.sh based on historical patterns -->
EOF

    echo "✅ Archive template created: $ARCHIVE_FILE"
}

# Function to create reflection template that works with .claude/commands/reflect.md
create_reflection_template() {
    local task_id="$1"
    local task_title="$2"
    
    echo "💭 Creating reflection template..."
    
    cat > "$REFLECTION_FILE" << EOF
# Reflection: Task $task_id - $task_title

> **Date**: $(date '+%Y-%m-%d')  
> **Task**: $task_title  
> **Context**: Implementation and lessons learned  

## Successes
[TODO: Use .claude/commands/reflect.md to populate this section]
- [What went well and why, to reinforce best practices]

## Challenges  
[TODO: Use .claude/commands/reflect.md to populate this section]
- [Specific difficulties encountered, with enough context to recognize and resolve them faster in the future]

## Lessons Learned
[TODO: Use .claude/commands/reflect.md to populate this section]  
- [Insights or principles discovered during the task that could inform future work]

## Process or Technical Improvements
[TODO: Use .claude/commands/reflect.md to populate this section]
- [Concrete ways to improve the implementation itself, and also improvements or refactors to related features, modules, or processes]

---

## Meta-Analysis

### Historical Context
- **Related Tasks**: [List related completed tasks]
- **Pattern Reuse**: [What patterns from previous tasks were leveraged]  
- **Novel Solutions**: [What was new or innovative in this implementation]

### Impact Assessment
- **Immediate Impact**: [What this enables right now]
- **Long-term Impact**: [How this affects future development]
- **Technical Debt**: [Any shortcuts or compromises made]

### Integration Success  
- **Task Master Integration**: [How well this worked with task planning]
- **GTD Workflow**: [How this fit into daily execution]
- **Memory-Bank Value**: [What this adds to institutional knowledge]

---

_Reflection created: $(date '+%Y-%m-%d %H:%M:%S')_  
_Use: @.claude/commands/reflect.md to complete the main sections_  
_Archive: [archive-$task_id.md](.taskmaster/memory-bank/archive/archive-$task_id.md)_
EOF

    echo "✅ Reflection template created: $REFLECTION_FILE"
}

# Function to update progress tracking
update_progress_tracking() {
    local task_id="$1"
    local task_title="$2"
    local context="$3"
    
    echo "📊 Updating progress tracking..."
    
    # Update progress.md
    if [ -f "$MEMORY_BANK/progress.md" ]; then
        # Create backup
        cp "$MEMORY_BANK/progress.md" "$MEMORY_BANK/progress.md.bak"
        
        # Add to recent completions
        sed -i.tmp "/^### ✅ \*\*Recently Completed\*\*/a\\
\\
#### **Task $task_id: $task_title ($(date '+%Y-%m-%d'))**\\
- **Status**: ✅ COMPLETED & ARCHIVED (Auto-generated templates)\\
- **Context**: $context Development\\
- **Archive**: [.taskmaster/memory-bank/archive/archive-$task_id.md](.taskmaster/memory-bank/archive/archive-$task_id.md)\\
- **Reflection**: [.taskmaster/memory-bank/reflection/reflection-$task_id.md](.taskmaster/memory-bank/reflection/reflection-$task_id.md)\\
- **Template Status**: 🔄 **Ready for completion with @.claude/commands/reflect.md**\\
- **Assessment**: [TODO: Complete after reflection]" "$MEMORY_BANK/progress.md"
        rm -f "$MEMORY_BANK/progress.md.tmp"
        
        echo "✅ Updated progress.md"
    fi
    
    # Update activeContext.md
    if [ -f "$MEMORY_BANK/activeContext.md" ]; then
        # Create backup
        cp "$MEMORY_BANK/activeContext.md" "$MEMORY_BANK/activeContext.md.bak"
        
        # Update current task section
        sed -i.tmp "s/^- \*\*Current Task\*\*:.*/- **Current Task**: Task $task_id - $task_title (ARCHIVED - $(date '+%Y-%m-%d'))/" "$MEMORY_BANK/activeContext.md"
        rm -f "$MEMORY_BANK/activeContext.md.tmp"
        
        echo "✅ Updated activeContext.md"
    fi
}

# Main execution
echo "🚀 Starting intelligent archive creation process..."

# Extract keywords for pattern analysis
KEYWORDS=$(echo "$TASK_TITLE" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9 ]//g')
echo "Keywords for analysis: $KEYWORDS"

# Analyze similar tasks
analyze_similar_tasks "$KEYWORDS" "$CONTEXT"

# Generate templates
generate_archive_template "$TASK_ID" "$TASK_TITLE" "$CONTEXT"
create_reflection_template "$TASK_ID" "$TASK_TITLE"

# Update tracking
update_progress_tracking "$TASK_ID" "$TASK_TITLE" "$CONTEXT"

echo ""
echo "📋 NEXT STEPS"
echo "============="
echo "1. 📝 **Complete Archive Details**:"
echo "   Edit: .taskmaster/memory-bank/archive/archive-$TASK_ID.md"
echo "   Fill in all [TODO] sections with implementation details"
echo ""
echo "2. 💭 **Generate Structured Reflection**:"
echo "   Use: @.claude/commands/reflect.md"
echo "   This will populate the reflection template with structured insights"
echo ""
echo "3. 🔗 **Update Cross-References**:"
echo "   Add links to related archives and update dependency chains"
echo ""
echo "4. 📊 **Complete Assessment**:"
echo "   Add final assessment to progress.md after reflection"
echo ""

echo "✅ Intelligent archive creation completed!"
echo "📁 Archive: .taskmaster/memory-bank/archive/archive-$TASK_ID.md"
echo "💭 Reflection: .taskmaster/memory-bank/reflection/reflection-$TASK_ID.md"
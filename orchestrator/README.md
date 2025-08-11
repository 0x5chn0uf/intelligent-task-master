# Rule-Driven TaskMaster Orchestrator

This orchestrator fundamentally operates as a **phase-based state machine** where isolation rules determine execution behavior, Memory Bank integration, and Claude Code handoffs.

## 🎯 Core Architecture

### Phase-Based Execution (Not Step-Based)
The orchestrator operates through **isolation rule phases** that map directly to Cursor modes:
- **VAN** (Initialization) → Memory Bank setup with rule customizations
- **PLAN** → Sara memory search with complexity-appropriate depth  
- **CREATIVE** → Design decisions for flagged aspects (Level 3+ only)
- **IMPLEMENT** → Serena navigation with level-specific approach
- **REFLECT** → Analysis depth based on complexity level
- **ARCHIVE** → Documentation strategy based on complexity level

### Memory Bank as Primary State
The Memory Bank files **ARE** the orchestration state (not separate logs):
- `memory-bank/tasks.md`: Phase progression tracking and rule customizations applied
- `memory-bank/activeContext.md`: Current phase context and **Claude Code integration instructions**
- `memory-bank/progress.md`: Phase milestones and verification evidence
- `memory-bank/creative-*.md`: Design decisions created during CREATIVE phase

### Continuous Complexity Assessment
Dynamic complexity adaptation during execution based on Level 3 workflow rules:
- Monitors complexity during PLAN and IMPLEMENT phases
- Automatically escalates/de-escalates complexity levels
- Reconfigures remaining phases based on new assessment
- Preserves completed work during transitions

## 🔧 Rule-Driven Behavior

### Complexity Level Integration

**Level 1 (Quick Fix):**
```
VAN → PLAN (focused) → IMPLEMENT (single component) → REFLECT (standard) → ARCHIVE (basic)
Claude Code: Direct Serena navigation, minimal testing
Duration: ~30 seconds total
```

**Level 3 (Intermediate Feature):**
```  
VAN → PLAN (comprehensive) → CREATIVE (required) → IMPLEMENT (multi-component) → REFLECT (in-depth) → ARCHIVE (feature package)
Claude Code: Sara memory search + creative design + extensive Serena work
Duration: ~2-3 minutes total
```

**Level 4 (Complex System):**
```
Full phase sequence with architectural complexity
Claude Code: System-wide analysis + multiple creative aspects + comprehensive implementation
Duration: ~5+ minutes total
```

### Dynamic Phase Sequencing
```python
# Phase sequence dynamically determined by complexity level
phases = [OrchestrationPhase.VAN, OrchestrationPhase.PLAN]

# Add CREATIVE phase for Level 3+  
if current_complexity >= 3:
    phases.append(OrchestrationPhase.CREATIVE)

phases.extend([OrchestrationPhase.IMPLEMENT, OrchestrationPhase.REFLECT, OrchestrationPhase.ARCHIVE])
```

## 🤖 Claude Code Integration

### Context-Driven Integration
Each phase sets **specific Claude Code instructions** in `activeContext.md`:

**PLAN Phase Context:**
```
MCP Tools Priority: Sara memory search for pattern discovery
Analysis Depth: Comprehensive requirement analysis and component mapping  
Creative Flagging: Identify aspects requiring CREATIVE phase exploration
Output: Complete plan in tasks.md with component analysis and creative flags
```

**IMPLEMENT Phase Context:**
```
MCP Tools Priority: Serena code navigation, implementation tools based by complexity level
Implementation Style: Level-specific approach (focused vs comprehensive)
Testing Requirements: Isolation-rule-driven testing depth
Output: Code changes with git commits, update progress.md with milestones
```

### Level-Specific Tool Selection
- **Level 1-2**: Serena + TaskMaster (focused implementation)
- **Level 3+**: Sara + Serena + TaskMaster (comprehensive with creative design)
- **Level 4**: Full tool suite with architectural analysis

## 🚀 Usage

### Demo Mode (Complexity Analysis)
```bash
# Level 1: Quick Fix
python orchestrate.py --demo-task "Fix broken login button"

# Level 2: Simple Enhancement  
python orchestrate.py --demo-task "Add user preferences page"

# Level 3: Intermediate Feature
python orchestrate.py --demo-task "Implement DeFi timeline API"

# Level 4: Complex System
python orchestrate.py --demo-task "Redesign system architecture"
```

### Real Task Orchestration
```bash
# Execute with automatic rule application
python orchestrate.py --task-id 61
```

## 📊 Integration Complete

✅ **Phase-based state machine** replacing step-based orchestration  
✅ **Memory Bank files** as primary state persistence mechanism  
✅ **Dynamic complexity assessment** with escalation/de-escalation  
✅ **Rule-driven Claude Code integration** with context instructions  
✅ **Isolation rules decision tree** for complexity determination  
✅ **Level-specific workflow customization** (creative, testing, archiving)  
✅ **Continuous complexity monitoring** during execution  
✅ **Obsolete architecture cleanup** completed  

## 🎯 Key Achievement

The orchestrator now operates as a **rule-executing engine** where isolation rules fundamentally determine:

1. **Execution strategy** based on task complexity analysis
2. **Phase transitions** and requirements  
3. **Claude Code tool selection** and integration depth
4. **Verification requirements** and completion criteria
5. **Adaptive behavior** when complexity changes during execution

This transforms the orchestrator from "workflow automation" to "intelligent coordination" that thinks and adapts based on isolation rules.

## 📁 Complete Architecture

```
.taskmaster/orchestrator/
├── orchestrate.py                          # Enhanced CLI with dual approaches
├── core/
│   ├── enhanced_orchestrator.py           # 🎯 DEFAULT: Concrete steps + rule customization
│   ├── rule_driven_orchestrator.py        # Pure phase-based state machine  
│   ├── workflow_step.py                   # Concrete step implementations
│   └── isolation_rules_integration.py     # Rules loader & complexity analyzer
└── README.md                              # Complete documentation
```

## 🎯 Dual Approach Available

### Enhanced Orchestrator (DEFAULT)
**Best of both worlds:** Concrete workflow steps with intelligent rule customization
- **Memory Search Step** (Sara integration) 
- **Code Navigation Step** (Serena integration)
- **Implementation Steps** (Backend/Frontend)
- **Testing & Validation Steps**
- **Rule-driven customization** based on complexity level
- **Memory Bank integration** for state persistence

### Pure Rule-Driven Orchestrator
**Phase-based state machine:** VAN → PLAN → CREATIVE → IMPLEMENT → REFLECT → ARCHIVE
- Directly maps to isolation rules phases
- Memory Bank as primary state mechanism
- Dynamic complexity adaptation during execution

## 🚀 Usage Options

```bash
# Default: Enhanced orchestration (concrete steps + rules)
python orchestrate.py --task-id 61

# Pure rule-driven approach (phase-based)  
python orchestrate.py --task-id 61 --rule-driven-only

# Demo complexity analysis
python orchestrate.py --demo-task "Implement DeFi timeline API"
```

**Integration Complete: You have the concrete steps you wanted PLUS the rule-driven intelligence.**
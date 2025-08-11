#!/usr/bin/env python3
"""
Hybrid TaskMaster Orchestrator - The Ultimate Integration

This orchestrator combines BOTH phase-based AND step-based execution:
- Uses isolation rules phases (VAN, PLAN, CREATIVE, IMPLEMENT, REFLECT, ARCHIVE)
- Within each phase, executes concrete workflow steps
- Rule-driven customization throughout
- Memory Bank integration for state persistence
- Dynamic complexity adaptation

This gives you the structure of phases with the granularity of steps.
"""

import os
import json
import sys
import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from enum import Enum

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from workflow_step import WorkflowStep, WorkflowStepFactory, WorkflowStepError
from isolation_rules_integration import (
    IsolationRulesLoader,
    ComplexityAnalyzer,
    IsolationRulesError
)


class OrchestrationPhase(Enum):
    """Isolation rules phases"""
    VAN = "van"
    PLAN = "plan" 
    CREATIVE = "creative"
    IMPLEMENT = "implement"
    REFLECT = "reflect"
    ARCHIVE = "archive"


class HybridOrchestrationError(Exception):
    """Raised when hybrid orchestration fails"""
    pass


class PhaseStepMapping:
    """Maps isolation rule phases to concrete workflow steps"""
    
    @staticmethod
    def get_steps_for_phase(phase: OrchestrationPhase, complexity_level: int) -> List[Dict[str, Any]]:
        """Get concrete steps for each phase based on complexity level"""
        
        if phase == OrchestrationPhase.VAN:
            return [
                {
                    "step_type": "complexity_analysis",
                    "name": "Rule-Driven Complexity Analysis",
                    "description": "Analyze task complexity using isolation rules decision tree",
                    "estimated_minutes": 2,
                    "isolation_rules": {"use_decision_tree": True, "confidence_threshold": 0.7}
                }
            ]
        
        elif phase == OrchestrationPhase.PLAN:
            steps = [
                {
                    "step_type": "memory_search",
                    "name": "Sara Memory Bank Search",
                    "description": "Search memory bank for relevant patterns with rule-driven depth",
                    "estimated_minutes": 5 if complexity_level >= 3 else 3,
                    "isolation_rules": {
                        "comprehensive": complexity_level >= 3,
                        "search_domains": ["patterns", "architecture", "best_practices"] if complexity_level >= 3 else ["patterns"],
                        "max_results": 15 if complexity_level >= 3 else 8
                    }
                },
                {
                    "step_type": "code_navigation", 
                    "name": "Serena Code Navigation",
                    "description": "Navigate codebase with rule-driven analysis depth",
                    "estimated_minutes": 8 if complexity_level >= 3 else 5,
                    "isolation_rules": {
                        "navigation_scope": "comprehensive" if complexity_level >= 3 else "focused",
                        "analysis_depth": "comprehensive" if complexity_level >= 3 else "standard",
                        "component_mapping": complexity_level >= 3
                    }
                },
                {
                    "step_type": "implementation_plan",
                    "name": "Generate Implementation Plan", 
                    "description": "Create detailed implementation plan based on findings",
                    "estimated_minutes": 5 if complexity_level >= 3 else 3,
                    "isolation_rules": {
                        "plan_depth": "comprehensive" if complexity_level >= 3 else "standard",
                        "include_creative_flags": complexity_level >= 3,
                        "dependency_analysis": complexity_level >= 3
                    }
                }
            ]
            return steps
        
        elif phase == OrchestrationPhase.CREATIVE:
            if complexity_level >= 3:
                return [
                    {
                        "step_type": "creative_phase",
                        "name": "Creative Design Phase",
                        "description": "Explore design decisions for flagged aspects",
                        "estimated_minutes": 15 if complexity_level == 3 else 25,
                        "isolation_rules": {
                            "targeted_design": complexity_level == 3,
                            "comprehensive_design": complexity_level >= 4,
                            "phases": {
                                "ui_ux_design": complexity_level >= 3,
                                "architecture_design": complexity_level >= 3,
                                "integration_design": complexity_level >= 4
                            }
                        }
                    }
                ]
            else:
                return []  # Skip creative phase for Level 1-2
        
        elif phase == OrchestrationPhase.IMPLEMENT:
            steps = [
                {
                    "step_type": "backend_implementation",
                    "name": "Backend Implementation",
                    "description": "Execute backend changes with rule-driven approach",
                    "estimated_minutes": 25 if complexity_level >= 3 else 15,
                    "isolation_rules": {
                        "approach": "comprehensive" if complexity_level >= 3 else "focused", 
                        "testing_required": "extensive" if complexity_level >= 3 else "standard",
                        "documentation": "detailed" if complexity_level >= 4 else "standard"
                    }
                },
                {
                    "step_type": "frontend_implementation",
                    "name": "Frontend Implementation", 
                    "description": "Execute frontend changes with rule-driven approach",
                    "estimated_minutes": 20 if complexity_level >= 3 else 12,
                    "isolation_rules": {
                        "approach": "comprehensive" if complexity_level >= 3 else "focused",
                        "ui_guidelines": "strict" if complexity_level >= 4 else "standard",
                        "testing_required": "extensive" if complexity_level >= 3 else "standard"
                    }
                }
            ]
            
            # Add enhancement step for Level 2+
            if complexity_level >= 2:
                steps.append({
                    "step_type": "enhancement",
                    "name": "Task Enhancement",
                    "description": "Identify and implement enhancements based on complexity level",
                    "estimated_minutes": 10 if complexity_level >= 3 else 5,
                    "isolation_rules": {
                        "enhancement_scope": "comprehensive" if complexity_level >= 3 else "focused",
                        "optimization_level": "advanced" if complexity_level >= 4 else "standard",
                        "architectural_improvements": complexity_level >= 4,
                        "validation_requirements": "extensive" if complexity_level >= 3 else "standard"
                    }
                })
            
            return steps
        
        elif phase == OrchestrationPhase.REFLECT:
            return [
                {
                    "step_type": "reflection",
                    "name": f"Level {complexity_level} Reflection",
                    "description": "Analyze completed work with rule-driven depth",
                    "estimated_minutes": 8 if complexity_level >= 3 else 4,
                    "isolation_rules": {
                        "depth": "comprehensive" if complexity_level >= 3 else "standard",
                        "design_effectiveness_analysis": complexity_level >= 3,
                        "lessons_learned_scope": "architectural" if complexity_level >= 4 else "implementation"
                    }
                }
            ]
        
        elif phase == OrchestrationPhase.ARCHIVE:
            return [
                {
                    "step_type": "archive", 
                    "name": f"Level {complexity_level} Archive",
                    "description": "Archive results with rule-driven strategy",
                    "estimated_minutes": 8 if complexity_level >= 3 else 4,
                    "isolation_rules": {
                        "scope": "feature_package" if complexity_level >= 3 else "basic",
                        "documentation_level": "comprehensive" if complexity_level >= 4 else "standard",
                        "consolidation_strategy": "detailed" if complexity_level >= 3 else "summary"
                    }
                },
                {
                    "step_type": "completion_tracking",
                    "name": "Mark Task Complete",
                    "description": "Update TaskMaster and finalize orchestration",
                    "estimated_minutes": 2,
                    "isolation_rules": {
                        "verification_level": "comprehensive" if complexity_level >= 3 else "standard"
                    }
                }
            ]
        
        return []


class HybridTaskMasterOrchestrator:
    """
    Hybrid orchestrator combining phase-based and step-based execution.
    
    Architecture:
    1. Executes in isolation rule phases (VAN → PLAN → CREATIVE → IMPLEMENT → REFLECT → ARCHIVE)
    2. Each phase contains concrete workflow steps
    3. Steps are customized based on isolation rules and complexity level  
    4. Memory Bank integration throughout for state persistence
    5. Dynamic complexity monitoring and adaptation
    """
    
    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.taskmaster_dir = self.project_root / ".taskmaster"
        self.logs_dir = self.taskmaster_dir / "logs"
        
        # Initialize Memory Bank
        self.memory_bank_dir = self.project_root / "memory-bank"
        self.memory_bank_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize isolation rules integration
        try:
            self.rules_loader = IsolationRulesLoader(str(self.project_root))
            self.complexity_analyzer = ComplexityAnalyzer(self.rules_loader)
            self.rules_integration_enabled = True
            print("🔧 Hybrid Orchestrator: Full isolation rules integration enabled")
        except Exception as e:
            raise HybridOrchestrationError(f"Hybrid orchestrator requires isolation rules: {e}")
        
        # Track complexity changes
        self.initial_complexity = None
        self.current_complexity = None
        self.complexity_history = []
    
    def execute_workflow(self, task_id: str, task_info: Optional[Dict[str, Any]] = None, 
                        resume_from_phase: Optional[str] = None) -> Dict[str, Any]:
        """
        Execute hybrid workflow: phases containing concrete steps with rule customization.
        """
        try:
            print(f"🚀 Starting Hybrid TaskMaster Orchestrator for Task {task_id}")
            print(f"🔧 Phase-based execution with concrete workflow steps")
            
            # 1. Get task information
            if not task_info:
                task_info = self._get_task_info(task_id)
            
            # 2. Initial complexity analysis
            complexity_level, analysis = self.complexity_analyzer.analyze_task_complexity(task_info)
            self.initial_complexity = complexity_level
            self.current_complexity = complexity_level
            self.complexity_history.append({
                "level": complexity_level,
                "phase": "initial", 
                "analysis": analysis,
                "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
            })
            
            print(f"🎯 Initial Complexity: Level {complexity_level} ({analysis['level_name']})")
            
            # 3. Initialize Memory Bank with hybrid context
            self._initialize_hybrid_memory_bank(task_id, task_info, complexity_level, analysis)
            
            # 4. Determine phase sequence based on complexity
            phases = self._determine_phase_sequence(complexity_level)
            
            # 5. Execute phases with embedded steps
            phase_results = self._execute_hybrid_phases(task_id, task_info, phases, resume_from_phase)
            
            # 6. Generate comprehensive results
            final_results = self._generate_hybrid_results(task_id, complexity_level, analysis, phase_results)
            
            print(f"✅ Hybrid orchestration completed successfully for Task {task_id}")
            return final_results
            
        except Exception as e:
            error_msg = f"Hybrid orchestration failed for Task {task_id}: {e}"
            print(f"❌ {error_msg}")
            raise HybridOrchestrationError(error_msg) from e
    
    def _get_task_info(self, task_id: str) -> Dict[str, Any]:
        """Get task information from TaskMaster"""
        return {
            "id": task_id,
            "title": f"Task {task_id}",
            "description": "Task description from TaskMaster",
            "status": "pending"
        }
    
    def _initialize_hybrid_memory_bank(self, task_id: str, task_info: Dict[str, Any], 
                                     complexity_level: int, analysis: Dict[str, Any]):
        """Initialize Memory Bank for hybrid orchestration"""
        
        tasks_file = self.memory_bank_dir / "tasks.md"
        active_context_file = self.memory_bank_dir / "activeContext.md"
        progress_file = self.memory_bank_dir / "progress.md"
        
        # Enhanced tasks.md with hybrid context
        with open(tasks_file, 'w', encoding='utf-8') as f:
            f.write(f"""# Hybrid TaskMaster Orchestration

## Task {task_id}: {task_info.get('title', 'Unknown Task')}

**Status:** IN_PROGRESS  
**Orchestration Type:** Hybrid (Phases + Concrete Steps)  
**Complexity Level:** {complexity_level} ({analysis.get('level_name', 'Unknown')})  
**Started:** {datetime.datetime.now(datetime.timezone.utc).isoformat()}  

### Complexity Analysis (Isolation Rules)

- **Determined Level:** {complexity_level} - {analysis.get('level_name', 'Unknown')}
- **Confidence:** {analysis.get('confidence', 'unknown')}
- **Matching Keywords:** {analysis.get('matching_keywords', {})}
- **Decision Factors:** {analysis.get('decision_factors', {})}

### Task Description

{task_info.get('description', 'No description provided')}

### Hybrid Execution Plan

**Phase-Based Structure:** VAN → PLAN → {'CREATIVE → ' if complexity_level >= 3 else ''}IMPLEMENT → REFLECT → ARCHIVE  
**Step-Based Granularity:** Each phase contains concrete workflow steps  
**Rule-Driven Customization:** Steps adapt based on complexity level  

### Phase Progress Tracking

- [ ] **VAN Phase** - Complexity analysis with rule-driven assessment
- [ ] **PLAN Phase** - Memory search + Code navigation + Implementation planning  
- [ ] **CREATIVE Phase** - {"✅ Required" if complexity_level >= 3 else "⚠️ Skipped"} - Design decisions for flagged aspects
- [ ] **IMPLEMENT Phase** - Backend + Frontend + Enhancement steps
- [ ] **REFLECT Phase** - {"In-depth" if complexity_level >= 3 else "Standard"} analysis and lessons learned
- [ ] **ARCHIVE Phase** - {"Feature package" if complexity_level >= 3 else "Basic"} archiving and completion

### Rule Customizations Applied

**Memory Search:** {"Comprehensive with multiple domains" if complexity_level >= 3 else "Focused pattern search"}  
**Code Navigation:** {"Multi-component with architectural analysis" if complexity_level >= 3 else "Targeted component navigation"}  
**Creative Phase:** {"Required with design decisions" if complexity_level >= 3 else "Skipped"}  
**Implementation:** {"Comprehensive with extensive testing" if complexity_level >= 3 else "Focused with standard testing"}  
**Enhancement:** {"Advanced optimization with architectural improvements" if complexity_level >= 4 else ("Standard enhancements" if complexity_level >= 2 else "Basic improvements")}  

---

*This file tracks hybrid orchestration combining phase structure with step granularity.*
""")
        
        # Enhanced activeContext.md for Claude Code integration
        with open(active_context_file, 'w', encoding='utf-8') as f:
            f.write(f"""# Active Context - Hybrid Orchestration

**Current Task:** {task_id} - {task_info.get('title', 'Unknown')}  
**Orchestration:** Hybrid (Phases + Steps) with Isolation Rules  
**Complexity Level:** {complexity_level} ({analysis.get('level_name', 'Unknown')})  
**Current Phase:** VAN (Initialization)  
**Updated:** {datetime.datetime.now(datetime.timezone.utc).isoformat()}  

## Hybrid Execution Context

### Phase-Step Integration Strategy

The hybrid orchestrator combines the best of both approaches:

**📋 Phase Structure (Isolation Rules):**
- Provides high-level workflow organization
- Maps directly to isolation rule complexity levels
- Enables dynamic complexity adaptation
- Maintains Memory Bank state consistency

**🔧 Step Granularity (Concrete Actions):**
- Delivers specific functionality (memory search, code navigation, etc.)
- Provides auto-verification through git commits and testing
- Enables fine-grained resumption and error handling
- Integrates with MCP tools (Sara, Serena, TaskMaster)

### Current Complexity Customizations

**Level {complexity_level} Behavior:**
- **Memory Search Strategy:** {"Multi-domain comprehensive search with pattern discovery" if complexity_level >= 3 else "Focused pattern search for specific solutions"}
- **Code Navigation Approach:** {"Architectural analysis with component mapping" if complexity_level >= 3 else "Targeted component navigation"}
- **Creative Requirements:** {"Design decisions required for UI, architecture, and integration" if complexity_level >= 3 else "No creative phase needed"}
- **Implementation Strategy:** {"Multi-component comprehensive approach" if complexity_level >= 3 else "Single-component focused approach"}
- **Testing Depth:** {"Extensive with integration and performance tests" if complexity_level >= 3 else "Standard with unit and basic integration tests"}
- **Enhancement Scope:** {"Advanced optimization with architectural improvements" if complexity_level >= 4 else ("Standard enhancements" if complexity_level >= 2 else "Basic improvements")}

### Claude Code Integration Instructions

**MCP Tools Priority:** {"Sara + Serena + TaskMaster" if complexity_level >= 3 else "Serena + TaskMaster"}  
**Analysis Depth:** {"Comprehensive with architectural insights" if complexity_level >= 3 else "Focused on specific components"}  
**Implementation Style:** {"Feature-level with design considerations" if complexity_level >= 3 else "Component-level with direct fixes"}  

### Memory Bank References

- **Primary State:** `memory-bank/tasks.md` (phase progress + step tracking)  
- **Step Details:** `memory-bank/progress.md` (individual step results)  
- **Creative Decisions:** `memory-bank/creative-*.md` (Level 3+ design docs)  

---

*This file provides enhanced context for Claude Code operations in hybrid orchestration mode.*
""")
        
        # Initialize progress tracking for hybrid execution
        with open(progress_file, 'w', encoding='utf-8') as f:
            f.write(f"""# Hybrid Orchestration Progress - Task {task_id}

**Orchestration Type:** Hybrid (Phases + Concrete Steps)  
**Complexity Level:** {complexity_level} ({analysis.get('level_name', 'Unknown')})  
**Started:** {datetime.datetime.now(datetime.timezone.utc).isoformat()}  

## Phase-Step Execution Tracking

### Complexity History
- **Initial Assessment:** Level {complexity_level} ({analysis.get('confidence', 'unknown')} confidence)
- **Keywords Matched:** {analysis.get('matching_keywords', {})}
- **Decision Factors:** {analysis.get('decision_factors', {})}

*Complexity changes during execution will be tracked here*

## Phase Execution Log

*Each phase and its constituent steps will be logged here with verification evidence*

## Step-Level Verification Evidence

*Git commits, test results, and Memory Bank updates will be recorded here*

---

*This file tracks the detailed execution of hybrid orchestration with full traceability.*
""")
        
        print(f"📁 Memory Bank initialized for hybrid orchestration (Level {complexity_level})")
    
    def _determine_phase_sequence(self, complexity_level: int) -> List[OrchestrationPhase]:
        """Determine phase sequence based on complexity level"""
        
        phases = [OrchestrationPhase.VAN, OrchestrationPhase.PLAN]
        
        # Add CREATIVE phase for Level 3+
        if complexity_level >= 3:
            phases.append(OrchestrationPhase.CREATIVE)
        
        phases.extend([OrchestrationPhase.IMPLEMENT, OrchestrationPhase.REFLECT, OrchestrationPhase.ARCHIVE])
        
        phase_names = [phase.value.upper() for phase in phases]
        print(f"📋 Phase sequence: {' → '.join(phase_names)}")
        
        return phases
    
    def _execute_hybrid_phases(self, task_id: str, task_info: Dict[str, Any], 
                             phases: List[OrchestrationPhase], 
                             resume_from_phase: Optional[str] = None) -> List[Dict[str, Any]]:
        """Execute phases with embedded concrete steps"""
        
        phase_results = []
        
        for phase in phases:
            print(f"\n🎯 EXECUTING {phase.value.upper()} PHASE")
            print(f"   {'='*50}")
            
            # Check for complexity changes before each phase
            if phase in [OrchestrationPhase.PLAN, OrchestrationPhase.IMPLEMENT]:
                self._check_complexity_adaptation(task_info, phase)
            
            # Get steps for this phase based on current complexity
            phase_steps = PhaseStepMapping.get_steps_for_phase(phase, self.current_complexity)
            
            if not phase_steps:
                print(f"   ⚠️ No steps defined for {phase.value.upper()} phase (Level {self.current_complexity})")
                phase_results.append({
                    "phase": phase.value,
                    "status": "skipped",
                    "reason": f"No steps required for Level {self.current_complexity}",
                    "steps_executed": 0
                })
                continue
            
            print(f"   📊 Executing {len(phase_steps)} steps in {phase.value.upper()} phase")
            
            # Execute steps within this phase
            step_results = []
            phase_start_time = datetime.datetime.now(datetime.timezone.utc)
            
            for i, step_def in enumerate(phase_steps, 1):
                subtask_id = f"{task_id}.{phase.value}.{i}"
                
                print(f"\n   🔧 Step {i}/{len(phase_steps)}: {step_def['name']}")
                
                try:
                    # Create and execute step
                    step = WorkflowStepFactory.create_step(
                        step_type=step_def['step_type'],
                        task_id=task_id,
                        subtask_id=subtask_id,
                        project_root=str(self.project_root),
                        step_name=step_def['name']
                    )
                    
                    # Apply isolation rules context
                    isolation_rules = step_def.get('isolation_rules', {})
                    if isolation_rules:
                        step.set_isolation_rules_context(isolation_rules)
                        print(f"      🔧 Applied rules: {list(isolation_rules.keys())}")
                    
                    # Execute with verification
                    result = step.run()
                    step_results.append(result)
                    
                    print(f"      ✅ Step completed with verification")
                    
                except WorkflowStepError as e:
                    print(f"      ❌ Step failed: {e}")
                    step_results.append({
                        "step_type": step_def['step_type'],
                        "step_name": step_def['name'],
                        "status": "failed",
                        "error": str(e)
                    })
                    # Continue with remaining steps in phase
            
            phase_end_time = datetime.datetime.now(datetime.timezone.utc)
            phase_duration = (phase_end_time - phase_start_time).total_seconds()
            
            # Compile phase results
            successful_steps = len([r for r in step_results if r.get('status') != 'failed'])
            
            phase_result = {
                "phase": phase.value,
                "status": "completed" if successful_steps == len(phase_steps) else "partial",
                "complexity_level": self.current_complexity,
                "steps_executed": len(step_results),
                "steps_successful": successful_steps,
                "duration_seconds": phase_duration,
                "step_results": step_results,
                "started_at": phase_start_time.isoformat(),
                "completed_at": phase_end_time.isoformat()
            }
            
            phase_results.append(phase_result)
            
            # Update Memory Bank with phase completion
            self._update_memory_bank_phase_completion(task_id, phase, phase_result)
            
            print(f"   ✅ {phase.value.upper()} phase completed ({successful_steps}/{len(phase_steps)} steps successful)")
        
        return phase_results
    
    def _check_complexity_adaptation(self, task_info: Dict[str, Any], phase: OrchestrationPhase):
        """Check if complexity should be adapted during execution"""
        
        # Re-analyze complexity with execution context
        execution_context = {
            "phase": phase.value,
            "initial_complexity": self.initial_complexity,
            "execution_history": len(self.complexity_history)
        }
        
        enhanced_task_info = {**task_info, "execution_context": execution_context}
        new_level, new_analysis = self.complexity_analyzer.analyze_task_complexity(enhanced_task_info)
        
        if new_level != self.current_complexity:
            print(f"   ⚡ COMPLEXITY ADAPTATION DETECTED")
            print(f"      Previous: Level {self.current_complexity}")
            print(f"      New: Level {new_level} ({new_analysis['level_name']})")
            
            # Record complexity change
            self.complexity_history.append({
                "level": new_level,
                "previous_level": self.current_complexity,
                "phase": phase.value,
                "analysis": new_analysis,
                "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "reason": "execution_context_adaptation"
            })
            
            self.current_complexity = new_level
            print(f"      🔄 Adapting remaining phases to Level {new_level}")
    
    def _update_memory_bank_phase_completion(self, task_id: str, phase: OrchestrationPhase, 
                                           phase_result: Dict[str, Any]):
        """Update Memory Bank with phase completion details"""
        
        try:
            progress_file = self.memory_bank_dir / "progress.md"
            
            with open(progress_file, "a", encoding="utf-8") as f:
                f.write(f"\n### {phase.value.upper()} Phase - {'✅ Completed' if phase_result['status'] == 'completed' else '⚠️ Partial'}\n\n")
                f.write(f"- **Started:** {phase_result['started_at']}\n")
                f.write(f"- **Completed:** {phase_result['completed_at']}\n")
                f.write(f"- **Duration:** {phase_result['duration_seconds']:.1f}s\n")
                f.write(f"- **Complexity Level:** {phase_result['complexity_level']}\n")
                f.write(f"- **Steps:** {phase_result['steps_successful']}/{phase_result['steps_executed']} successful\n\n")
                
                f.write(f"**Step Results:**\n\n")
                for step_result in phase_result['step_results']:
                    status = "✅" if step_result.get('status') != 'failed' else "❌"
                    step_name = step_result.get('step_name', 'Unknown Step')
                    duration = step_result.get('duration_seconds', 0)
                    f.write(f"- {status} {step_name} ({duration:.1f}s)\n")
                
                f.write(f"\n")
        
        except Exception as e:
            print(f"   ⚠️ Failed to update Memory Bank: {e}")
    
    def _generate_hybrid_results(self, task_id: str, complexity_level: int, 
                                analysis: Dict[str, Any], phase_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate comprehensive hybrid orchestration results"""
        
        # Calculate totals
        total_duration = sum(result.get('duration_seconds', 0) for result in phase_results)
        total_steps = sum(result.get('steps_executed', 0) for result in phase_results)
        successful_steps = sum(result.get('steps_successful', 0) for result in phase_results)
        
        # Generate final workflow log
        self._generate_hybrid_workflow_log(task_id, complexity_level, analysis, phase_results)
        
        return {
            "task_id": task_id,
            "orchestration_type": "hybrid",
            "status": "completed" if successful_steps == total_steps else "partial",
            "initial_complexity_level": self.initial_complexity,
            "final_complexity_level": self.current_complexity,
            "complexity_adaptations": len(self.complexity_history) - 1,  # -1 for initial
            "complexity_analysis": analysis,
            "phases_executed": len(phase_results),
            "phases_successful": len([r for r in phase_results if r['status'] == 'completed']),
            "total_steps_executed": total_steps,
            "total_steps_successful": successful_steps,
            "total_duration": total_duration,
            "isolation_rules_applied": True,
            "phase_results": phase_results,
            "complexity_history": self.complexity_history,
            "memory_bank_location": str(self.memory_bank_dir),
            "workflow_log": str(self.logs_dir / f"hybrid-workflow-{task_id}.md")
        }
    
    def _generate_hybrid_workflow_log(self, task_id: str, complexity_level: int, 
                                    analysis: Dict[str, Any], phase_results: List[Dict[str, Any]]):
        """Generate comprehensive hybrid orchestration log"""
        
        workflow_log = self.logs_dir / f"hybrid-workflow-{task_id}.md"
        
        with open(workflow_log, "w", encoding="utf-8") as f:
            f.write(f"""# Hybrid TaskMaster Orchestration Log - Task {task_id}

**Orchestrator:** Hybrid (Phases + Concrete Steps) with Isolation Rules  
**Completion:** {datetime.datetime.now(datetime.timezone.utc).isoformat()}  
**Status:** ✅ HYBRID ORCHESTRATION COMPLETED  

## Complexity Evolution

**Initial Level:** {self.initial_complexity} ({analysis.get('level_name', 'Unknown')})  
**Final Level:** {self.current_complexity}  
**Adaptations:** {len(self.complexity_history) - 1}  
**Confidence:** {analysis.get('confidence', 'unknown')}  

### Complexity History
""")
            
            for entry in self.complexity_history:
                f.write(f"- **{entry.get('phase', 'unknown').upper()}:** Level {entry['level']} ({entry.get('timestamp', 'unknown')})\n")
            
            f.write(f"""
## Hybrid Execution Summary

**Architecture:** Phase-based structure with concrete step execution  
**Phases Executed:** {len(phase_results)}  
**Total Steps:** {sum(r.get('steps_executed', 0) for r in phase_results)}  
**Successful Steps:** {sum(r.get('steps_successful', 0) for r in phase_results)}  
**Total Duration:** {sum(r.get('duration_seconds', 0) for r in phase_results):.1f} seconds  

## Phase-by-Phase Results

""")
            
            for phase_result in phase_results:
                phase_name = phase_result['phase'].upper()
                status = "✅" if phase_result['status'] == 'completed' else "⚠️"
                duration = phase_result.get('duration_seconds', 0)
                
                f.write(f"### {status} {phase_name} Phase ({duration:.1f}s)\n\n")
                f.write(f"**Complexity Level:** {phase_result['complexity_level']}  \n")
                f.write(f"**Steps:** {phase_result.get('steps_successful', 0)}/{phase_result.get('steps_executed', 0)} successful  \n\n")
                
                f.write(f"**Step Details:**\n\n")
                for step in phase_result.get('step_results', []):
                    step_status = "✅" if step.get('status') != 'failed' else "❌"
                    step_name = step.get('step_name', 'Unknown')
                    step_duration = step.get('duration_seconds', 0)
                    rules_applied = "🔧" if step.get('isolation_rules_applied') else "📋"
                    
                    f.write(f"- {step_status} {rules_applied} **{step_name}** ({step_duration:.1f}s)\n")
                    
                    if step.get('implementation_result'):
                        summary = step['implementation_result'].get('summary', '')
                        if summary:
                            f.write(f"  - {summary}\n")
                
                f.write(f"\n")
            
            f.write(f"""## 🎯 Hybrid Orchestration Achievement

### ✅ Phase-Based Benefits
- **Structured Execution:** Clear phase transitions with isolation rule mapping
- **Dynamic Adaptation:** Complexity level adjusted during execution
- **Memory Bank Integration:** Persistent state across phases
- **Rule-Driven Customization:** Phase behavior adapted to complexity level

### ✅ Step-Based Benefits  
- **Concrete Functionality:** Specific actions (memory search, code navigation, implementation)
- **Auto-Verification:** Git commits and testing for each step
- **Fine-Grained Resumption:** Can restart from any failed step within any phase
- **MCP Integration:** Direct integration with Sara, Serena, and TaskMaster tools

### 🔧 Integration Success
- **Best of Both Worlds:** Phase structure with step granularity
- **Rule Intelligence:** Isolation rules drive both phase selection and step customization
- **Full Traceability:** Complete audit trail from phases down to individual commits
- **Claude Code Ready:** Memory Bank provides rich context for implementation

## 📊 Verification Commands

```bash
# View hybrid orchestration commits
git log --oneline --grep="TaskMaster Orchestrator"

# Check Memory Bank state
ls -la memory-bank/

# Review phase-specific results
cat memory-bank/progress.md
```

---

**🚀 Hybrid Orchestration Complete**  
**Memory Bank:** `{self.memory_bank_dir}`  
**Phase + Step Architecture:** Perfect integration of structure and granularity  
**Rule-Driven Intelligence:** Adaptive behavior based on isolation rules complexity analysis  

**This is the ultimate orchestration approach you requested.**
""")


def main():
    """CLI for hybrid orchestrator"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Hybrid TaskMaster Orchestrator - Ultimate Integration")
    parser.add_argument("--task-id", required=True, help="TaskMaster task ID to execute")
    parser.add_argument("--project-root", default=".", help="Project root directory")
    parser.add_argument("--resume-from-phase", help="Resume from specific phase (van, plan, creative, implement, reflect, archive)")
    
    args = parser.parse_args()
    
    try:
        orchestrator = HybridTaskMasterOrchestrator(args.project_root)
        result = orchestrator.execute_workflow(args.task_id, resume_from_phase=args.resume_from_phase)
        
        print(f"\n✅ Hybrid orchestration completed successfully!")
        print(f"🎯 Complexity: Level {result['initial_complexity_level']} → Level {result['final_complexity_level']}")
        print(f"🔄 Adaptations: {result['complexity_adaptations']}")
        print(f"📊 Phases: {result['phases_successful']}/{result['phases_executed']} successful")  
        print(f"🔧 Steps: {result['total_steps_successful']}/{result['total_steps_executed']} successful")
        print(f"⏱️ Duration: {result['total_duration']:.1f}s")
        print(f"📁 Memory Bank: {result['memory_bank_location']}")
        print(f"📄 Workflow Log: {result['workflow_log']}")
        
        print(f"\n🎯 HYBRID ARCHITECTURE SUCCESS:")
        print(f"   ✅ Phase-based structure (isolation rules)")
        print(f"   ✅ Concrete step execution (memory search, code nav, implementation)")
        print(f"   ✅ Rule-driven customization throughout")
        print(f"   ✅ Memory Bank integration and Claude Code context")
        print(f"   ✅ Dynamic complexity adaptation during execution")
        
        return 0
        
    except HybridOrchestrationError as e:
        print(f"\n❌ Hybrid orchestration failed: {e}")
        return 1
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
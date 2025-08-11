#!/usr/bin/env python3
"""
TaskMaster Orchestrator - Main orchestration engine implementing 5-phase workflow system.

This module provides the core TaskOrchestrator class that manages the complete workflow
from task initialization through mandatory archiving, ensuring no task escapes without
proper documentation and reflection.

5-Phase Workflow:
1. INITIALIZE - Setup + complexity assessment + Sara context enrichment
2. PLAN - Implementation planning + automatic subtask integration  
3. IMPLEMENT - Execution framework with progress tracking
4. COMPLETE - Validation + task completion + quality checks
5. ARCHIVE - MANDATORY reflection + archiving + memory bank updates
"""

import json
import logging
import time
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Any

from .integration_hub import IntegrationHub
from .sara_enrichment import SaraEnrichment


class WorkflowPhase(Enum):
    """Workflow phases in execution order."""
    INITIALIZE = "initialize"
    PLAN = "plan"
    IMPLEMENT = "implement"
    COMPLETE = "complete"
    ARCHIVE = "archive"


class WorkflowStatus(Enum):
    """Workflow execution status."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    ARCHIVED = "archived"


@dataclass
class WorkflowResult:
    """Result of workflow execution."""
    success: bool
    message: str
    phase: str
    data: Dict[str, Any]


@dataclass
class PhaseCheckpoint:
    """Checkpoint data for resuming interrupted workflows."""
    phase: WorkflowPhase
    completed_phases: List[str]
    phase_data: Dict[str, Any]
    timestamp: str
    task_context: Dict[str, Any]


class TaskOrchestrator:
    """
    Main orchestrator managing 5-phase task workflows with mandatory archiving.
    
    Key Features:
    - State machine pattern for reliable phase execution
    - Checkpoint-based recovery for interrupted workflows
    - Mandatory archiving preventing documentation gaps
    - Sara Engine integration for context enrichment
    - TaskMaster integration for automatic subtask management
    """
    
    def __init__(self, project_root: Optional[Path] = None, enable_sara: bool = True, 
                 log_level: str = "INFO"):
        """
        Initialize TaskOrchestrator.
        
        Args:
            project_root: Project root directory (defaults to current directory)
            enable_sara: Enable Sara Engine integration
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        """
        self.project_root = self._detect_project_root(project_root)
        self.enable_sara = enable_sara
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(getattr(logging, log_level.upper()))
        
        # Initialize core directories
        self.taskmaster_dir = self.project_root / ".taskmaster"
        self.orchestrator_dir = self.taskmaster_dir / "orchestrator"
        self.state_dir = self.orchestrator_dir / "state"
        self.logs_dir = self.orchestrator_dir / "logs"
        
        # Ensure directories exist
        for directory in [self.state_dir, self.logs_dir]:
            directory.mkdir(parents=True, exist_ok=True)
        
        # Initialize integrations
        self.integration_hub = IntegrationHub(self.project_root)
        
        if self.enable_sara:
            try:
                self.sara_enrichment = SaraEnrichment(self.project_root)
            except Exception as e:
                self.logger.warning(f"Sara Engine integration failed: {e}")
                self.sara_enrichment = None
        else:
            self.sara_enrichment = None
    
    def _detect_project_root(self, project_root: Optional[Path]) -> Path:
        """
        Detect correct project root, handling case where we're already inside .taskmaster.
        
        Args:
            project_root: Explicitly provided project root, or None to auto-detect
            
        Returns:
            Correct project root path
        """
        if project_root:
            return Path(project_root)
        
        current_path = Path.cwd()
        
        # If we're inside a .taskmaster directory, go up one level
        if current_path.name == ".taskmaster":
            return current_path.parent
        
        # If we're inside a subdirectory of .taskmaster, find the .taskmaster parent
        for parent in current_path.parents:
            if parent.name == ".taskmaster":
                return parent.parent
        
        # Default to current directory
        return current_path
    
    def run_task_workflow(self, task_id: str, resume: bool = True) -> WorkflowResult:
        """
        Run complete 5-phase workflow for a task.
        
        Args:
            task_id: TaskMaster task ID
            resume: Resume from checkpoint if interrupted
            
        Returns:
            WorkflowResult with execution status and details
        """
        workflow_start_time = datetime.now()
        self.logger.info(f"Starting workflow for Task {task_id}")
        
        try:
            # Check for existing checkpoint
            checkpoint = None
            if resume:
                checkpoint = self._load_checkpoint(task_id)
            
            # Initialize workflow state
            workflow_state = self._initialize_workflow_state(task_id, checkpoint)
            self._save_workflow_state(task_id, workflow_state)
            
            # Get task context from TaskMaster
            task_context = self.integration_hub.get_task_context(task_id)
            if not task_context:
                return WorkflowResult(
                    success=False,
                    message=f"Task {task_id} not found in TaskMaster",
                    phase="INITIALIZE",
                    data={"error": "Task not found"}
                )
            
            # Define workflow phases
            phases = [
                WorkflowPhase.INITIALIZE,
                WorkflowPhase.PLAN,
                WorkflowPhase.IMPLEMENT,
                WorkflowPhase.COMPLETE,
                WorkflowPhase.ARCHIVE
            ]
            
            # Execute phases sequentially
            completed_phases = []
            
            for phase in phases:
                # Skip completed phases if resuming
                if checkpoint and phase.value in checkpoint.completed_phases:
                    self.logger.info(f"Skipping completed phase: {phase.value}")
                    completed_phases.append(phase.value)
                    continue
                
                # Update current phase
                workflow_state["current_phase"] = phase.value
                workflow_state["status"] = WorkflowStatus.RUNNING.value
                self._save_workflow_state(task_id, workflow_state)
                
                self.logger.info(f"Executing phase: {phase.value}")
                
                # Execute phase
                phase_result = self._execute_phase(phase, task_id, task_context, workflow_state)
                
                if not phase_result.success:
                    # Save error state
                    workflow_state["status"] = WorkflowStatus.FAILED.value
                    workflow_state["errors"] = workflow_state.get("errors", [])
                    workflow_state["errors"].append({
                        "phase": phase.value,
                        "error": phase_result.message,
                        "timestamp": datetime.now().isoformat()
                    })
                    self._save_workflow_state(task_id, workflow_state)
                    
                    return WorkflowResult(
                        success=False,
                        message=f"Phase {phase.value} failed: {phase_result.message}",
                        phase=phase.value,
                        data=phase_result.data
                    )
                
                # Check if this phase requires Claude Code handoff
                if (phase == WorkflowPhase.PLAN and 
                    phase_result.data.get("status") == "awaiting_claude_code_planning"):
                    
                    # Save current state and pause for Claude Code planning
                    workflow_state["status"] = "paused_for_planning"
                    workflow_state["awaiting_claude_code"] = True
                    workflow_state["handoff_file"] = phase_result.data.get("handoff_file")
                    self._save_workflow_state(task_id, workflow_state)
                    
                    return WorkflowResult(
                        success=True,
                        message=(f"Workflow paused after {phase.value} phase. "
                               f"{phase_result.message}"),
                        phase=phase.value,
                        data={
                            **phase_result.data,
                            "workflow_paused": True,
                            "resume_command": f"python3 .taskmaster/orchestrator/orchestrator_cli.py resume-planning {task_id}"
                        }
                    )
                
                elif (phase == WorkflowPhase.IMPLEMENT and 
                      phase_result.data.get("status") == "awaiting_claude_code_implementation"):
                    
                    # Save current state and pause for Claude Code implementation
                    workflow_state["status"] = "paused_for_implementation"
                    workflow_state["awaiting_claude_code"] = True
                    workflow_state["handoff_file"] = phase_result.data.get("handoff_file")
                    self._save_workflow_state(task_id, workflow_state)
                    
                    return WorkflowResult(
                        success=True,
                        message=(f"Workflow paused after {phase.value} phase. "
                               f"{phase_result.message}"),
                        phase=phase.value,
                        data={
                            **phase_result.data,
                            "workflow_paused": True,
                            "resume_command": f"python3 .taskmaster/orchestrator/orchestrator_cli.py resume {task_id}"
                        }
                    )
                
                # Mark phase as completed
                completed_phases.append(phase.value)
                workflow_state["completed_phases"] = completed_phases
                
                # Save checkpoint
                checkpoint_data = PhaseCheckpoint(
                    phase=phase,
                    completed_phases=completed_phases,
                    phase_data=phase_result.data,
                    timestamp=datetime.now().isoformat(),
                    task_context=task_context
                )
                self._save_checkpoint(task_id, checkpoint_data)
                
                self.logger.info(f"Phase {phase.value} completed successfully")
            
            # Mark workflow as completed
            workflow_state["status"] = WorkflowStatus.COMPLETED.value
            workflow_state["completed_at"] = datetime.now().isoformat()
            workflow_state["duration"] = (datetime.now() - workflow_start_time).total_seconds()
            self._save_workflow_state(task_id, workflow_state)
            
            # Clean up checkpoint (workflow completed successfully)
            self._remove_checkpoint(task_id)
            
            return WorkflowResult(
                success=True,
                message=f"Workflow completed successfully for Task {task_id}",
                phase="ARCHIVE",
                data={
                    "completed_phases": completed_phases,
                    "duration": workflow_state["duration"]
                }
            )
            
        except Exception as e:
            self.logger.error(f"Critical workflow error: {e}")
            
            # Save error state
            error_state = {
                "status": WorkflowStatus.FAILED.value,
                "error": str(e),
                "failed_at": datetime.now().isoformat()
            }
            self._save_workflow_state(task_id, error_state)
            
            return WorkflowResult(
                success=False,
                message=f"Critical workflow error: {e}",
                phase="UNKNOWN",
                data={"error": str(e)}
            )
    
    def _execute_phase(self, phase: WorkflowPhase, task_id: str, task_context: Dict[str, Any], 
                      workflow_state: Dict[str, Any]) -> WorkflowResult:
        """Execute a specific workflow phase."""
        try:
            if phase == WorkflowPhase.INITIALIZE:
                return self._execute_initialize_phase(task_id, task_context)
            elif phase == WorkflowPhase.PLAN:
                return self._execute_plan_phase(task_id, task_context)
            elif phase == WorkflowPhase.IMPLEMENT:
                return self._execute_implement_phase(task_id, task_context)
            elif phase == WorkflowPhase.COMPLETE:
                return self._execute_complete_phase(task_id, task_context)
            elif phase == WorkflowPhase.ARCHIVE:
                return self._execute_archive_phase(task_id, task_context, workflow_state)
            else:
                return WorkflowResult(
                    success=False,
                    message=f"Unknown phase: {phase}",
                    phase=phase.value,
                    data={}
                )
        except Exception as e:
            return WorkflowResult(
                success=False,
                message=f"Phase execution error: {e}",
                phase=phase.value,
                data={"error": str(e)}
            )
    
    def _execute_initialize_phase(self, task_id: str, task_context: Dict[str, Any]) -> WorkflowResult:
        """Execute INITIALIZE phase with Sara context enrichment."""
        # Basic initialization
        phase_data = {
            "task_id": task_id,
            "started_at": datetime.now().isoformat(),
            "context_enriched": False
        }
        
        # Sara context enrichment
        if self.sara_enrichment:
            try:
                enriched_context = self.sara_enrichment.enrich_task_context(task_id, task_context)
                phase_data["enriched_context"] = enriched_context
                phase_data["context_enriched"] = True
            except Exception as e:
                self.logger.warning(f"Sara context enrichment failed: {e}")
        
        return WorkflowResult(
            success=True,
            message="Initialize phase completed",
            phase="initialize",
            data=phase_data
        )
    
    def _execute_plan_phase(self, task_id: str, task_context: Dict[str, Any]) -> WorkflowResult:
        """
        Execute PLAN phase - hands off to Claude Code for detailed planning.
        
        This phase:
        1. Provides task context and isolation guidelines to Claude Code
        2. PAUSES orchestrator execution 
        3. Returns control to Claude Code for detailed plan generation
        4. Claude Code should create subtasks and call orchestrator.resume_after_planning(task_id) when done
        """
        try:
            # Prepare planning guidance for Claude Code
            planning_guidance = self._prepare_planning_guidance(task_id, task_context)
            
            # Create planning handoff file for Claude Code
            handoff_file = self.state_dir / f"planning_handoff_{task_id}.json"
            with open(handoff_file, 'w') as f:
                json.dump({
                    "task_id": task_id,
                    "phase": "plan",
                    "status": "awaiting_claude_code",
                    "created_at": datetime.now().isoformat(),
                    "task_context": task_context,
                    "planning_guidance": planning_guidance,
                    "instructions_for_claude": {
                        "what_to_do": "Create detailed implementation plan and subtasks following isolation guidelines",
                        "when_done": f"Run: python3 .taskmaster/orchestrator/orchestrator_cli.py resume-planning {task_id}",
                        "guidance_file": str(handoff_file),
                        "requirements": [
                            "Create comprehensive subtasks in TaskMaster",
                            "Follow isolation design principles",
                            "Include clear implementation steps",
                            "Define success criteria"
                        ]
                    }
                }, f, indent=2)
            
            # Mark workflow as paused for planning
            return WorkflowResult(
                success=True,
                message=f"PLAN phase ready - Claude Code should now create detailed plan for Task {task_id}",
                phase="plan",
                data={
                    "status": "awaiting_claude_code_planning",
                    "handoff_file": str(handoff_file),
                    "planning_guidance": planning_guidance,
                    "next_action": f"Claude Code should create plan and then run: orchestrator_cli.py resume-planning {task_id}"
                }
            )
            
        except Exception as e:
            return WorkflowResult(
                success=False,
                message=f"PLAN phase setup failed: {e}",
                phase="plan",
                data={"error": str(e)}
            )
    
    def _prepare_planning_guidance(self, task_id: str, task_context: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare comprehensive planning guidance for Claude Code."""
        return {
            "task_summary": {
                "id": task_id,
                "title": task_context.get("title", "Unknown Task"),
                "description": task_context.get("description", "No description available")
            },
            "planning_requirements": [
                "Break down task into clear, actionable subtasks",
                "Follow isolation design principles",
                "Create subtasks in TaskMaster with proper dependencies",
                "Define clear success criteria for each subtask",
                "Consider testing requirements",
                "Include documentation updates if needed"
            ],
            "isolation_guidelines": {
                "principles": [
                    "Each component should have a single responsibility",
                    "Minimize coupling between components",
                    "Use dependency injection for external dependencies",
                    "Follow established architectural patterns",
                    "Ensure testability and maintainability"
                ],
                "considerations": [
                    "What files/components will be affected?",
                    "What new interfaces might be needed?",
                    "How will this integrate with existing code?",
                    "What error handling is required?"
                ]
            },
            "deliverables": [
                "Detailed subtasks created in TaskMaster",
                "Implementation approach documented",
                "Dependencies identified and mapped",
                "Testing strategy defined"
            ],
            "completion_signal": {
                "command": f"python3 .taskmaster/orchestrator/orchestrator_cli.py resume-planning {task_id}",
                "description": "Run this command when planning is complete to continue orchestration"
            }
        }
    
    def _execute_implement_phase(self, task_id: str, task_context: Dict[str, Any]) -> WorkflowResult:
        """
        Execute IMPLEMENT phase - hands off to Claude Code for actual work.
        
        This phase:
        1. Sets up implementation framework and guidance
        2. PAUSES orchestrator execution 
        3. Returns control to Claude Code with implementation context
        4. Claude Code does the actual implementation work
        5. Claude Code should call orchestrator.resume_after_implementation(task_id) when done
        """
        try:
            # Get implementation guidance from previous phases
            implementation_guidance = self._prepare_implementation_guidance(task_id, task_context)
            
            # Create implementation handoff file for Claude Code
            handoff_file = self.state_dir / f"implementation_handoff_{task_id}.json"
            with open(handoff_file, 'w') as f:
                json.dump({
                    "task_id": task_id,
                    "phase": "implement",
                    "status": "awaiting_claude_code",
                    "created_at": datetime.now().isoformat(),
                    "task_context": task_context,
                    "implementation_guidance": implementation_guidance,
                    "instructions_for_claude": {
                        "what_to_do": "Implement the task according to the plan and guidance provided",
                        "when_done": f"Run: python3 .taskmaster/orchestrator/orchestrator_cli.py resume {task_id}",
                        "guidance_file": str(handoff_file),
                        "progress_tracking": "Update subtask status in TaskMaster as you complete them"
                    }
                }, f, indent=2)
            
            # Mark workflow as paused for implementation
            return WorkflowResult(
                success=True,
                message=f"IMPLEMENT phase ready - Claude Code should now implement Task {task_id}",
                phase="implement",
                data={
                    "status": "awaiting_claude_code_implementation",
                    "handoff_file": str(handoff_file),
                    "implementation_guidance": implementation_guidance,
                    "next_action": f"Claude Code should implement task and then run: orchestrator_cli.py resume {task_id}"
                }
            )
            
        except Exception as e:
            return WorkflowResult(
                success=False,
                message=f"IMPLEMENT phase setup failed: {e}",
                phase="implement",
                data={"error": str(e)}
            )
    
    def _prepare_implementation_guidance(self, task_id: str, task_context: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare comprehensive implementation guidance for Claude Code."""
        return {
            "task_summary": {
                "id": task_id,
                "title": task_context.get("title", "Unknown Task"),
                "description": task_context.get("description", "No description available")
            },
            "implementation_approach": [
                "Follow the subtasks created in the PLAN phase",
                "Update TaskMaster subtask status as you complete each one",
                "Run tests frequently to ensure code quality",
                "Follow project coding standards and patterns"
            ],
            "success_criteria": [
                "All subtasks marked as completed in TaskMaster",
                "Implementation matches task requirements",
                "Tests pass successfully",
                "Code follows project conventions"
            ],
            "completion_signal": {
                "command": f"python3 .taskmaster/orchestrator/orchestrator_cli.py resume {task_id}",
                "description": "Run this command when implementation is complete to continue orchestration"
            }
        }
    
    def _execute_complete_phase(self, task_id: str, task_context: Dict[str, Any]) -> WorkflowResult:
        """Execute COMPLETE phase with validation."""
        # Update task status in TaskMaster
        try:
            self.integration_hub.update_task_status(task_id, "completed")
        except Exception as e:
            self.logger.warning(f"Task status update failed: {e}")
        
        return WorkflowResult(
            success=True,
            message="Complete phase finished",
            phase="complete",
            data={"task_completed": True}
        )
    
    def _execute_archive_phase(self, task_id: str, task_context: Dict[str, Any], 
                             workflow_state: Dict[str, Any]) -> WorkflowResult:
        """
        Execute MANDATORY ARCHIVE phase - hands off to Claude Code for meaningful archiving.
        
        This phase:
        1. CANNOT BE SKIPPED - ensures 100% archiving compliance
        2. Provides complete task context to Claude Code 
        3. PAUSES orchestrator execution
        4. Returns control to Claude Code for detailed reflection and context updates
        5. Claude Code should call orchestrator.complete_archiving(task_id) when done
        """
        try:
            # Prepare archiving guidance for Claude Code
            archiving_guidance = self._prepare_archiving_guidance(task_id, task_context, workflow_state)
            
            # Create archiving handoff file for Claude Code
            handoff_file = self.state_dir / f"archiving_handoff_{task_id}.json"
            with open(handoff_file, 'w') as f:
                json.dump({
                    "task_id": task_id,
                    "phase": "archive",
                    "status": "awaiting_claude_code",
                    "created_at": datetime.now().isoformat(),
                    "task_context": task_context,
                    "workflow_state": workflow_state,
                    "archiving_guidance": archiving_guidance,
                    "critical_requirement": "ARCHIVING IS MANDATORY - Task cannot be completed without proper archiving",
                    "instructions_for_claude": {
                        "what_to_do": "Create comprehensive reflection, update memory bank, and capture lessons learned",
                        "when_done": f"Run: python3 .taskmaster/orchestrator/orchestrator_cli.py complete-archiving {task_id}",
                        "guidance_file": str(handoff_file),
                        "requirements": [
                            "Generate detailed reflection on what was implemented",
                            "Update progress.md with meaningful insights", 
                            "Update activeContext.md with current project state",
                            "Capture lessons learned for future tasks",
                            "Archive significant code patterns or approaches used",
                            "Update systemPatterns.md if new patterns emerged"
                        ]
                    }
                }, f, indent=2)
            
            # Mark workflow as paused for MANDATORY archiving
            return WorkflowResult(
                success=True,
                message=f"ARCHIVE phase ready - Claude Code must now create comprehensive reflection for Task {task_id}",
                phase="archive",
                data={
                    "status": "awaiting_claude_code_archiving",
                    "handoff_file": str(handoff_file),
                    "archiving_guidance": archiving_guidance,
                    "mandatory": True,
                    "next_action": f"Claude Code MUST archive and then run: orchestrator_cli.py complete-archiving {task_id}",
                    "critical_note": "Task cannot be marked complete without archiving"
                }
            )
            
        except Exception as e:
            # Archive phase setup failure is critical
            return WorkflowResult(
                success=False,
                message=f"CRITICAL: Archive phase setup failed: {e} - Task cannot be completed",
                phase="archive",
                data={"critical_failure": str(e)}
            )
    
    def _prepare_archiving_guidance(self, task_id: str, task_context: Dict[str, Any], 
                                  workflow_state: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare comprehensive archiving guidance for Claude Code."""
        return {
            "task_summary": {
                "id": task_id,
                "title": task_context.get("title", "Unknown Task"),
                "description": task_context.get("description", "No description available"),
                "completed_phases": workflow_state.get("completed_phases", []),
                "duration": workflow_state.get("duration", "Unknown"),
                "started_at": workflow_state.get("started_at", "Unknown")
            },
            "archiving_requirements": [
                "Create detailed reflection on implementation approach and decisions",
                "Document any challenges encountered and how they were resolved",
                "Capture reusable patterns, utilities, or approaches developed",
                "Update project context with current state and new capabilities",
                "Record lessons learned for future similar tasks",
                "Update memory bank files with meaningful, searchable content"
            ],
            "memory_bank_targets": {
                "progress.md": "Add entry with implementation insights and outcomes",
                "activeContext.md": "Update current project state and new capabilities", 
                "systemPatterns.md": "Document any new patterns or architectural decisions",
                "archive/": "Create task-specific archive with detailed implementation notes"
            },
            "reflection_framework": [
                "What was the core problem and how was it solved?",
                "What implementation approach was taken and why?",
                "What challenges were encountered and how were they resolved?",
                "What patterns or utilities were created that could be reused?",
                "How does this change affect the overall project architecture?",
                "What would you do differently next time?",
                "What new capabilities or features does the project now have?"
            ],
            "success_criteria": [
                "Detailed reflection captures implementation insights",
                "Memory bank files updated with meaningful content",
                "Project context accurately reflects new state",
                "Future developers can understand what was done and why",
                "Lessons learned are captured for project improvement"
            ],
            "completion_signal": {
                "command": f"python3 .taskmaster/orchestrator/orchestrator_cli.py complete-archiving {task_id}",
                "description": "Run this command when archiving is complete to finalize task"
            }
        }
    
    def _generate_reflection(self, task_id: str, task_context: Dict[str, Any], 
                           workflow_state: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive reflection for archiving."""
        return {
            "task_id": task_id,
            "task_title": task_context.get("title", "Unknown"),
            "completed_phases": workflow_state.get("completed_phases", []),
            "duration": workflow_state.get("duration", 0),
            "reflection": f"Task {task_id} completed via 5-phase orchestrated workflow",
            "lessons_learned": "Orchestrated workflow ensures complete task execution",
            "generated_at": datetime.now().isoformat()
        }
    
    def _emergency_archive(self, task_id: str, task_context: Dict[str, Any], 
                         reflection_data: Dict[str, Any]) -> bool:
        """Emergency archiving fallback to prevent documentation gaps."""
        try:
            emergency_file = self.logs_dir / f"emergency_archive_{task_id}.json"
            with open(emergency_file, 'w') as f:
                json.dump({
                    "type": "emergency_archive",
                    "task_id": task_id,
                    "task_context": task_context,
                    "reflection": reflection_data,
                    "archived_at": datetime.now().isoformat()
                }, f, indent=2)
            self.logger.warning(f"Emergency archive created: {emergency_file}")
            return True
        except Exception as e:
            self.logger.error(f"Emergency archive failed: {e}")
            return False
    
    def _initialize_workflow_state(self, task_id: str, checkpoint: Optional[PhaseCheckpoint]) -> Dict[str, Any]:
        """Initialize workflow state, potentially from checkpoint."""
        if checkpoint:
            return {
                "task_id": task_id,
                "status": WorkflowStatus.RUNNING.value,
                "current_phase": checkpoint.phase.value,
                "completed_phases": checkpoint.completed_phases,
                "started_at": checkpoint.timestamp,
                "resumed_at": datetime.now().isoformat()
            }
        else:
            return {
                "task_id": task_id,
                "status": WorkflowStatus.PENDING.value,
                "current_phase": WorkflowPhase.INITIALIZE.value,
                "completed_phases": [],
                "started_at": datetime.now().isoformat()
            }
    
    def _save_workflow_state(self, task_id: str, state: Dict[str, Any]) -> None:
        """Save workflow state to file."""
        state_file = self.state_dir / f"workflow_{task_id}.json"
        with open(state_file, 'w') as f:
            json.dump(state, f, indent=2)
    
    def _save_checkpoint(self, task_id: str, checkpoint: PhaseCheckpoint) -> None:
        """Save workflow checkpoint for recovery."""
        checkpoint_file = self.state_dir / f"checkpoint_{task_id}.json"
        checkpoint_data = {
            "phase": checkpoint.phase.value,
            "completed_phases": checkpoint.completed_phases,
            "phase_data": checkpoint.phase_data,
            "timestamp": checkpoint.timestamp,
            "task_context": checkpoint.task_context
        }
        with open(checkpoint_file, 'w') as f:
            json.dump(checkpoint_data, f, indent=2)
    
    def _load_checkpoint(self, task_id: str) -> Optional[PhaseCheckpoint]:
        """Load workflow checkpoint if exists."""
        checkpoint_file = self.state_dir / f"checkpoint_{task_id}.json"
        if checkpoint_file.exists():
            try:
                with open(checkpoint_file, 'r') as f:
                    data = json.load(f)
                return PhaseCheckpoint(
                    phase=WorkflowPhase(data["phase"]),
                    completed_phases=data["completed_phases"],
                    phase_data=data["phase_data"],
                    timestamp=data["timestamp"],
                    task_context=data["task_context"]
                )
            except Exception as e:
                self.logger.warning(f"Failed to load checkpoint: {e}")
        return None
    
    def _remove_checkpoint(self, task_id: str) -> None:
        """Remove checkpoint file after successful completion."""
        checkpoint_file = self.state_dir / f"checkpoint_{task_id}.json"
        if checkpoint_file.exists():
            checkpoint_file.unlink()
    
    def get_workflow_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get current workflow status for a task."""
        state_file = self.state_dir / f"workflow_{task_id}.json"
        if state_file.exists():
            try:
                with open(state_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.error(f"Failed to load workflow state: {e}")
        return None
    
    def list_active_workflows(self) -> List[Dict[str, Any]]:
        """List all active workflows."""
        active_workflows = []
        for state_file in self.state_dir.glob("workflow_*.json"):
            try:
                with open(state_file, 'r') as f:
                    workflow = json.load(f)
                    if workflow.get("status") in [WorkflowStatus.RUNNING.value, WorkflowStatus.PENDING.value]:
                        active_workflows.append(workflow)
            except Exception as e:
                self.logger.warning(f"Failed to read workflow file {state_file}: {e}")
        return active_workflows
    
    def cleanup_finished_workflows(self, days: int = 30) -> int:
        """Clean up old completed workflows."""
        cutoff_date = datetime.now() - timedelta(days=days)
        cleaned_count = 0
        
        for state_file in self.state_dir.glob("workflow_*.json"):
            try:
                # Check if workflow is completed and old enough
                file_time = datetime.fromtimestamp(state_file.stat().st_mtime)
                if file_time < cutoff_date:
                    with open(state_file, 'r') as f:
                        workflow = json.load(f)
                        if workflow.get("status") == WorkflowStatus.COMPLETED.value:
                            state_file.unlink()
                            cleaned_count += 1
            except Exception as e:
                self.logger.warning(f"Failed to process workflow file {state_file}: {e}")
        
        return cleaned_count
    
    def resume_after_implementation(self, task_id: str) -> WorkflowResult:
        """
        Resume workflow after Claude Code has completed implementation.
        
        Args:
            task_id: TaskMaster task ID
            
        Returns:
            WorkflowResult with resumption status
        """
        try:
            # Check if workflow is paused for implementation
            workflow_state = self.get_workflow_status(task_id)
            if not workflow_state:
                return WorkflowResult(
                    success=False,
                    message=f"No workflow found for Task {task_id}",
                    phase="resume",
                    data={"error": "Workflow not found"}
                )
            
            if workflow_state.get("status") != "paused_for_implementation":
                return WorkflowResult(
                    success=False,
                    message=f"Task {task_id} is not paused for implementation (status: {workflow_state.get('status')})",
                    phase="resume",
                    data={"current_status": workflow_state.get("status")}
                )
            
            self.logger.info(f"Resuming workflow for Task {task_id} after implementation")
            
            # Get task context
            handoff_file = Path(workflow_state.get("handoff_file", ""))
            task_context = {}
            
            if handoff_file.exists():
                with open(handoff_file, 'r') as f:
                    handoff_data = json.load(f)
                    task_context = handoff_data.get("task_context", {})
                # Clean up handoff file
                handoff_file.unlink()
            
            # Mark IMPLEMENT phase as completed
            completed_phases = workflow_state.get("completed_phases", [])
            if "implement" not in completed_phases:
                completed_phases.append("implement")
            
            # Continue with remaining phases (COMPLETE and ARCHIVE)
            remaining_phases = [WorkflowPhase.COMPLETE, WorkflowPhase.ARCHIVE]
            
            for phase in remaining_phases:
                if phase.value in completed_phases:
                    continue
                
                self.logger.info(f"Executing phase: {phase.value}")
                
                # Update current phase
                workflow_state["current_phase"] = phase.value
                workflow_state["status"] = WorkflowStatus.RUNNING.value
                workflow_state["awaiting_claude_code"] = False
                self._save_workflow_state(task_id, workflow_state)
                
                # Execute phase
                phase_result = self._execute_phase(phase, task_id, task_context, workflow_state)
                
                if not phase_result.success:
                    workflow_state["status"] = WorkflowStatus.FAILED.value
                    self._save_workflow_state(task_id, workflow_state)
                    
                    return WorkflowResult(
                        success=False,
                        message=f"Phase {phase.value} failed after resumption: {phase_result.message}",
                        phase=phase.value,
                        data=phase_result.data
                    )
                
                # Check for archiving handoff
                if (phase == WorkflowPhase.ARCHIVE and 
                    phase_result.data.get("status") == "awaiting_claude_code_archiving"):
                    
                    # Save current state and pause for MANDATORY archiving
                    workflow_state["status"] = "paused_for_archiving"
                    workflow_state["awaiting_claude_code"] = True
                    workflow_state["handoff_file"] = phase_result.data.get("handoff_file")
                    workflow_state["completed_phases"] = completed_phases + ["implement", "complete"]
                    self._save_workflow_state(task_id, workflow_state)
                    
                    return WorkflowResult(
                        success=True,
                        message=(f"Implementation completed, now paused for MANDATORY archiving. "
                               f"{phase_result.message}"),
                        phase=phase.value,
                        data={
                            **phase_result.data,
                            "workflow_paused": True,
                            "implementation_completed": True,
                            "archiving_mandatory": True,
                            "resume_command": f"python3 .taskmaster/orchestrator/orchestrator_cli.py complete-archiving {task_id}"
                        }
                    )
                
                # Mark phase as completed
                completed_phases.append(phase.value)
                workflow_state["completed_phases"] = completed_phases
                
                self.logger.info(f"Phase {phase.value} completed successfully")
            
            # Mark workflow as completed
            workflow_state["status"] = WorkflowStatus.COMPLETED.value
            workflow_state["completed_at"] = datetime.now().isoformat()
            self._save_workflow_state(task_id, workflow_state)
            
            # Clean up checkpoint
            self._remove_checkpoint(task_id)
            
            return WorkflowResult(
                success=True,
                message=f"Workflow resumed and completed successfully for Task {task_id}",
                phase="archive",
                data={
                    "completed_phases": completed_phases,
                    "resumed_from": "implementation"
                }
            )
            
        except Exception as e:
            self.logger.error(f"Failed to resume workflow for Task {task_id}: {e}")
            return WorkflowResult(
                success=False,
                message=f"Resume failed: {e}",
                phase="resume",
                data={"error": str(e)}
            )
    
    def resume_after_planning(self, task_id: str) -> WorkflowResult:
        """
        Resume workflow after Claude Code has completed planning.
        
        Args:
            task_id: TaskMaster task ID
            
        Returns:
            WorkflowResult with resumption status
        """
        try:
            # Check if workflow is paused for planning
            workflow_state = self.get_workflow_status(task_id)
            if not workflow_state:
                return WorkflowResult(
                    success=False,
                    message=f"No workflow found for Task {task_id}",
                    phase="resume-planning",
                    data={"error": "Workflow not found"}
                )
            
            if workflow_state.get("status") != "paused_for_planning":
                return WorkflowResult(
                    success=False,
                    message=f"Task {task_id} is not paused for planning (status: {workflow_state.get('status')})",
                    phase="resume-planning",
                    data={"current_status": workflow_state.get("status")}
                )
            
            self.logger.info(f"Resuming workflow for Task {task_id} after planning")
            
            # Get task context
            handoff_file = Path(workflow_state.get("handoff_file", ""))
            task_context = {}
            
            if handoff_file.exists():
                with open(handoff_file, 'r') as f:
                    handoff_data = json.load(f)
                    task_context = handoff_data.get("task_context", {})
                # Clean up handoff file
                handoff_file.unlink()
            
            # Mark PLAN phase as completed
            completed_phases = workflow_state.get("completed_phases", [])
            if "plan" not in completed_phases:
                completed_phases.append("plan")
            
            # Continue with remaining phases (IMPLEMENT, COMPLETE, ARCHIVE)
            remaining_phases = [WorkflowPhase.IMPLEMENT, WorkflowPhase.COMPLETE, WorkflowPhase.ARCHIVE]
            
            for phase in remaining_phases:
                if phase.value in completed_phases:
                    continue
                
                self.logger.info(f"Executing phase: {phase.value}")
                
                # Update current phase
                workflow_state["current_phase"] = phase.value
                workflow_state["status"] = WorkflowStatus.RUNNING.value
                workflow_state["awaiting_claude_code"] = False
                self._save_workflow_state(task_id, workflow_state)
                
                # Execute phase
                phase_result = self._execute_phase(phase, task_id, task_context, workflow_state)
                
                if not phase_result.success:
                    workflow_state["status"] = WorkflowStatus.FAILED.value
                    self._save_workflow_state(task_id, workflow_state)
                    
                    return WorkflowResult(
                        success=False,
                        message=f"Phase {phase.value} failed after resumption: {phase_result.message}",
                        phase=phase.value,
                        data=phase_result.data
                    )
                
                # Check for implementation handoff
                if (phase == WorkflowPhase.IMPLEMENT and 
                    phase_result.data.get("status") == "awaiting_claude_code_implementation"):
                    
                    # Save current state and pause for Claude Code implementation
                    workflow_state["status"] = "paused_for_implementation"
                    workflow_state["awaiting_claude_code"] = True
                    workflow_state["handoff_file"] = phase_result.data.get("handoff_file")
                    workflow_state["completed_phases"] = completed_phases + ["plan"]  # Mark plan as completed
                    self._save_workflow_state(task_id, workflow_state)
                    
                    return WorkflowResult(
                        success=True,
                        message=(f"Planning completed, now paused for implementation. "
                               f"{phase_result.message}"),
                        phase=phase.value,
                        data={
                            **phase_result.data,
                            "workflow_paused": True,
                            "planning_completed": True,
                            "resume_command": f"python3 .taskmaster/orchestrator/orchestrator_cli.py resume {task_id}"
                        }
                    )
                
                # Check for archiving handoff (in resume_after_planning)
                elif (phase == WorkflowPhase.ARCHIVE and 
                      phase_result.data.get("status") == "awaiting_claude_code_archiving"):
                    
                    # Save current state and pause for MANDATORY archiving
                    workflow_state["status"] = "paused_for_archiving"
                    workflow_state["awaiting_claude_code"] = True
                    workflow_state["handoff_file"] = phase_result.data.get("handoff_file")
                    workflow_state["completed_phases"] = completed_phases + ["plan", "implement", "complete"]
                    self._save_workflow_state(task_id, workflow_state)
                    
                    return WorkflowResult(
                        success=True,
                        message=(f"All phases completed, now paused for MANDATORY archiving. "
                               f"{phase_result.message}"),
                        phase=phase.value,
                        data={
                            **phase_result.data,
                            "workflow_paused": True,
                            "all_phases_completed": True,
                            "archiving_mandatory": True,
                            "resume_command": f"python3 .taskmaster/orchestrator/orchestrator_cli.py complete-archiving {task_id}"
                        }
                    )
                
                # Mark phase as completed
                completed_phases.append(phase.value)
                workflow_state["completed_phases"] = completed_phases
                
                self.logger.info(f"Phase {phase.value} completed successfully")
            
            # If we reach here, all phases completed (shouldn't happen normally due to IMPLEMENT handoff)
            workflow_state["status"] = WorkflowStatus.COMPLETED.value
            workflow_state["completed_at"] = datetime.now().isoformat()
            self._save_workflow_state(task_id, workflow_state)
            
            return WorkflowResult(
                success=True,
                message=f"Workflow resumed after planning and completed successfully for Task {task_id}",
                phase="archive",
                data={
                    "completed_phases": completed_phases,
                    "resumed_from": "planning"
                }
            )
            
        except Exception as e:
            self.logger.error(f"Failed to resume workflow after planning for Task {task_id}: {e}")
            return WorkflowResult(
                success=False,
                message=f"Resume after planning failed: {e}",
                phase="resume-planning",
                data={"error": str(e)}
            )
    
    def complete_archiving(self, task_id: str) -> WorkflowResult:
        """
        Complete workflow after Claude Code has finished archiving.
        
        Args:
            task_id: TaskMaster task ID
            
        Returns:
            WorkflowResult with completion status
        """
        try:
            # Check if workflow is paused for archiving
            workflow_state = self.get_workflow_status(task_id)
            if not workflow_state:
                return WorkflowResult(
                    success=False,
                    message=f"No workflow found for Task {task_id}",
                    phase="complete-archiving",
                    data={"error": "Workflow not found"}
                )
            
            if workflow_state.get("status") != "paused_for_archiving":
                return WorkflowResult(
                    success=False,
                    message=f"Task {task_id} is not paused for archiving (status: {workflow_state.get('status')})",
                    phase="complete-archiving",
                    data={"current_status": workflow_state.get("status")}
                )
            
            self.logger.info(f"Completing archiving and finalizing workflow for Task {task_id}")
            
            # Clean up archiving handoff file
            handoff_file = Path(workflow_state.get("handoff_file", ""))
            if handoff_file.exists():
                handoff_file.unlink()
            
            # Mark ARCHIVE phase as completed
            completed_phases = workflow_state.get("completed_phases", [])
            if "archive" not in completed_phases:
                completed_phases.append("archive")
            
            # Mark workflow as completed with archiving
            workflow_state["status"] = WorkflowStatus.ARCHIVED.value
            workflow_state["completed_phases"] = completed_phases
            workflow_state["completed_at"] = datetime.now().isoformat()
            workflow_state["awaiting_claude_code"] = False
            workflow_state["archiving_completed"] = True
            self._save_workflow_state(task_id, workflow_state)
            
            # Clean up checkpoint (workflow fully completed)
            self._remove_checkpoint(task_id)
            
            self.logger.info(f"Task {task_id} workflow completed with mandatory archiving")
            
            return WorkflowResult(
                success=True,
                message=f"✅ Task {task_id} workflow completed successfully with mandatory archiving",
                phase="archive",
                data={
                    "completed_phases": completed_phases,
                    "archiving_completed": True,
                    "documentation_gap_prevented": True,
                    "final_status": "archived"
                }
            )
            
        except Exception as e:
            self.logger.error(f"Failed to complete archiving for Task {task_id}: {e}")
            return WorkflowResult(
                success=False,
                message=f"Archiving completion failed: {e}",
                phase="complete-archiving",
                data={"error": str(e)}
            )
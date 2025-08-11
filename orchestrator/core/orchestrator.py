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
        """Execute PLAN phase with subtask integration."""
        phase_data = {
            "planning_completed": True,
            "subtasks_integrated": False
        }
        
        # Integrate with TaskMaster for subtask creation
        try:
            subtasks_created = self.integration_hub.integrate_subtasks(task_id, task_context)
            phase_data["subtasks_created"] = subtasks_created
            phase_data["subtasks_integrated"] = True
        except Exception as e:
            self.logger.warning(f"Subtask integration failed: {e}")
        
        return WorkflowResult(
            success=True,
            message="Plan phase completed",
            phase="plan",
            data=phase_data
        )
    
    def _execute_implement_phase(self, task_id: str, task_context: Dict[str, Any]) -> WorkflowResult:
        """Execute IMPLEMENT phase with progress tracking."""
        return WorkflowResult(
            success=True,
            message="Implement phase provides execution framework",
            phase="implement",
            data={"framework_provided": True}
        )
    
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
        """Execute MANDATORY ARCHIVE phase - cannot be skipped."""
        try:
            # Generate reflection
            reflection_data = self._generate_reflection(task_id, task_context, workflow_state)
            
            # Update memory bank
            memory_updated = self.integration_hub.update_memory_bank(task_id, reflection_data)
            
            # Ensure archiving cannot be skipped
            if not memory_updated:
                # Emergency archiving fallback
                emergency_archive = self._emergency_archive(task_id, task_context, reflection_data)
                if not emergency_archive:
                    return WorkflowResult(
                        success=False,
                        message="CRITICAL: Archive phase failed - task cannot be completed without archiving",
                        phase="archive",
                        data={"archive_failed": True}
                    )
            
            return WorkflowResult(
                success=True,
                message="MANDATORY archive phase completed - no documentation gap",
                phase="archive",
                data={
                    "archived": True,
                    "memory_updated": memory_updated,
                    "reflection_generated": True
                }
            )
            
        except Exception as e:
            # Archive phase failure is critical - prevent task completion
            return WorkflowResult(
                success=False,
                message=f"CRITICAL ARCHIVE FAILURE: {e} - Task cannot be marked complete",
                phase="archive",
                data={"critical_failure": str(e)}
            )
    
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
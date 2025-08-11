"""
Workflow Engine for TaskMaster Orchestrator - Executes the 5-phase streamlined workflow
"""

import json
import logging
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Import phase implementations
from ..phases.initialize import InitializePhase
from ..phases.plan import PlanPhase
from ..phases.implement import ImplementPhase
from ..phases.complete import CompletePhase
from ..phases.archive import ArchivePhase


class OrchestrationResult:
    """Result of a workflow phase execution."""
    
    def __init__(self, success: bool, phase: str, message: str, 
                 task_id: Optional[str] = None, data: Optional[Dict[str, Any]] = None):
        self.success = success
        self.phase = phase
        self.message = message
        self.task_id = task_id
        self.data = data or {}
        self.timestamp = datetime.now().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "phase": self.phase,
            "message": self.message,
            "task_id": self.task_id,
            "data": self.data,
            "timestamp": self.timestamp
        }


class WorkflowEngine:
    """
    Executes the 5-phase streamlined workflow for TaskMaster tasks.
    
    Each phase is implemented as a separate module in the phases/ directory:
    - INITIALIZE: Setup + complexity assessment + Sara context enrichment  
    - PLAN: Create implementation plan + integrate subtasks into TaskMaster
    - IMPLEMENT: Execute work with automatic progress tracking
    - COMPLETE: Validation + status updates + subtask completion
    - ARCHIVE: Mandatory reflection + archiving + memory bank updates
    """
    
    def __init__(self, project_root: Path):
        """
        Initialize workflow engine.
        
        Args:
            project_root: Project root directory
        """
        self.project_root = Path(project_root)
        self.taskmaster_dir = self.project_root / ".taskmaster"
        self.logger = logging.getLogger(__name__)
        
        # Initialize phase implementations
        self.phases = {
            "initialize": InitializePhase(project_root),
            "plan": PlanPhase(project_root),
            "implement": ImplementPhase(project_root),
            "complete": CompletePhase(project_root),
            "archive": ArchivePhase(project_root)
        }
        
        self.logger.info("WorkflowEngine initialized with all 5 phases")
    
    def execute_initialize_phase(self, task_id: str, workflow_state: Dict[str, Any], 
                                sara_context: Optional[Dict[str, Any]] = None) -> OrchestrationResult:
        """
        Execute INITIALIZE phase: Setup + complexity assessment + Sara context enrichment.
        
        Args:
            task_id: TaskMaster task ID
            workflow_state: Current workflow state
            sara_context: Context from Sara Engine (optional)
            
        Returns:
            OrchestrationResult with phase execution status
        """
        try:
            self.logger.info(f"=8 Executing INITIALIZE phase for Task {task_id}")
            
            phase_result = self.phases["initialize"].execute(
                task_id=task_id,
                workflow_state=workflow_state,
                sara_context=sara_context
            )
            
            if phase_result.success:
                self.logger.info(f" INITIALIZE phase completed for Task {task_id}")
            else:
                self.logger.error(f"L INITIALIZE phase failed for Task {task_id}: {phase_result.message}")
            
            return phase_result
            
        except Exception as e:
            error_msg = f"INITIALIZE phase execution failed: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            
            return OrchestrationResult(
                success=False,
                phase="initialize", 
                message=error_msg,
                task_id=task_id
            )
    
    def execute_plan_phase(self, task_id: str, workflow_state: Dict[str, Any],
                          sara_context: Optional[Dict[str, Any]] = None) -> OrchestrationResult:
        """
        Execute PLAN phase: Create implementation plan + integrate subtasks into TaskMaster.
        
        Args:
            task_id: TaskMaster task ID
            workflow_state: Current workflow state
            sara_context: Context from Sara Engine (optional)
            
        Returns:
            OrchestrationResult with phase execution status
        """
        try:
            self.logger.info(f"=8 Executing PLAN phase for Task {task_id}")
            
            phase_result = self.phases["plan"].execute(
                task_id=task_id,
                workflow_state=workflow_state,
                sara_context=sara_context
            )
            
            if phase_result.success:
                self.logger.info(f" PLAN phase completed for Task {task_id}")
                # Update workflow state with planning results
                workflow_state.update(phase_result.data.get("state_updates", {}))
            else:
                self.logger.error(f"L PLAN phase failed for Task {task_id}: {phase_result.message}")
            
            return phase_result
            
        except Exception as e:
            error_msg = f"PLAN phase execution failed: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            
            return OrchestrationResult(
                success=False,
                phase="plan",
                message=error_msg,
                task_id=task_id
            )
    
    def execute_implement_phase(self, task_id: str, workflow_state: Dict[str, Any],
                               sara_context: Optional[Dict[str, Any]] = None) -> OrchestrationResult:
        """
        Execute IMPLEMENT phase: Execute work with automatic progress tracking.
        
        Args:
            task_id: TaskMaster task ID  
            workflow_state: Current workflow state
            sara_context: Context from Sara Engine (optional)
            
        Returns:
            OrchestrationResult with phase execution status
        """
        try:
            self.logger.info(f"=8 Executing IMPLEMENT phase for Task {task_id}")
            
            phase_result = self.phases["implement"].execute(
                task_id=task_id,
                workflow_state=workflow_state,
                sara_context=sara_context
            )
            
            if phase_result.success:
                self.logger.info(f" IMPLEMENT phase completed for Task {task_id}")
                # Update workflow state with implementation results
                workflow_state.update(phase_result.data.get("state_updates", {}))
            else:
                self.logger.error(f"L IMPLEMENT phase failed for Task {task_id}: {phase_result.message}")
            
            return phase_result
            
        except Exception as e:
            error_msg = f"IMPLEMENT phase execution failed: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            
            return OrchestrationResult(
                success=False,
                phase="implement",
                message=error_msg,
                task_id=task_id
            )
    
    def execute_complete_phase(self, task_id: str, workflow_state: Dict[str, Any],
                              sara_context: Optional[Dict[str, Any]] = None) -> OrchestrationResult:
        """
        Execute COMPLETE phase: Validation + status updates + subtask completion.
        
        Args:
            task_id: TaskMaster task ID
            workflow_state: Current workflow state  
            sara_context: Context from Sara Engine (optional)
            
        Returns:
            OrchestrationResult with phase execution status
        """
        try:
            self.logger.info(f"=8 Executing COMPLETE phase for Task {task_id}")
            
            phase_result = self.phases["complete"].execute(
                task_id=task_id,
                workflow_state=workflow_state,
                sara_context=sara_context
            )
            
            if phase_result.success:
                self.logger.info(f" COMPLETE phase completed for Task {task_id}")
                # Update workflow state with completion results
                workflow_state.update(phase_result.data.get("state_updates", {}))
            else:
                self.logger.error(f"L COMPLETE phase failed for Task {task_id}: {phase_result.message}")
            
            return phase_result
            
        except Exception as e:
            error_msg = f"COMPLETE phase execution failed: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            
            return OrchestrationResult(
                success=False,
                phase="complete",
                message=error_msg,
                task_id=task_id
            )
    
    def execute_archive_phase(self, task_id: str, workflow_state: Dict[str, Any],
                             sara_context: Optional[Dict[str, Any]] = None) -> OrchestrationResult:
        """
        Execute ARCHIVE phase: Mandatory reflection + archiving + memory bank updates.
        
        Args:
            task_id: TaskMaster task ID
            workflow_state: Current workflow state
            sara_context: Context from Sara Engine (optional)
            
        Returns:
            OrchestrationResult with phase execution status
        """
        try:
            self.logger.info(f"=8 Executing ARCHIVE phase for Task {task_id}")
            
            phase_result = self.phases["archive"].execute(
                task_id=task_id,
                workflow_state=workflow_state,
                sara_context=sara_context
            )
            
            if phase_result.success:
                self.logger.info(f" ARCHIVE phase completed for Task {task_id}")
                # Mark workflow as fully complete in state
                workflow_state["archived_at"] = datetime.now().isoformat()
                workflow_state["fully_complete"] = True
            else:
                self.logger.error(f"L ARCHIVE phase failed for Task {task_id}: {phase_result.message}")
            
            return phase_result
            
        except Exception as e:
            error_msg = f"ARCHIVE phase execution failed: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            
            return OrchestrationResult(
                success=False,
                phase="archive",
                message=error_msg,
                task_id=task_id
            )
    
    def validate_phase_prerequisites(self, phase: str, workflow_state: Dict[str, Any]) -> bool:
        """
        Validate that prerequisites for a phase are met.
        
        Args:
            phase: Phase name to validate
            workflow_state: Current workflow state
            
        Returns:
            True if prerequisites are met
        """
        completed_phases = workflow_state.get("completed_phases", [])
        
        prerequisites = {
            "initialize": [],
            "plan": ["initialize"],
            "implement": ["initialize", "plan"], 
            "complete": ["initialize", "plan", "implement"],
            "archive": ["initialize", "plan", "implement", "complete"]
        }
        
        required = prerequisites.get(phase, [])
        
        for req_phase in required:
            if req_phase not in completed_phases:
                self.logger.error(f"Phase {phase} requires {req_phase} to be completed first")
                return False
        
        return True
    
    def get_phase_progress(self, workflow_state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get current phase progress summary.
        
        Args:
            workflow_state: Current workflow state
            
        Returns:
            Progress summary dictionary
        """
        completed_phases = workflow_state.get("completed_phases", [])
        current_phase = workflow_state.get("current_phase", "initialize")
        
        all_phases = ["initialize", "plan", "implement", "complete", "archive"]
        
        progress = {
            "current_phase": current_phase,
            "completed_phases": completed_phases,
            "total_phases": len(all_phases),
            "completed_count": len(completed_phases),
            "percentage": round((len(completed_phases) / len(all_phases)) * 100, 1),
            "remaining_phases": [p for p in all_phases if p not in completed_phases]
        }
        
        return progress
    
    def create_workflow_log(self, task_id: str, workflow_state: Dict[str, Any]) -> Path:
        """
        Create a comprehensive workflow log file.
        
        Args:
            task_id: TaskMaster task ID
            workflow_state: Current workflow state
            
        Returns:
            Path to created log file
        """
        logs_dir = self.taskmaster_dir / "orchestrator" / "logs"
        logs_dir.mkdir(parents=True, exist_ok=True)
        
        log_file = logs_dir / f"workflow-{task_id}-summary.md"
        
        progress = self.get_phase_progress(workflow_state)
        
        with open(log_file, 'w') as f:
            f.write(f"# Task {task_id} Orchestrated Workflow Summary\n\n")
            f.write(f"**Generated:** {datetime.now().isoformat()}\n")
            f.write(f"**Status:** {workflow_state.get('status', 'active')}\n")
            f.write(f"**Current Phase:** {progress['current_phase']}\n")
            f.write(f"**Progress:** {progress['completed_count']}/{progress['total_phases']} ({progress['percentage']}%)\n\n")
            
            f.write("## Timeline\n\n")
            f.write(f"- **Started:** {workflow_state.get('started_at', 'N/A')}\n")
            f.write(f"- **Last Updated:** {workflow_state.get('last_updated', 'N/A')}\n")
            if workflow_state.get("completed_at"):
                f.write(f"- **Completed:** {workflow_state.get('completed_at')}\n")
            f.write("\n")
            
            f.write("## Phase Results\n\n")
            phase_results = workflow_state.get("phase_results", {})
            
            for phase_name in ["initialize", "plan", "implement", "complete", "archive"]:
                status = " Completed" if phase_name in progress["completed_phases"] else "ó Pending"
                f.write(f"### {phase_name.upper()} Phase - {status}\n\n")
                
                if phase_name in phase_results:
                    result = phase_results[phase_name]
                    f.write(f"- **Success:** {result.get('success', False)}\n")
                    f.write(f"- **Message:** {result.get('message', 'N/A')}\n")
                    f.write(f"- **Timestamp:** {result.get('timestamp', 'N/A')}\n")
                    if result.get("data"):
                        f.write(f"- **Data:** Available\n")
                else:
                    f.write("- *Phase not yet executed*\n")
                f.write("\n")
            
            f.write("## Raw State\n\n")
            f.write("```json\n")
            f.write(json.dumps(workflow_state, indent=2))
            f.write("\n```\n")
        
        self.logger.info(f"Workflow log created: {log_file}")
        return log_file
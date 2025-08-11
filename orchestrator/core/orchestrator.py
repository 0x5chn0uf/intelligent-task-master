"""
TaskMaster Orchestrator - Main orchestration class with state machine pattern
"""

import json
import logging
import os
import sys
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

# Add TaskMaster project root to sys.path for imports
project_root = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from .state_manager import StateManager
from .workflow_engine import WorkflowEngine
from .integration_hub import IntegrationHub
from .sara_enrichment import SaraEnrichment


class WorkflowPhase(Enum):
    """Workflow phases in the 5-step streamlined process."""
    INITIALIZE = "initialize"
    PLAN = "plan" 
    IMPLEMENT = "implement"
    COMPLETE = "complete"
    ARCHIVE = "archive"
    FINISHED = "finished"


class OrchestrationResult:
    """Result of orchestration execution."""
    
    def __init__(self, success: bool, phase: WorkflowPhase, message: str, 
                 task_id: Optional[str] = None, data: Optional[Dict[str, Any]] = None):
        self.success = success
        self.phase = phase
        self.message = message
        self.task_id = task_id
        self.data = data or {}
        self.timestamp = datetime.now().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary for logging."""
        return {
            "success": self.success,
            "phase": self.phase.value,
            "message": self.message,
            "task_id": self.task_id,
            "data": self.data,
            "timestamp": self.timestamp
        }


class TaskOrchestrator:
    """
    Main TaskMaster orchestrator implementing streamlined 5-phase workflow.
    
    Phases:
    1. INITIALIZE - Setup + complexity assessment + Sara context enrichment
    2. PLAN - Create implementation plan + integrate subtasks into TaskMaster
    3. IMPLEMENT - Execute work with automatic progress tracking
    4. COMPLETE - Validation + status updates + subtask completion
    5. ARCHIVE - Mandatory reflection + archiving + memory bank updates
    """
    
    def __init__(self, project_root: Optional[Path] = None, 
                 enable_sara: bool = True, 
                 log_level: str = "INFO"):
        """
        Initialize the TaskMaster orchestrator.
        
        Args:
            project_root: Project root directory (defaults to detected project root)
            enable_sara: Whether to enable Sara Engine integration for context enrichment
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        """
        self.project_root = project_root or self._detect_project_root()
        self.taskmaster_dir = self.project_root / ".taskmaster"
        self.orchestrator_dir = self.taskmaster_dir / "orchestrator"
        self.logs_dir = self.orchestrator_dir / "logs"
        
        # Ensure directories exist
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        (self.orchestrator_dir / "state").mkdir(parents=True, exist_ok=True)
        
        # Initialize logging
        self._setup_logging(log_level)
        self.logger = logging.getLogger(__name__)
        
        # Initialize core components
        self.state_manager = StateManager(self.orchestrator_dir / "state")
        self.workflow_engine = WorkflowEngine(self.project_root)
        self.integration_hub = IntegrationHub(self.project_root)
        
        # Sara enrichment (optional)
        self.sara_enrichment = None
        if enable_sara:
            try:
                self.sara_enrichment = SaraEnrichment(self.project_root)
                self.logger.info("Sara Engine integration enabled for context enrichment")
            except Exception as e:
                self.logger.warning(f"Sara Engine integration failed, continuing without: {e}")
        
        self.logger.info(f"TaskMaster Orchestrator initialized for project: {self.project_root}")
    
    def _detect_project_root(self) -> Path:
        """Detect project root by looking for .taskmaster directory."""
        current = Path.cwd()
        while current != current.parent:
            if (current / ".taskmaster").exists():
                return current
            current = current.parent
        
        # Fallback to current directory
        return Path.cwd()
    
    def _setup_logging(self, level: str) -> None:
        """Setup logging configuration."""
        log_level = getattr(logging, level.upper(), logging.INFO)
        logging.basicConfig(
            level=log_level,
            format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler(self.logs_dir / "orchestrator.log")
            ]
        )
    
    def run_task_workflow(self, task_id: Union[str, int], 
                         resume: bool = True) -> OrchestrationResult:
        """
        Run the complete 5-phase workflow for a task.
        
        Args:
            task_id: TaskMaster task ID to process
            resume: Whether to resume from last checkpoint if workflow was interrupted
            
        Returns:
            OrchestrationResult with success status and details
        """
        task_id = str(task_id)
        self.logger.info(f"=€ Starting orchestrated workflow for Task {task_id}")
        
        try:
            # Load or create workflow state
            if resume and self.state_manager.has_state(task_id):
                state = self.state_manager.load_state(task_id)
                current_phase = WorkflowPhase(state.get("current_phase", "initialize"))
                self.logger.info(f"= Resuming Task {task_id} from phase: {current_phase.value}")
            else:
                current_phase = WorkflowPhase.INITIALIZE
                state = {
                    "task_id": task_id,
                    "started_at": datetime.now().isoformat(),
                    "current_phase": current_phase.value,
                    "completed_phases": [],
                    "phase_results": {}
                }
                self.state_manager.save_state(task_id, state)
                self.logger.info(f"<• Starting new workflow for Task {task_id}")
            
            # Execute workflow phases
            while current_phase != WorkflowPhase.FINISHED:
                self.logger.info(f"=8 Executing phase: {current_phase.value}")
                
                # Execute current phase
                result = self._execute_phase(task_id, current_phase, state)
                
                if not result.success:
                    self.logger.error(f"L Phase {current_phase.value} failed: {result.message}")
                    return result
                
                # Update state with phase completion
                state["completed_phases"].append(current_phase.value)
                state["phase_results"][current_phase.value] = result.to_dict()
                
                # Move to next phase
                current_phase = self._get_next_phase(current_phase)
                state["current_phase"] = current_phase.value
                self.state_manager.save_state(task_id, state)
                
                self.logger.info(f" Phase {result.phase.value} completed successfully")
            
            # Mark workflow as finished
            state["completed_at"] = datetime.now().isoformat()
            state["status"] = "finished"
            self.state_manager.save_state(task_id, state)
            
            success_result = OrchestrationResult(
                success=True,
                phase=WorkflowPhase.FINISHED,
                message=f"Task {task_id} workflow completed successfully through all 5 phases",
                task_id=task_id,
                data={"completed_phases": state["completed_phases"]}
            )
            
            self.logger.info(f"<¯ Task {task_id} orchestration completed successfully!")
            return success_result
            
        except Exception as e:
            error_msg = f"Orchestration failed for Task {task_id}: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            
            return OrchestrationResult(
                success=False,
                phase=current_phase if 'current_phase' in locals() else WorkflowPhase.INITIALIZE,
                message=error_msg,
                task_id=task_id
            )
    
    def _execute_phase(self, task_id: str, phase: WorkflowPhase, 
                      state: Dict[str, Any]) -> OrchestrationResult:
        """Execute a specific workflow phase."""
        phase_map = {
            WorkflowPhase.INITIALIZE: self.workflow_engine.execute_initialize_phase,
            WorkflowPhase.PLAN: self.workflow_engine.execute_plan_phase,
            WorkflowPhase.IMPLEMENT: self.workflow_engine.execute_implement_phase,
            WorkflowPhase.COMPLETE: self.workflow_engine.execute_complete_phase,
            WorkflowPhase.ARCHIVE: self.workflow_engine.execute_archive_phase,
        }
        
        phase_executor = phase_map.get(phase)
        if not phase_executor:
            raise ValueError(f"Unknown phase: {phase}")
        
        # Execute phase with Sara enrichment context if available
        sara_context = None
        if self.sara_enrichment and phase in [WorkflowPhase.INITIALIZE, WorkflowPhase.PLAN]:
            try:
                sara_context = self.sara_enrichment.get_task_context(task_id)
            except Exception as e:
                self.logger.warning(f"Sara context enrichment failed for {phase.value}: {e}")
        
        return phase_executor(task_id, state, sara_context)
    
    def _get_next_phase(self, current_phase: WorkflowPhase) -> WorkflowPhase:
        """Get the next phase in the workflow."""
        phase_order = [
            WorkflowPhase.INITIALIZE,
            WorkflowPhase.PLAN,
            WorkflowPhase.IMPLEMENT,
            WorkflowPhase.COMPLETE,
            WorkflowPhase.ARCHIVE,
            WorkflowPhase.FINISHED
        ]
        
        try:
            current_index = phase_order.index(current_phase)
            return phase_order[current_index + 1]
        except (ValueError, IndexError):
            return WorkflowPhase.FINISHED
    
    def get_workflow_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get current workflow status for a task."""
        return self.state_manager.load_state(task_id)
    
    def list_active_workflows(self) -> List[Dict[str, Any]]:
        """List all active (incomplete) workflows."""
        return self.state_manager.list_active_states()
    
    def cleanup_finished_workflows(self, older_than_days: int = 30) -> int:
        """Clean up finished workflow states older than specified days."""
        return self.state_manager.cleanup_old_states(older_than_days)
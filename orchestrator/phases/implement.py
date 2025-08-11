"""
IMPLEMENT Phase Implementation - Execute work with automatic progress tracking
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from ..core.integration_hub import IntegrationHub


class OrchestrationResult:
    """Result of phase execution."""
    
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


class ImplementPhase:
    """
    IMPLEMENT phase implementation.
    
    Responsibilities:
    1. Set task status to in-progress in TaskMaster
    2. Track implementation progress through subtasks
    3. Monitor workflow execution and log progress
    4. Handle implementation checkpoints and validation
    5. Support iterative implementation cycles
    6. Maintain progress visibility in memory bank
    """
    
    def __init__(self, project_root: Path):
        """
        Initialize the IMPLEMENT phase.
        
        Args:
            project_root: Project root directory
        """
        self.project_root = Path(project_root)
        self.taskmaster_dir = self.project_root / ".taskmaster"
        self.orchestrator_dir = self.taskmaster_dir / "orchestrator"
        self.logger = logging.getLogger(__name__)
        
        # Initialize integration hub
        self.integration_hub = IntegrationHub(project_root)
        
        self.logger.info("IMPLEMENT phase initialized")
    
    def execute(self, task_id: str, workflow_state: Dict[str, Any], 
               sara_context: Optional[Dict[str, Any]] = None) -> OrchestrationResult:
        """
        Execute the IMPLEMENT phase.
        
        Args:
            task_id: TaskMaster task ID
            workflow_state: Current workflow state
            sara_context: Context from Sara Engine (optional)
            
        Returns:
            OrchestrationResult with phase execution status
        """
        try:
            self.logger.info(f"¡ Starting IMPLEMENT phase for Task {task_id}")
            
            # Get planning data from workflow state
            implementation_plan = workflow_state.get("implementation_plan", {})
            subtasks = workflow_state.get("subtasks", [])
            
            # Initialize phase data
            phase_data = {
                "task_id": task_id,
                "started_at": datetime.now().isoformat(),
                "steps_completed": [],
                "errors": [],
                "implementation_cycles": []
            }
            
            # Step 1: Set task status to in-progress
            self.logger.info(f"= Step 1: Setting Task {task_id} to in-progress")
            status_update = self.integration_hub.update_task_status(task_id, "in-progress")
            phase_data["task_status_updated"] = status_update
            phase_data["steps_completed"].append("update_task_status")
            
            if status_update:
                self.logger.info(f" Task {task_id} status set to in-progress")
            else:
                self.logger.warning(f"  Failed to update task status, continuing...")
            
            # Step 2: Initialize implementation tracking
            self.logger.info(f"= Step 2: Initializing implementation tracking")
            tracking_init = self._initialize_implementation_tracking(
                task_id, implementation_plan, subtasks
            )
            phase_data["tracking_initialization"] = tracking_init
            phase_data["steps_completed"].append("initialize_tracking")
            
            self.logger.info(f"=Ê Implementation tracking initialized for {len(subtasks)} subtasks")
            
            # Step 3: Create implementation guidance reminder
            self.logger.info(f"= Step 3: Creating implementation guidance")
            guidance_reminder = self._create_implementation_guidance_reminder(
                workflow_state.get("implementation_guidance", {}),
                implementation_plan
            )
            phase_data["guidance_reminder"] = guidance_reminder
            phase_data["steps_completed"].append("create_guidance_reminder")
            
            # Step 4: Set up progress monitoring
            self.logger.info(f"= Step 4: Setting up progress monitoring")
            progress_monitoring = self._setup_progress_monitoring(task_id, subtasks)
            phase_data["progress_monitoring"] = progress_monitoring
            phase_data["steps_completed"].append("setup_progress_monitoring")
            
            # Step 5: Prepare for iterative implementation
            self.logger.info(f"= Step 5: Preparing iterative implementation framework")
            iterative_framework = self._prepare_iterative_framework(
                task_id, implementation_plan, subtasks
            )
            phase_data["iterative_framework"] = iterative_framework
            phase_data["steps_completed"].append("prepare_iterative_framework")
            
            # Step 6: Update workflow logs with implementation start
            self.logger.info(f"= Step 6: Updating workflow logs")
            log_update = self._update_workflow_logs_implementation_start(
                task_id, workflow_state, phase_data
            )
            phase_data["log_update"] = log_update
            phase_data["steps_completed"].append("update_workflow_logs")
            
            # Note: The actual implementation work is done by Claude Code outside the orchestrator
            # This phase sets up the framework and monitoring for implementation
            
            # Prepare state updates for orchestrator
            state_updates = {
                "implementation_started": True,
                "task_status": "in-progress",
                "implementation_tracking": tracking_init,
                "progress_monitoring": progress_monitoring,
                "implementation_started_at": phase_data["started_at"]
            }
            
            phase_data["state_updates"] = state_updates
            phase_data["completed_at"] = datetime.now().isoformat()
            
            success_message = (
                f"IMPLEMENT phase setup completed for Task {task_id} - "
                f"Framework established for {len(subtasks)} subtasks implementation"
            )
            
            self.logger.info(f" {success_message}")
            
            return OrchestrationResult(
                success=True,
                phase="implement",
                message=success_message,
                task_id=task_id,
                data=phase_data
            )
            
        except Exception as e:
            error_msg = f"IMPLEMENT phase failed for Task {task_id}: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            
            return OrchestrationResult(
                success=False,
                phase="implement",
                message=error_msg,
                task_id=task_id,
                data={"error": str(e), "task_id": task_id}
            )
    
    def _initialize_implementation_tracking(self, task_id: str, 
                                          implementation_plan: Dict[str, Any],
                                          subtasks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Initialize implementation progress tracking.
        
        Args:
            task_id: TaskMaster task ID
            implementation_plan: Implementation plan from PLAN phase
            subtasks: Subtasks to track
            
        Returns:
            Tracking initialization result
        """
        tracking = {
            "task_id": task_id,
            "initialized_at": datetime.now().isoformat(),
            "total_subtasks": len(subtasks),
            "subtask_progress": {},
            "high_level_goals": {},
            "components_affected": {}
        }
        
        # Initialize subtask tracking
        for i, subtask in enumerate(subtasks):
            subtask_id = f"{task_id}.{i+1}"
            tracking["subtask_progress"][subtask_id] = {
                "title": subtask.get("title", "Unknown"),
                "status": "pending",
                "estimated_duration": subtask.get("estimated_duration", "Unknown"),
                "started_at": None,
                "completed_at": None,
                "notes": []
            }
        
        # Initialize high-level goals tracking
        for goal in implementation_plan.get("high_level_goals", []):
            goal_title = goal.get("goal", "Unknown")
            tracking["high_level_goals"][goal_title] = {
                "status": "pending",
                "priority": goal.get("priority", "medium"),
                "progress_notes": []
            }
        
        # Initialize components tracking
        for component in implementation_plan.get("components_affected", []):
            component_name = f"{component.get('layer', 'Unknown')}/{component.get('component', 'Unknown')}"
            tracking["components_affected"][component_name] = {
                "status": "pending",
                "modifications": [],
                "files_affected": []
            }
        
        return tracking
    
    def _create_implementation_guidance_reminder(self, implementation_guidance: Dict[str, Any],
                                               implementation_plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create implementation guidance reminder for the developer.
        
        Args:
            implementation_guidance: Implementation guidance from PLAN phase
            implementation_plan: Implementation plan
            
        Returns:
            Guidance reminder dictionary
        """
        reminder = {
            "overview": implementation_guidance.get("overview", "Implementation guidance not available"),
            "key_reminders": [],
            "implementation_checklist": [],
            "success_criteria": implementation_guidance.get("success_validation", [])
        }
        
        # Key reminders from guidance and plan
        reminder["key_reminders"] = implementation_guidance.get("key_considerations", [
            "Follow established project patterns",
            "Ensure proper error handling",
            "Maintain code quality standards"
        ])
        
        # Implementation checklist from action plan
        action_plan = implementation_plan.get("detailed_action_plan", [])
        reminder["implementation_checklist"] = [
            f" {step.get('subtask', 'Unknown task')}: {step.get('deliverable', 'No deliverable specified')}"
            for step in action_plan
        ]
        
        # Add testing reminder
        reminder["implementation_checklist"].append(" Run tests and ensure all pass")
        reminder["implementation_checklist"].append(" Update documentation as needed")
        
        return reminder
    
    def _setup_progress_monitoring(self, task_id: str, subtasks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Set up progress monitoring framework.
        
        Args:
            task_id: TaskMaster task ID
            subtasks: Subtasks to monitor
            
        Returns:
            Progress monitoring setup result
        """
        monitoring = {
            "enabled": True,
            "task_id": task_id,
            "monitoring_started": datetime.now().isoformat(),
            "progress_checkpoints": [],
            "completion_criteria": {
                "subtasks_completed": 0,
                "total_subtasks": len(subtasks),
                "percentage_complete": 0.0
            },
            "next_checkpoint": None
        }
        
        # Create progress checkpoints based on subtasks
        checkpoint_intervals = [0.25, 0.5, 0.75, 1.0]  # 25%, 50%, 75%, 100%
        
        for interval in checkpoint_intervals:
            subtasks_at_checkpoint = int(len(subtasks) * interval)
            monitoring["progress_checkpoints"].append({
                "percentage": int(interval * 100),
                "subtasks_target": subtasks_at_checkpoint,
                "reached": False,
                "timestamp": None
            })
        
        # Set next checkpoint
        monitoring["next_checkpoint"] = monitoring["progress_checkpoints"][0] if monitoring["progress_checkpoints"] else None
        
        return monitoring
    
    def _prepare_iterative_framework(self, task_id: str, implementation_plan: Dict[str, Any],
                                   subtasks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Prepare framework for iterative implementation cycles.
        
        Args:
            task_id: TaskMaster task ID
            implementation_plan: Implementation plan
            subtasks: Subtasks for implementation
            
        Returns:
            Iterative framework setup
        """
        framework = {
            "enabled": True,
            "task_id": task_id,
            "cycle_length": "variable",  # Depends on subtask completion
            "current_cycle": 0,
            "cycles": [],
            "feedback_loops": {
                "testing_after_each_subtask": True,
                "progress_validation": True,
                "quality_checks": True
            }
        }
        
        # Create implementation cycles based on subtasks
        cycle_groups = self._group_subtasks_into_cycles(subtasks)
        
        for i, group in enumerate(cycle_groups, 1):
            cycle = {
                "cycle_number": i,
                "subtasks": group,
                "status": "pending",
                "started_at": None,
                "completed_at": None,
                "validation_points": [
                    "Functionality works as expected",
                    "Tests pass for implemented features",
                    "Code quality meets standards"
                ]
            }
            framework["cycles"].append(cycle)
        
        return framework
    
    def _group_subtasks_into_cycles(self, subtasks: List[Dict[str, Any]]) -> List[List[Dict[str, Any]]]:
        """Group subtasks into logical implementation cycles."""
        # Simple grouping: every 2-3 subtasks form a cycle
        cycles = []
        current_cycle = []
        
        for subtask in subtasks:
            current_cycle.append(subtask)
            
            # Start new cycle every 2-3 subtasks or at natural break points
            if (len(current_cycle) >= 3 or 
                "testing" in subtask.get("title", "").lower() or
                "validation" in subtask.get("title", "").lower()):
                cycles.append(current_cycle)
                current_cycle = []
        
        # Add remaining subtasks to final cycle
        if current_cycle:
            cycles.append(current_cycle)
        
        # Ensure at least one cycle
        if not cycles and subtasks:
            cycles = [subtasks]
        
        return cycles
    
    def _update_workflow_logs_implementation_start(self, task_id: str, 
                                                 workflow_state: Dict[str, Any],
                                                 phase_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update workflow logs with implementation phase start.
        
        Args:
            task_id: TaskMaster task ID
            workflow_state: Current workflow state
            phase_data: Phase execution data
            
        Returns:
            Log update result
        """
        log_update = {
            "files_updated": [],
            "entries_added": [],
            "errors": []
        }
        
        try:
            # Update orchestrator workflow log
            workflow_log_path = workflow_state.get("workflow_log")
            if workflow_log_path:
                log_file = Path(workflow_log_path)
                
                if log_file.exists():
                    # Read current content
                    with open(log_file, 'r') as f:
                        content = f.read()
                    
                    # Update progress section
                    updated_content = content.replace(
                        "- ó **IMPLEMENT** - Pending",
                        "- = **IMPLEMENT** - In Progress"
                    )
                    
                    # Add implementation section
                    implementation_section = f"\n## IMPLEMENT Phase - In Progress\n\n"
                    implementation_section += f"**Started:** {phase_data['started_at']}\n"
                    implementation_section += f"**Task Status:** In Progress\n"
                    implementation_section += f"**Implementation Framework:** Ready\n"
                    implementation_section += f"**Progress Monitoring:** Enabled\n\n"
                    
                    # Add guidance reminder
                    guidance = phase_data.get("guidance_reminder", {})
                    if guidance.get("implementation_checklist"):
                        implementation_section += "**Implementation Checklist:**\n\n"
                        for item in guidance["implementation_checklist"]:
                            implementation_section += f"- {item}\n"
                        implementation_section += "\n"
                    
                    implementation_section += "**Next Steps:**\n"
                    implementation_section += "1. Begin implementation following the detailed action plan\n"
                    implementation_section += "2. Complete subtasks and update progress\n"
                    implementation_section += "3. Run tests after each major milestone\n"
                    implementation_section += "4. Validate against success criteria\n\n"
                    
                    implementation_section += "---\n"
                    
                    # Insert implementation section before the final log line
                    final_line_marker = "*Log created by TaskMaster Orchestrator"
                    if final_line_marker in updated_content:
                        updated_content = updated_content.replace(
                            final_line_marker,
                            implementation_section + final_line_marker
                        )
                    else:
                        updated_content += implementation_section
                    
                    # Write updated content
                    with open(log_file, 'w') as f:
                        f.write(updated_content)
                    
                    log_update["files_updated"].append(str(log_file))
                    log_update["entries_added"].append("IMPLEMENT phase start")
            
            # Update memory bank progress
            progress_update = f"\n### Task {task_id} Implementation Started ({datetime.now().isoformat()})\n"
            progress_update += f"- **Status:** In Progress\n"
            progress_update += f"- **Phase:** IMPLEMENT\n"
            progress_update += f"- **Framework:** Implementation tracking and monitoring enabled\n"
            progress_update += f"- **Next:** Begin subtask implementation\n\n"
            
            if self.integration_hub.update_memory_bank_file("progress.md", progress_update, append=True):
                log_update["files_updated"].append("progress.md")
                log_update["entries_added"].append("Implementation start entry")
            
        except Exception as e:
            error_msg = f"Failed to update workflow logs: {e}"
            self.logger.error(error_msg)
            log_update["errors"].append(error_msg)
        
        return log_update
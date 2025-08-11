"""
State Manager for TaskMaster Orchestrator - Handles workflow state persistence and recovery
"""

import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional


class StateManager:
    """
    Manages workflow state persistence for checkpoint-based recovery.
    
    State files are stored as JSON in .taskmaster/orchestrator/state/
    Each task has its own state file: workflow-{task_id}.json
    """
    
    def __init__(self, state_dir: Path):
        """
        Initialize state manager.
        
        Args:
            state_dir: Directory to store state files
        """
        self.state_dir = Path(state_dir)
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(__name__)
    
    def save_state(self, task_id: str, state: Dict[str, Any]) -> None:
        """
        Save workflow state for a task.
        
        Args:
            task_id: TaskMaster task ID
            state: State dictionary to persist
        """
        state_file = self.state_dir / f"workflow-{task_id}.json"
        
        try:
            # Add metadata
            state_with_meta = {
                **state,
                "last_updated": datetime.now().isoformat(),
                "state_version": "1.0"
            }
            
            with open(state_file, 'w') as f:
                json.dump(state_with_meta, f, indent=2)
            
            self.logger.debug(f"State saved for Task {task_id}")
            
        except Exception as e:
            self.logger.error(f"Failed to save state for Task {task_id}: {e}")
            raise
    
    def load_state(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        Load workflow state for a task.
        
        Args:
            task_id: TaskMaster task ID
            
        Returns:
            State dictionary or None if not found
        """
        state_file = self.state_dir / f"workflow-{task_id}.json"
        
        if not state_file.exists():
            return None
        
        try:
            with open(state_file, 'r') as f:
                state = json.load(f)
            
            self.logger.debug(f"State loaded for Task {task_id}")
            return state
            
        except Exception as e:
            self.logger.error(f"Failed to load state for Task {task_id}: {e}")
            return None
    
    def has_state(self, task_id: str) -> bool:
        """
        Check if workflow state exists for a task.
        
        Args:
            task_id: TaskMaster task ID
            
        Returns:
            True if state file exists
        """
        state_file = self.state_dir / f"workflow-{task_id}.json"
        return state_file.exists()
    
    def delete_state(self, task_id: str) -> bool:
        """
        Delete workflow state for a task.
        
        Args:
            task_id: TaskMaster task ID
            
        Returns:
            True if deleted successfully
        """
        state_file = self.state_dir / f"workflow-{task_id}.json"
        
        if not state_file.exists():
            return False
        
        try:
            state_file.unlink()
            self.logger.info(f"State deleted for Task {task_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to delete state for Task {task_id}: {e}")
            return False
    
    def list_active_states(self) -> List[Dict[str, Any]]:
        """
        List all active (incomplete) workflow states.
        
        Returns:
            List of state summaries for active workflows
        """
        active_states = []
        
        for state_file in self.state_dir.glob("workflow-*.json"):
            try:
                with open(state_file, 'r') as f:
                    state = json.load(f)
                
                # Check if workflow is still active
                if state.get("status") != "finished":
                    task_id = state.get("task_id", state_file.stem.replace("workflow-", ""))
                    
                    summary = {
                        "task_id": task_id,
                        "current_phase": state.get("current_phase"),
                        "completed_phases": state.get("completed_phases", []),
                        "started_at": state.get("started_at"),
                        "last_updated": state.get("last_updated"),
                        "state_file": str(state_file)
                    }
                    
                    active_states.append(summary)
                    
            except Exception as e:
                self.logger.warning(f"Failed to process state file {state_file}: {e}")
        
        # Sort by last updated (most recent first)
        active_states.sort(
            key=lambda x: x.get("last_updated", ""), 
            reverse=True
        )
        
        return active_states
    
    def cleanup_old_states(self, older_than_days: int = 30) -> int:
        """
        Clean up finished workflow states older than specified days.
        
        Args:
            older_than_days: Remove states older than this many days
            
        Returns:
            Number of states cleaned up
        """
        cutoff_date = datetime.now() - timedelta(days=older_than_days)
        cleaned_count = 0
        
        for state_file in self.state_dir.glob("workflow-*.json"):
            try:
                with open(state_file, 'r') as f:
                    state = json.load(f)
                
                # Only clean up finished workflows
                if state.get("status") == "finished":
                    completed_at_str = state.get("completed_at")
                    if completed_at_str:
                        completed_at = datetime.fromisoformat(completed_at_str.replace('Z', '+00:00'))
                        
                        if completed_at < cutoff_date:
                            state_file.unlink()
                            cleaned_count += 1
                            self.logger.info(f"Cleaned up old state: {state_file.name}")
                            
            except Exception as e:
                self.logger.warning(f"Failed to process state file {state_file} during cleanup: {e}")
        
        if cleaned_count > 0:
            self.logger.info(f"Cleaned up {cleaned_count} old workflow states")
        
        return cleaned_count
    
    def get_workflow_summary(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a summary of workflow progress for a task.
        
        Args:
            task_id: TaskMaster task ID
            
        Returns:
            Workflow summary or None if not found
        """
        state = self.load_state(task_id)
        if not state:
            return None
        
        total_phases = 5  # INITIALIZE, PLAN, IMPLEMENT, COMPLETE, ARCHIVE
        completed_count = len(state.get("completed_phases", []))
        
        summary = {
            "task_id": task_id,
            "status": state.get("status", "active"),
            "current_phase": state.get("current_phase"),
            "progress": {
                "completed_phases": completed_count,
                "total_phases": total_phases,
                "percentage": round((completed_count / total_phases) * 100, 1)
            },
            "timing": {
                "started_at": state.get("started_at"),
                "last_updated": state.get("last_updated"),
                "completed_at": state.get("completed_at")
            },
            "phase_results": state.get("phase_results", {})
        }
        
        return summary
    
    def export_workflow_log(self, task_id: str, output_file: Optional[Path] = None) -> Optional[Path]:
        """
        Export workflow state as a readable log file.
        
        Args:
            task_id: TaskMaster task ID
            output_file: Output file path (defaults to logs directory)
            
        Returns:
            Path to exported log file or None if failed
        """
        state = self.load_state(task_id)
        if not state:
            return None
        
        if not output_file:
            logs_dir = self.state_dir.parent / "logs"
            logs_dir.mkdir(exist_ok=True)
            output_file = logs_dir / f"workflow-{task_id}-export.md"
        
        try:
            summary = self.get_workflow_summary(task_id)
            
            with open(output_file, 'w') as f:
                f.write(f"# Task {task_id} Workflow Log Export\n\n")
                f.write(f"**Export Date:** {datetime.now().isoformat()}\n")
                f.write(f"**Status:** {summary['status']}\n")
                f.write(f"**Progress:** {summary['progress']['completed_phases']}/{summary['progress']['total_phases']} phases ({summary['progress']['percentage']}%)\n\n")
                
                f.write("## Timeline\n\n")
                f.write(f"- **Started:** {summary['timing']['started_at']}\n")
                f.write(f"- **Last Updated:** {summary['timing']['last_updated']}\n")
                if summary['timing']['completed_at']:
                    f.write(f"- **Completed:** {summary['timing']['completed_at']}\n")
                f.write("\n")
                
                f.write("## Phase Results\n\n")
                for phase_name, result in summary['phase_results'].items():
                    f.write(f"### {phase_name.upper()} Phase\n\n")
                    f.write(f"- **Status:** {' Success' if result['success'] else 'L Failed'}\n")
                    f.write(f"- **Message:** {result['message']}\n")
                    f.write(f"- **Timestamp:** {result['timestamp']}\n")
                    if result.get('data'):
                        f.write(f"- **Data:** {json.dumps(result['data'], indent=2)}\n")
                    f.write("\n")
                
                f.write("## Raw State Data\n\n")
                f.write("```json\n")
                f.write(json.dumps(state, indent=2))
                f.write("\n```\n")
            
            self.logger.info(f"Workflow log exported for Task {task_id}: {output_file}")
            return output_file
            
        except Exception as e:
            self.logger.error(f"Failed to export workflow log for Task {task_id}: {e}")
            return None
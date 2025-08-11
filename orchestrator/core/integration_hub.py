"""
Integration Hub for TaskMaster Orchestrator - Handles integration with TaskMaster MCP tools and memory bank
"""

import json
import logging
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union


class TaskMasterIntegrationError(Exception):
    """Exception raised when TaskMaster integration fails."""
    pass


class IntegrationHub:
    """
    Handles integration between the orchestrator and TaskMaster systems.
    
    Responsibilities:
    - Communication with TaskMaster MCP tools
    - Memory bank file updates (tasks.md, progress.md, etc.)
    - Subtask integration into TaskMaster engine
    - Status synchronization between orchestrator and TaskMaster
    - Workflow log integration with existing TaskMaster logs
    """
    
    def __init__(self, project_root: Path):
        """
        Initialize integration hub.
        
        Args:
            project_root: Project root directory
        """
        self.project_root = Path(project_root)
        self.taskmaster_dir = self.project_root / ".taskmaster"
        self.memory_bank_dir = self.taskmaster_dir / "memory-bank"
        self.logger = logging.getLogger(__name__)
        
        # Ensure memory bank structure exists
        self._ensure_memory_bank_structure()
        
        self.logger.info("IntegrationHub initialized for TaskMaster communication")
    
    def _ensure_memory_bank_structure(self) -> None:
        """Ensure memory bank directory structure exists."""
        dirs_to_create = [
            self.memory_bank_dir,
            self.memory_bank_dir / "archive",
            self.memory_bank_dir / "reflection",
            self.memory_bank_dir / "creative"
        ]
        
        for dir_path in dirs_to_create:
            dir_path.mkdir(parents=True, exist_ok=True)
        
        # Ensure core memory bank files exist
        core_files = [
            "tasks.md",
            "progress.md", 
            "activeContext.md",
            "systemPatterns.md"
        ]
        
        for filename in core_files:
            file_path = self.memory_bank_dir / filename
            if not file_path.exists():
                file_path.touch()
                self.logger.info(f"Created missing memory bank file: {filename}")
    
    def get_task_details(self, task_id: Union[str, int]) -> Optional[Dict[str, Any]]:
        """
        Get task details from TaskMaster using MCP tools.
        
        Args:
            task_id: TaskMaster task ID
            
        Returns:
            Task details dictionary or None if not found
        """
        try:
            # This would call mcp__taskmaster-ai__get_task in a real implementation
            # For now, we'll implement a fallback that reads from memory bank files
            
            task_id_str = str(task_id)
            self.logger.debug(f"Retrieving task details for Task {task_id_str}")
            
            # Try to read from tasks.md first
            tasks_file = self.memory_bank_dir / "tasks.md"
            if tasks_file.exists():
                with open(tasks_file, 'r') as f:
                    content = f.read()
                    
                # Look for task entries (this is a simplified implementation)
                if f"Task {task_id_str}:" in content:
                    # Extract task information from markdown
                    task_info = self._extract_task_from_markdown(content, task_id_str)
                    if task_info:
                        return task_info
            
            # If not found in tasks.md, return a placeholder
            # In real implementation, this would call MCP tools
            return {
                "id": task_id_str,
                "title": f"Task {task_id_str}",
                "description": "Task details to be retrieved from TaskMaster",
                "status": "unknown",
                "priority": "unknown",
                "dependencies": []
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get task details for {task_id}: {e}")
            return None
    
    def _extract_task_from_markdown(self, content: str, task_id: str) -> Optional[Dict[str, Any]]:
        """Extract task information from tasks.md markdown content."""
        lines = content.split('\n')
        task_section_started = False
        task_info = {
            "id": task_id,
            "title": "",
            "description": "",
            "status": "unknown",
            "priority": "unknown",
            "dependencies": []
        }
        
        for line in lines:
            if f"Task {task_id}:" in line:
                task_section_started = True
                # Extract title from the line
                title_part = line.split(f"Task {task_id}:")[-1].strip()
                if title_part:
                    task_info["title"] = title_part
                continue
            
            if task_section_started:
                # Stop at next task or section
                if line.startswith("##") or line.startswith("Task ") and ":" in line:
                    break
                
                # Extract information from markdown
                line_lower = line.lower().strip()
                if line_lower.startswith("- **status**"):
                    task_info["status"] = line.split(":")[-1].strip()
                elif line_lower.startswith("- **priority**"):
                    task_info["priority"] = line.split(":")[-1].strip()
                elif line_lower.startswith("- **description**"):
                    task_info["description"] = line.split(":")[-1].strip()
        
        return task_info if task_info["title"] else None
    
    def update_task_status(self, task_id: Union[str, int], status: str) -> bool:
        """
        Update task status in TaskMaster.
        
        Args:
            task_id: TaskMaster task ID
            status: New status (pending, in-progress, done, etc.)
            
        Returns:
            True if successful
        """
        try:
            task_id_str = str(task_id)
            self.logger.info(f"Updating Task {task_id_str} status to: {status}")
            
            # In a real implementation, this would call:
            # mcp__taskmaster-ai__set_task_status
            
            # For now, update in memory bank files
            self._update_task_status_in_memory_bank(task_id_str, status)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to update task status for {task_id}: {e}")
            return False
    
    def _update_task_status_in_memory_bank(self, task_id: str, status: str) -> None:
        """Update task status in memory bank files."""
        # Update tasks.md
        tasks_file = self.memory_bank_dir / "tasks.md"
        if tasks_file.exists():
            with open(tasks_file, 'r') as f:
                content = f.read()
            
            # Update status line for the task (simplified implementation)
            lines = content.split('\n')
            updated_lines = []
            task_found = False
            
            for line in lines:
                if f"Task {task_id}:" in line:
                    task_found = True
                    updated_lines.append(line)
                elif task_found and "**Status**" in line:
                    updated_lines.append(f"- **Status**: {status}")
                    task_found = False
                else:
                    updated_lines.append(line)
            
            with open(tasks_file, 'w') as f:
                f.write('\n'.join(updated_lines))
        
        # Update progress.md
        self._update_progress_md(task_id, status)
    
    def _update_progress_md(self, task_id: str, status: str) -> None:
        """Update progress.md with task status change."""
        progress_file = self.memory_bank_dir / "progress.md"
        
        # Add entry to progress log
        timestamp = datetime.now().isoformat()
        entry = f"\n### Task {task_id} Status Update ({timestamp})\n"
        entry += f"- **Status**: {status}\n"
        entry += f"- **Updated by**: Orchestrator\n\n"
        
        if progress_file.exists():
            with open(progress_file, 'a') as f:
                f.write(entry)
        else:
            with open(progress_file, 'w') as f:
                f.write(f"# Task Progress Log\n\n{entry}")
    
    def add_subtasks_to_taskmaster(self, parent_task_id: Union[str, int], 
                                  subtasks: List[Dict[str, Any]]) -> bool:
        """
        Add subtasks to TaskMaster engine.
        
        Args:
            parent_task_id: Parent task ID
            subtasks: List of subtask definitions
            
        Returns:
            True if successful
        """
        try:
            parent_id_str = str(parent_task_id)
            self.logger.info(f"Adding {len(subtasks)} subtasks to Task {parent_id_str}")
            
            # In real implementation, this would call:
            # mcp__taskmaster-ai__add_subtask for each subtask
            
            success_count = 0
            for i, subtask in enumerate(subtasks):
                try:
                    subtask_id = f"{parent_id_str}.{i+1}"
                    
                    # Log subtask creation
                    self.logger.debug(f"Creating subtask {subtask_id}: {subtask.get('title', 'Untitled')}")
                    
                    # In real implementation: add to TaskMaster
                    # For now, add to memory bank
                    self._add_subtask_to_memory_bank(parent_id_str, subtask_id, subtask)
                    
                    success_count += 1
                    
                except Exception as e:
                    self.logger.error(f"Failed to add subtask {i+1} to Task {parent_id_str}: {e}")
            
            self.logger.info(f"Successfully added {success_count}/{len(subtasks)} subtasks to Task {parent_id_str}")
            return success_count == len(subtasks)
            
        except Exception as e:
            self.logger.error(f"Failed to add subtasks to Task {parent_task_id}: {e}")
            return False
    
    def _add_subtask_to_memory_bank(self, parent_id: str, subtask_id: str, 
                                   subtask: Dict[str, Any]) -> None:
        """Add subtask information to memory bank."""
        tasks_file = self.memory_bank_dir / "tasks.md"
        
        # Create subtask entry
        subtask_entry = f"\n#### Subtask {subtask_id}: {subtask.get('title', 'Untitled')}\n"
        subtask_entry += f"- **Description**: {subtask.get('description', 'No description')}\n"
        subtask_entry += f"- **Status**: {subtask.get('status', 'pending')}\n"
        subtask_entry += f"- **Created**: {datetime.now().isoformat()}\n\n"
        
        if tasks_file.exists():
            with open(tasks_file, 'a') as f:
                f.write(subtask_entry)
    
    def update_memory_bank_file(self, filename: str, content: str, 
                               append: bool = False) -> bool:
        """
        Update a memory bank file.
        
        Args:
            filename: Name of file to update (tasks.md, progress.md, etc.)
            content: Content to write
            append: If True, append content; if False, overwrite
            
        Returns:
            True if successful
        """
        try:
            file_path = self.memory_bank_dir / filename
            
            mode = 'a' if append else 'w'
            with open(file_path, mode) as f:
                f.write(content)
            
            self.logger.debug(f"Updated memory bank file: {filename}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to update memory bank file {filename}: {e}")
            return False
    
    def create_archive_entry(self, task_id: Union[str, int], 
                            archive_content: str) -> bool:
        """
        Create archive entry for completed task.
        
        Args:
            task_id: TaskMaster task ID
            archive_content: Archive content in markdown format
            
        Returns:
            True if successful
        """
        try:
            task_id_str = str(task_id)
            archive_file = self.memory_bank_dir / "archive" / f"archive-{task_id_str}.md"
            
            with open(archive_file, 'w') as f:
                f.write(archive_content)
            
            self.logger.info(f"Created archive entry for Task {task_id_str}: {archive_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to create archive entry for Task {task_id}: {e}")
            return False
    
    def create_reflection_entry(self, task_id: Union[str, int], 
                               reflection_content: str) -> bool:
        """
        Create reflection entry for completed task.
        
        Args:
            task_id: TaskMaster task ID
            reflection_content: Reflection content in markdown format
            
        Returns:
            True if successful
        """
        try:
            task_id_str = str(task_id)
            reflection_file = self.memory_bank_dir / "reflection" / f"reflection-{task_id_str}.md"
            
            with open(reflection_file, 'w') as f:
                f.write(reflection_content)
            
            self.logger.info(f"Created reflection entry for Task {task_id_str}: {reflection_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to create reflection entry for Task {task_id}: {e}")
            return False
    
    def get_memory_bank_status(self) -> Dict[str, Any]:
        """
        Get current status of memory bank files.
        
        Returns:
            Status dictionary with file information
        """
        status = {
            "memory_bank_dir": str(self.memory_bank_dir),
            "files": {},
            "directories": {}
        }
        
        # Check core files
        core_files = ["tasks.md", "progress.md", "activeContext.md", "systemPatterns.md"]
        
        for filename in core_files:
            file_path = self.memory_bank_dir / filename
            if file_path.exists():
                status["files"][filename] = {
                    "exists": True,
                    "size": file_path.stat().st_size,
                    "modified": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
                }
            else:
                status["files"][filename] = {"exists": False}
        
        # Check directories
        for dir_name in ["archive", "reflection", "creative"]:
            dir_path = self.memory_bank_dir / dir_name
            if dir_path.exists():
                files = list(dir_path.glob("*.md"))
                status["directories"][dir_name] = {
                    "exists": True,
                    "file_count": len(files),
                    "latest_files": [f.name for f in sorted(files, key=lambda x: x.stat().st_mtime, reverse=True)[:5]]
                }
            else:
                status["directories"][dir_name] = {"exists": False}
        
        return status
    
    def sync_with_taskmaster(self, task_id: Union[str, int]) -> Dict[str, Any]:
        """
        Sync orchestrator state with TaskMaster for a specific task.
        
        Args:
            task_id: TaskMaster task ID
            
        Returns:
            Sync result with status information
        """
        try:
            task_id_str = str(task_id)
            sync_result = {
                "task_id": task_id_str,
                "sync_timestamp": datetime.now().isoformat(),
                "actions_performed": [],
                "errors": []
            }
            
            # Get current task details
            task_details = self.get_task_details(task_id_str)
            if task_details:
                sync_result["actions_performed"].append("Retrieved task details")
            else:
                sync_result["errors"].append("Failed to retrieve task details")
            
            # Check memory bank consistency
            memory_status = self.get_memory_bank_status()
            sync_result["memory_bank_status"] = memory_status
            sync_result["actions_performed"].append("Checked memory bank status")
            
            self.logger.info(f"Sync completed for Task {task_id_str}")
            return sync_result
            
        except Exception as e:
            error_msg = f"Sync failed for Task {task_id}: {e}"
            self.logger.error(error_msg)
            return {
                "task_id": str(task_id),
                "sync_timestamp": datetime.now().isoformat(),
                "actions_performed": [],
                "errors": [error_msg]
            }
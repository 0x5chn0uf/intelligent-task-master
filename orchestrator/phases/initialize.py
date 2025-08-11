"""
INITIALIZE Phase Implementation - Setup + complexity assessment + Sara context enrichment
"""

import json
import logging
import subprocess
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


class InitializePhase:
    """
    INITIALIZE phase implementation.
    
    Responsibilities:
    1. Setup workflow environment and verify TaskMaster connection
    2. Retrieve and assess task complexity
    3. Load Sara context enrichment if available
    4. Initialize memory bank entries
    5. Prepare workflow logging
    """
    
    def __init__(self, project_root: Path):
        """
        Initialize the INITIALIZE phase.
        
        Args:
            project_root: Project root directory
        """
        self.project_root = Path(project_root)
        self.taskmaster_dir = self.project_root / ".taskmaster"
        self.orchestrator_dir = self.taskmaster_dir / "orchestrator"
        self.logger = logging.getLogger(__name__)
        
        # Initialize integration hub
        self.integration_hub = IntegrationHub(project_root)
        
        self.logger.info("INITIALIZE phase initialized")
    
    def execute(self, task_id: str, workflow_state: Dict[str, Any], 
               sara_context: Optional[Dict[str, Any]] = None) -> OrchestrationResult:
        """
        Execute the INITIALIZE phase.
        
        Args:
            task_id: TaskMaster task ID
            workflow_state: Current workflow state
            sara_context: Context from Sara Engine (optional)
            
        Returns:
            OrchestrationResult with phase execution status
        """
        try:
            self.logger.info(f"=€ Starting INITIALIZE phase for Task {task_id}")
            
            # Create workflow log directory
            log_dir = self.orchestrator_dir / "logs"
            log_dir.mkdir(parents=True, exist_ok=True)
            
            # Initialize phase data
            phase_data = {
                "task_id": task_id,
                "started_at": datetime.now().isoformat(),
                "steps_completed": [],
                "errors": [],
                "sara_context_available": sara_context is not None
            }
            
            # Step 1: Verify TaskMaster connection and get task details
            self.logger.info(f"= Step 1: Retrieving task details for Task {task_id}")
            task_details = self.integration_hub.get_task_details(task_id)
            
            if not task_details:
                error_msg = f"Failed to retrieve task details for Task {task_id}"
                self.logger.error(error_msg)
                phase_data["errors"].append(error_msg)
                
                return OrchestrationResult(
                    success=False,
                    phase="initialize",
                    message=error_msg,
                    task_id=task_id,
                    data=phase_data
                )
            
            phase_data["task_details"] = task_details
            phase_data["steps_completed"].append("retrieve_task_details")
            self.logger.info(f" Task details retrieved: {task_details.get('title', 'Unknown')}")
            
            # Step 2: Assess task complexity
            self.logger.info(f"= Step 2: Assessing task complexity")
            complexity_assessment = self._assess_task_complexity(task_details)
            phase_data["complexity_assessment"] = complexity_assessment
            phase_data["steps_completed"].append("assess_complexity")
            
            self.logger.info(f"=Ê Task complexity: {complexity_assessment['level']} - {complexity_assessment['description']}")
            
            # Step 3: Process Sara context enrichment
            if sara_context:
                self.logger.info(f">à Step 3: Processing Sara context enrichment")
                enriched_context = self._process_sara_context(task_id, task_details, sara_context)
                phase_data["sara_enrichment"] = enriched_context
                phase_data["steps_completed"].append("process_sara_context")
                
                self.logger.info(f">à Sara context processed: {len(enriched_context.get('insights', []))} insights found")
            else:
                self.logger.info(f"í  Step 3: Sara context not available, skipping enrichment")
                phase_data["sara_enrichment"] = {"available": False}
            
            # Step 4: Initialize memory bank entries
            self.logger.info(f"= Step 4: Initializing memory bank entries")
            memory_bank_init = self._initialize_memory_bank_entries(task_id, task_details, phase_data)
            phase_data["memory_bank_init"] = memory_bank_init
            phase_data["steps_completed"].append("initialize_memory_bank")
            
            self.logger.info(f"=Á Memory bank entries initialized")
            
            # Step 5: Create initial workflow log
            self.logger.info(f"= Step 5: Creating workflow log")
            log_file = self._create_workflow_log(task_id, phase_data)
            phase_data["workflow_log"] = str(log_file)
            phase_data["steps_completed"].append("create_workflow_log")
            
            self.logger.info(f"=Ý Workflow log created: {log_file}")
            
            # Step 6: Update workflow state with initialization data
            state_updates = {
                "task_details": task_details,
                "complexity_assessment": complexity_assessment,
                "sara_enrichment": phase_data.get("sara_enrichment"),
                "workflow_log": str(log_file),
                "initialized_at": phase_data["started_at"]
            }
            
            phase_data["state_updates"] = state_updates
            phase_data["completed_at"] = datetime.now().isoformat()
            
            success_message = f"INITIALIZE phase completed successfully for Task {task_id} (complexity: {complexity_assessment['level']})"
            
            self.logger.info(f" {success_message}")
            
            return OrchestrationResult(
                success=True,
                phase="initialize",
                message=success_message,
                task_id=task_id,
                data=phase_data
            )
            
        except Exception as e:
            error_msg = f"INITIALIZE phase failed for Task {task_id}: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            
            return OrchestrationResult(
                success=False,
                phase="initialize",
                message=error_msg,
                task_id=task_id,
                data={"error": str(e), "task_id": task_id}
            )
    
    def _assess_task_complexity(self, task_details: Dict[str, Any]) -> Dict[str, Any]:
        """
        Assess task complexity based on title and description.
        
        Args:
            task_details: Task details from TaskMaster
            
        Returns:
            Complexity assessment dictionary
        """
        title = task_details.get("title", "").lower()
        description = task_details.get("description", "").lower()
        combined_text = f"{title} {description}"
        
        # Complexity indicators
        level_indicators = {
            1: ["fix", "bug", "quick", "minor", "hotfix", "patch"],
            2: ["enhance", "improve", "update", "modify", "refactor"],
            3: ["implement", "create", "build", "develop", "feature", "integration"],
            4: ["architecture", "system", "microservice", "platform", "enterprise", "scalability"]
        }
        
        # Technology complexity indicators
        tech_complexity = {
            "security": 2,
            "authentication": 2,
            "2FA": 2,
            "OAuth": 2,
            "JWT": 1,
            "database": 2,
            "migration": 3,
            "performance": 3,
            "scale": 3,
            "microservice": 4,
            "architecture": 4
        }
        
        # Calculate base level from keywords
        calculated_level = 1
        matched_keywords = []
        
        for level, keywords in level_indicators.items():
            for keyword in keywords:
                if keyword in combined_text:
                    calculated_level = max(calculated_level, level)
                    matched_keywords.append(keyword)
        
        # Adjust for technology complexity
        tech_boost = 0
        tech_keywords = []
        
        for tech, boost in tech_complexity.items():
            if tech in combined_text:
                tech_boost = max(tech_boost, boost)
                tech_keywords.append(tech)
        
        # Final level calculation
        final_level = min(4, calculated_level + (tech_boost // 2))
        
        # Level descriptions
        level_descriptions = {
            1: "Quick Fix - Simple changes with minimal impact",
            2: "Enhancement - Standard improvements to existing functionality", 
            3: "Feature - New functionality requiring comprehensive implementation",
            4: "Enterprise - Complex system-level changes requiring governance"
        }
        
        # Determine workflow phases based on complexity
        phase_mapping = {
            1: ["initialize", "implement", "complete"],  # Simplified 3-phase
            2: ["initialize", "plan", "implement", "complete"],  # Standard 4-phase
            3: ["initialize", "plan", "implement", "complete", "archive"],  # Full 5-phase
            4: ["initialize", "plan", "implement", "complete", "archive"]   # Full 5-phase with governance
        }
        
        assessment = {
            "level": final_level,
            "description": level_descriptions[final_level],
            "matched_keywords": matched_keywords,
            "tech_keywords": tech_keywords,
            "recommended_phases": phase_mapping[final_level],
            "estimated_duration": self._estimate_duration(final_level),
            "requires_planning": final_level >= 2,
            "requires_archiving": final_level >= 3,
            "requires_governance": final_level >= 4
        }
        
        return assessment
    
    def _estimate_duration(self, complexity_level: int) -> str:
        """Estimate duration based on complexity level."""
        durations = {
            1: "1-2 hours",
            2: "2-4 hours", 
            3: "4-8 hours",
            4: "1-2 days"
        }
        return durations.get(complexity_level, "Unknown")
    
    def _process_sara_context(self, task_id: str, task_details: Dict[str, Any], 
                            sara_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process and structure Sara context enrichment.
        
        Args:
            task_id: TaskMaster task ID
            task_details: Task details
            sara_context: Raw Sara context
            
        Returns:
            Processed Sara context
        """
        processed = {
            "available": True,
            "processed_at": datetime.now().isoformat(),
            "insights": [],
            "similar_tasks": [],
            "tech_patterns": [],
            "recommendations": []
        }
        
        try:
            # Extract insights from Sara context
            if "sara_context" in sara_context:
                sara_data = sara_context["sara_context"]
                
                # Process similar tasks
                if "similar_tasks" in sara_data and sara_data["similar_tasks"]:
                    processed["similar_tasks"] = sara_data["similar_tasks"]
                    processed["insights"].append(f"Found {len(sara_data['similar_tasks'])} similar tasks in history")
                
                # Process tech patterns
                if "tech_patterns" in sara_data and sara_data["tech_patterns"]:
                    processed["tech_patterns"] = sara_data["tech_patterns"]
                    processed["insights"].append(f"Identified {len(sara_data['tech_patterns'])} relevant tech patterns")
                
                # Process recent context
                if "recent_context" in sara_data and sara_data["recent_context"]:
                    processed["insights"].append(f"Loaded {len(sara_data['recent_context'])} recent context entries")
                
                # Generate recommendations based on patterns
                recommendations = self._generate_sara_recommendations(sara_data, task_details)
                processed["recommendations"] = recommendations
            
            processed["insights"].append("Sara context processing completed successfully")
            
        except Exception as e:
            self.logger.warning(f"Error processing Sara context: {e}")
            processed["error"] = str(e)
            processed["insights"].append("Sara context processing encountered errors")
        
        return processed
    
    def _generate_sara_recommendations(self, sara_data: Dict[str, Any], 
                                     task_details: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on Sara context."""
        recommendations = []
        
        # Based on similar tasks
        if sara_data.get("similar_tasks"):
            recommendations.append("Review similar task implementations for patterns and lessons learned")
        
        # Based on tech patterns
        if sara_data.get("tech_patterns"):
            recommendations.append("Apply established technology patterns from similar implementations")
        
        # Based on architectural patterns
        if sara_data.get("architectural_patterns"):
            recommendations.append("Consider architectural patterns identified in similar projects")
        
        # Default recommendations
        if not recommendations:
            recommendations.append("Follow established project conventions and patterns")
        
        return recommendations
    
    def _initialize_memory_bank_entries(self, task_id: str, task_details: Dict[str, Any],
                                      phase_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Initialize memory bank entries for the task.
        
        Args:
            task_id: TaskMaster task ID
            task_details: Task details
            phase_data: Phase execution data
            
        Returns:
            Memory bank initialization result
        """
        init_result = {
            "files_updated": [],
            "entries_created": [],
            "errors": []
        }
        
        try:
            # Update activeContext.md
            context_content = f"\n## Task {task_id} - {task_details.get('title', 'Unknown')}\n\n"
            context_content += f"**Started:** {phase_data['started_at']}\n"
            context_content += f"**Complexity:** {phase_data.get('complexity_assessment', {}).get('description', 'Unknown')}\n"
            context_content += f"**Status:** Initializing\n\n"
            
            if self.integration_hub.update_memory_bank_file("activeContext.md", context_content, append=True):
                init_result["files_updated"].append("activeContext.md")
            
            # Update progress.md
            progress_content = f"\n### Task {task_id} Initialization ({datetime.now().isoformat()})\n"
            progress_content += f"- **Title:** {task_details.get('title', 'Unknown')}\n"
            progress_content += f"- **Status:** Initialized\n"
            progress_content += f"- **Complexity:** Level {phase_data.get('complexity_assessment', {}).get('level', 'Unknown')}\n"
            progress_content += f"- **Phase:** INITIALIZE completed\n\n"
            
            if self.integration_hub.update_memory_bank_file("progress.md", progress_content, append=True):
                init_result["files_updated"].append("progress.md")
            
            init_result["entries_created"].append(f"Task {task_id} initialization")
            
        except Exception as e:
            error_msg = f"Failed to initialize memory bank entries: {e}"
            self.logger.error(error_msg)
            init_result["errors"].append(error_msg)
        
        return init_result
    
    def _create_workflow_log(self, task_id: str, phase_data: Dict[str, Any]) -> Path:
        """
        Create initial workflow log file.
        
        Args:
            task_id: TaskMaster task ID
            phase_data: Phase execution data
            
        Returns:
            Path to created log file
        """
        log_dir = self.orchestrator_dir / "logs"
        log_file = log_dir / f"orchestrator-workflow-{task_id}.md"
        
        # Create workflow log content
        task_details = phase_data.get("task_details", {})
        complexity = phase_data.get("complexity_assessment", {})
        
        content = f"# Task {task_id} Orchestrated Workflow Log\n\n"
        content += f"**Title:** {task_details.get('title', 'Unknown')}\n"
        content += f"**Started:** {phase_data['started_at']}\n"
        content += f"**Complexity:** Level {complexity.get('level', 'Unknown')} - {complexity.get('description', 'Unknown')}\n"
        content += f"**Orchestrator Version:** 1.0.0\n\n"
        
        content += "## Workflow Progress\n\n"
        content += "-  **INITIALIZE** - Completed\n"
        content += "- ó **PLAN** - Pending\n"
        content += "- ó **IMPLEMENT** - Pending\n"
        content += "- ó **COMPLETE** - Pending\n"
        content += "- ó **ARCHIVE** - Pending\n\n"
        
        content += "## INITIALIZE Phase Results\n\n"
        content += f"**Completed Steps:** {len(phase_data.get('steps_completed', []))}/6\n\n"
        
        for step in phase_data.get("steps_completed", []):
            content += f"-  {step.replace('_', ' ').title()}\n"
        
        if phase_data.get("errors"):
            content += "\n**Errors:**\n\n"
            for error in phase_data["errors"]:
                content += f"- L {error}\n"
        
        content += f"\n**Sara Context:** {'Available' if phase_data.get('sara_context_available') else 'Not Available'}\n"
        
        if phase_data.get("sara_enrichment", {}).get("insights"):
            content += "\n**Sara Insights:**\n\n"
            for insight in phase_data["sara_enrichment"]["insights"]:
                content += f"- >à {insight}\n"
        
        content += "\n---\n\n"
        content += f"*Log created by TaskMaster Orchestrator at {datetime.now().isoformat()}*\n"
        
        # Write log file
        with open(log_file, 'w') as f:
            f.write(content)
        
        return log_file
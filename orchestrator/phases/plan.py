"""
PLAN Phase Implementation - Create implementation plan + integrate subtasks into TaskMaster
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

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


class PlanPhase:
    """
    PLAN phase implementation.
    
    Responsibilities:
    1. Analyze task requirements and complexity
    2. Generate implementation plan using Sara insights
    3. Create subtasks based on complexity level
    4. Integrate subtasks into TaskMaster engine
    5. Update workflow logs with planning details
    6. Prepare implementation guidance
    """
    
    def __init__(self, project_root: Path):
        """
        Initialize the PLAN phase.
        
        Args:
            project_root: Project root directory
        """
        self.project_root = Path(project_root)
        self.taskmaster_dir = self.project_root / ".taskmaster"
        self.orchestrator_dir = self.taskmaster_dir / "orchestrator"
        self.logger = logging.getLogger(__name__)
        
        # Initialize integration hub
        self.integration_hub = IntegrationHub(project_root)
        
        self.logger.info("PLAN phase initialized")
    
    def execute(self, task_id: str, workflow_state: Dict[str, Any], 
               sara_context: Optional[Dict[str, Any]] = None) -> OrchestrationResult:
        """
        Execute the PLAN phase.
        
        Args:
            task_id: TaskMaster task ID
            workflow_state: Current workflow state
            sara_context: Context from Sara Engine (optional)
            
        Returns:
            OrchestrationResult with phase execution status
        """
        try:
            self.logger.info(f"=Ë Starting PLAN phase for Task {task_id}")
            
            # Get task details and complexity from workflow state
            task_details = workflow_state.get("task_details", {})
            complexity_assessment = workflow_state.get("complexity_assessment", {})
            
            if not task_details:
                error_msg = f"Missing task details in workflow state for Task {task_id}"
                self.logger.error(error_msg)
                return OrchestrationResult(
                    success=False,
                    phase="plan",
                    message=error_msg,
                    task_id=task_id
                )
            
            # Initialize phase data
            phase_data = {
                "task_id": task_id,
                "started_at": datetime.now().isoformat(),
                "steps_completed": [],
                "errors": [],
                "complexity_level": complexity_assessment.get("level", 3)
            }
            
            # Step 1: Analyze requirements with Sara enrichment
            self.logger.info(f"= Step 1: Analyzing requirements with Sara insights")
            requirements_analysis = self._analyze_requirements_with_sara(
                task_details, complexity_assessment, sara_context
            )
            phase_data["requirements_analysis"] = requirements_analysis
            phase_data["steps_completed"].append("analyze_requirements")
            
            self.logger.info(f"=Ê Requirements analyzed: {len(requirements_analysis.get('key_requirements', []))} key requirements identified")
            
            # Step 2: Generate implementation plan
            self.logger.info(f"= Step 2: Generating implementation plan")
            implementation_plan = self._generate_implementation_plan(
                task_details, complexity_assessment, requirements_analysis
            )
            phase_data["implementation_plan"] = implementation_plan
            phase_data["steps_completed"].append("generate_implementation_plan")
            
            self.logger.info(f"=Ë Implementation plan created with {len(implementation_plan.get('high_level_goals', []))} high-level goals")
            
            # Step 3: Create subtasks based on complexity
            self.logger.info(f"= Step 3: Creating subtasks for complexity level {phase_data['complexity_level']}")
            subtasks = self._create_subtasks(task_details, implementation_plan, phase_data["complexity_level"])
            phase_data["subtasks"] = subtasks
            phase_data["steps_completed"].append("create_subtasks")
            
            self.logger.info(f"=Ý Created {len(subtasks)} subtasks")
            
            # Step 4: Integrate subtasks into TaskMaster
            self.logger.info(f"= Step 4: Integrating subtasks into TaskMaster")
            integration_result = self.integration_hub.add_subtasks_to_taskmaster(task_id, subtasks)
            phase_data["subtask_integration"] = {
                "success": integration_result,
                "subtask_count": len(subtasks),
                "integrated_at": datetime.now().isoformat()
            }
            phase_data["steps_completed"].append("integrate_subtasks")
            
            if integration_result:
                self.logger.info(f" Successfully integrated {len(subtasks)} subtasks into TaskMaster")
            else:
                self.logger.warning(f"  Subtask integration had issues, but continuing...")
            
            # Step 5: Create implementation guidance
            self.logger.info(f"= Step 5: Creating implementation guidance")
            implementation_guidance = self._create_implementation_guidance(
                requirements_analysis, implementation_plan, subtasks
            )
            phase_data["implementation_guidance"] = implementation_guidance
            phase_data["steps_completed"].append("create_implementation_guidance")
            
            self.logger.info(f"=Ö Implementation guidance created")
            
            # Step 6: Update workflow logs
            self.logger.info(f"= Step 6: Updating workflow logs")
            log_update = self._update_workflow_logs(task_id, workflow_state, phase_data)
            phase_data["log_update"] = log_update
            phase_data["steps_completed"].append("update_workflow_logs")
            
            self.logger.info(f"=Ý Workflow logs updated")
            
            # Prepare state updates for orchestrator
            state_updates = {
                "planning_completed": True,
                "implementation_plan": implementation_plan,
                "subtasks": subtasks,
                "implementation_guidance": implementation_guidance,
                "planned_at": phase_data["started_at"]
            }
            
            phase_data["state_updates"] = state_updates
            phase_data["completed_at"] = datetime.now().isoformat()
            
            success_message = f"PLAN phase completed successfully for Task {task_id} - {len(subtasks)} subtasks created and integrated"
            
            self.logger.info(f" {success_message}")
            
            return OrchestrationResult(
                success=True,
                phase="plan",
                message=success_message,
                task_id=task_id,
                data=phase_data
            )
            
        except Exception as e:
            error_msg = f"PLAN phase failed for Task {task_id}: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            
            return OrchestrationResult(
                success=False,
                phase="plan",
                message=error_msg,
                task_id=task_id,
                data={"error": str(e), "task_id": task_id}
            )
    
    def _analyze_requirements_with_sara(self, task_details: Dict[str, Any], 
                                       complexity_assessment: Dict[str, Any],
                                       sara_context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze task requirements enriched with Sara insights.
        
        Args:
            task_details: Task details from TaskMaster
            complexity_assessment: Complexity assessment from INITIALIZE phase
            sara_context: Sara context enrichment
            
        Returns:
            Requirements analysis dictionary
        """
        analysis = {
            "key_requirements": [],
            "functional_requirements": [],
            "technical_requirements": [],
            "constraints": [],
            "success_criteria": [],
            "sara_insights": []
        }
        
        title = task_details.get("title", "")
        description = task_details.get("description", "")
        combined_text = f"{title} {description}".lower()
        
        # Extract functional requirements based on keywords
        functional_indicators = {
            "authentication": ["User authentication", "Session management", "Security validation"],
            "2fa": ["Two-factor authentication setup", "TOTP integration", "Backup codes"],
            "api": ["API endpoint development", "Request/response handling", "Data validation"],
            "database": ["Database schema changes", "Data migration", "Query optimization"],
            "ui": ["User interface components", "Frontend integration", "User experience"],
            "testing": ["Unit tests", "Integration tests", "Test coverage"],
            "security": ["Security audit", "Vulnerability assessment", "Access control"]
        }
        
        for keyword, requirements in functional_indicators.items():
            if keyword in combined_text:
                analysis["functional_requirements"].extend(requirements)
        
        # Extract technical requirements
        tech_indicators = {
            "fastapi": "Python FastAPI backend framework",
            "react": "React frontend framework",
            "postgresql": "PostgreSQL database operations",
            "redis": "Redis caching and sessions",
            "jwt": "JWT token handling",
            "oauth": "OAuth integration",
            "docker": "Docker containerization"
        }
        
        for keyword, requirement in tech_indicators.items():
            if keyword in combined_text:
                analysis["technical_requirements"].append(requirement)
        
        # Add Sara insights if available
        if sara_context and sara_context.get("sara_context"):
            sara_data = sara_context["sara_context"]
            
            # Process similar tasks insights
            if sara_data.get("similar_tasks"):
                analysis["sara_insights"].append("Similar task patterns identified for reference")
                analysis["constraints"].append("Follow patterns from similar successful implementations")
            
            # Process tech patterns
            if sara_data.get("tech_patterns"):
                analysis["sara_insights"].append("Technology patterns found in project history")
                analysis["technical_requirements"].append("Apply established technology patterns")
            
            # Process recommendations
            if sara_data.get("recent_context"):
                analysis["sara_insights"].append("Recent project context loaded for continuity")
        
        # Generate success criteria based on complexity
        complexity_level = complexity_assessment.get("level", 3)
        
        base_criteria = [
            "Implementation matches requirements",
            "Code quality meets project standards",
            "Basic functionality works as expected"
        ]
        
        if complexity_level >= 2:
            base_criteria.append("Integration tests pass")
            base_criteria.append("Documentation is complete")
        
        if complexity_level >= 3:
            base_criteria.append("Performance meets requirements")
            base_criteria.append("Security validation completed")
        
        if complexity_level >= 4:
            base_criteria.append("Architecture review approved")
            base_criteria.append("Scalability considerations addressed")
        
        analysis["success_criteria"] = base_criteria
        
        # Consolidate key requirements
        analysis["key_requirements"] = [
            f"Implement {title}",
            f"Meet complexity level {complexity_level} standards",
            "Integrate with existing system architecture"
        ]
        
        if analysis["sara_insights"]:
            analysis["key_requirements"].append("Leverage insights from similar implementations")
        
        return analysis
    
    def _generate_implementation_plan(self, task_details: Dict[str, Any], 
                                    complexity_assessment: Dict[str, Any],
                                    requirements_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate comprehensive implementation plan.
        
        Args:
            task_details: Task details
            complexity_assessment: Complexity assessment
            requirements_analysis: Requirements analysis
            
        Returns:
            Implementation plan dictionary
        """
        plan = {
            "high_level_goals": [],
            "components_affected": [],
            "detailed_action_plan": [],
            "dependencies": [],
            "risks_and_mitigations": []
        }
        
        title = task_details.get("title", "")
        complexity_level = complexity_assessment.get("level", 3)
        
        # Generate high-level goals based on complexity
        base_goals = [
            {"goal": f"Complete {title}", "status": "pending", "priority": "high"}
        ]
        
        if complexity_level >= 2:
            base_goals.extend([
                {"goal": "Design implementation approach", "status": "pending", "priority": "high"},
                {"goal": "Implement core functionality", "status": "pending", "priority": "high"},
                {"goal": "Create comprehensive tests", "status": "pending", "priority": "medium"}
            ])
        
        if complexity_level >= 3:
            base_goals.extend([
                {"goal": "Security and performance validation", "status": "pending", "priority": "high"},
                {"goal": "Documentation and knowledge transfer", "status": "pending", "priority": "medium"}
            ])
        
        if complexity_level >= 4:
            base_goals.extend([
                {"goal": "Architecture review and approval", "status": "pending", "priority": "high"},
                {"goal": "Scalability and governance compliance", "status": "pending", "priority": "medium"}
            ])
        
        plan["high_level_goals"] = base_goals
        
        # Identify components affected
        description = task_details.get("description", "").lower()
        
        component_mapping = {
            "backend": {"layer": "Backend", "component": "API/Services", "status": "pending"},
            "frontend": {"layer": "Frontend", "component": "UI Components", "status": "pending"},
            "database": {"layer": "Data", "component": "Database Schema", "status": "pending"},
            "auth": {"layer": "Security", "component": "Authentication", "status": "pending"},
            "api": {"layer": "Backend", "component": "API Endpoints", "status": "pending"},
            "ui": {"layer": "Frontend", "component": "User Interface", "status": "pending"}
        }
        
        for keyword, component in component_mapping.items():
            if keyword in description:
                plan["components_affected"].append(component)
        
        # Default components if none identified
        if not plan["components_affected"]:
            plan["components_affected"] = [
                {"layer": "Application", "component": "Core Logic", "status": "pending"}
            ]
        
        # Generate detailed action plan
        action_steps = [
            {
                "step": 1,
                "subtask": "Analysis and Design",
                "deliverable": "Technical design document",
                "owner": "Developer",
                "eta": "1-2 hours",
                "status": "pending"
            }
        ]
        
        if complexity_level >= 2:
            action_steps.extend([
                {
                    "step": 2,
                    "subtask": "Core Implementation", 
                    "deliverable": "Working functionality",
                    "owner": "Developer",
                    "eta": "2-4 hours",
                    "status": "pending"
                },
                {
                    "step": 3,
                    "subtask": "Testing and Validation",
                    "deliverable": "Test suite and validation",
                    "owner": "Developer", 
                    "eta": "1-2 hours",
                    "status": "pending"
                }
            ])
        
        if complexity_level >= 3:
            action_steps.extend([
                {
                    "step": len(action_steps) + 1,
                    "subtask": "Integration and Security",
                    "deliverable": "Integrated and secure implementation",
                    "owner": "Developer",
                    "eta": "2-3 hours", 
                    "status": "pending"
                },
                {
                    "step": len(action_steps) + 2,
                    "subtask": "Documentation",
                    "deliverable": "Complete documentation",
                    "owner": "Developer",
                    "eta": "1 hour",
                    "status": "pending"
                }
            ])
        
        plan["detailed_action_plan"] = action_steps
        
        # Identify dependencies
        dependencies = task_details.get("dependencies", [])
        if dependencies:
            plan["dependencies"] = [{"task": dep, "status": "unknown"} for dep in dependencies]
        else:
            plan["dependencies"] = [{"task": "No explicit dependencies", "status": "n/a"}]
        
        # Risk analysis
        risks = [
            {
                "risk": "Implementation complexity higher than estimated",
                "probability": "medium",
                "impact": "medium",
                "mitigation": "Break down into smaller subtasks if needed"
            }
        ]
        
        if complexity_level >= 3:
            risks.append({
                "risk": "Integration challenges with existing systems",
                "probability": "medium", 
                "impact": "high",
                "mitigation": "Test integration points early and frequently"
            })
        
        if complexity_level >= 4:
            risks.append({
                "risk": "Scalability and performance requirements",
                "probability": "high",
                "impact": "high", 
                "mitigation": "Performance testing and architecture review"
            })
        
        plan["risks_and_mitigations"] = risks
        
        return plan
    
    def _create_subtasks(self, task_details: Dict[str, Any], 
                        implementation_plan: Dict[str, Any],
                        complexity_level: int) -> List[Dict[str, Any]]:
        """
        Create subtasks based on implementation plan and complexity.
        
        Args:
            task_details: Task details
            implementation_plan: Generated implementation plan
            complexity_level: Task complexity level
            
        Returns:
            List of subtask definitions
        """
        subtasks = []
        
        # Convert action plan steps to subtasks
        for step in implementation_plan.get("detailed_action_plan", []):
            subtask = {
                "title": step["subtask"],
                "description": f"Deliverable: {step['deliverable']}",
                "status": "pending",
                "priority": "medium",
                "estimated_duration": step["eta"],
                "assigned_to": step["owner"],
                "step_number": step["step"]
            }
            subtasks.append(subtask)
        
        # Add complexity-specific subtasks
        if complexity_level >= 3:
            subtasks.append({
                "title": "Code Review and Quality Assurance",
                "description": "Comprehensive code review and quality validation",
                "status": "pending",
                "priority": "high",
                "estimated_duration": "1 hour",
                "assigned_to": "Developer",
                "step_number": len(subtasks) + 1
            })
        
        if complexity_level >= 4:
            subtasks.append({
                "title": "Architecture Review and Governance",
                "description": "Architecture review and governance compliance validation",
                "status": "pending",
                "priority": "high",
                "estimated_duration": "2 hours", 
                "assigned_to": "Senior Developer",
                "step_number": len(subtasks) + 1
            })
        
        # Add final validation subtask
        subtasks.append({
            "title": "Final Validation and Deployment",
            "description": "Final validation, testing, and deployment readiness",
            "status": "pending",
            "priority": "high",
            "estimated_duration": "1 hour",
            "assigned_to": "Developer",
            "step_number": len(subtasks) + 1
        })
        
        return subtasks
    
    def _create_implementation_guidance(self, requirements_analysis: Dict[str, Any],
                                      implementation_plan: Dict[str, Any], 
                                      subtasks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Create implementation guidance document.
        
        Args:
            requirements_analysis: Requirements analysis
            implementation_plan: Implementation plan
            subtasks: Created subtasks
            
        Returns:
            Implementation guidance dictionary
        """
        guidance = {
            "overview": "",
            "key_considerations": [],
            "implementation_steps": [],
            "testing_strategy": "",
            "success_validation": []
        }
        
        # Create overview
        guidance["overview"] = (
            f"This task requires implementing {len(subtasks)} key subtasks with "
            f"{len(implementation_plan.get('components_affected', []))} components affected. "
            f"Follow the detailed action plan and ensure all success criteria are met."
        )
        
        # Key considerations from Sara insights
        guidance["key_considerations"] = [
            "Follow established project patterns and conventions",
            "Ensure proper error handling and validation",
            "Maintain code quality and documentation standards"
        ]
        
        # Add Sara-specific considerations
        if requirements_analysis.get("sara_insights"):
            guidance["key_considerations"].extend([
                "Leverage insights from similar task implementations",
                "Apply established technology patterns where applicable"
            ])
        
        # Implementation steps from subtasks
        guidance["implementation_steps"] = [
            f"{subtask['step_number']}. {subtask['title']}: {subtask['description']}"
            for subtask in subtasks
        ]
        
        # Testing strategy
        guidance["testing_strategy"] = (
            "Implement comprehensive testing including unit tests for core functionality, "
            "integration tests for external dependencies, and validation tests for requirements."
        )
        
        # Success validation
        guidance["success_validation"] = requirements_analysis.get("success_criteria", [
            "Implementation meets requirements",
            "All tests pass",
            "Code quality standards met"
        ])
        
        return guidance
    
    def _update_workflow_logs(self, task_id: str, workflow_state: Dict[str, Any], 
                            phase_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update workflow logs with planning results.
        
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
                        "- ó **PLAN** - Pending",
                        "-  **PLAN** - Completed"
                    )
                    
                    # Add planning results section
                    planning_section = f"\n## PLAN Phase Results\n\n"
                    planning_section += f"**Completed:** {phase_data['completed_at']}\n"
                    planning_section += f"**Subtasks Created:** {len(phase_data.get('subtasks', []))}\n"
                    planning_section += f"**Components Affected:** {len(phase_data.get('implementation_plan', {}).get('components_affected', []))}\n"
                    planning_section += f"**High-Level Goals:** {len(phase_data.get('implementation_plan', {}).get('high_level_goals', []))}\n\n"
                    
                    # Add subtasks list
                    planning_section += "**Created Subtasks:**\n\n"
                    for i, subtask in enumerate(phase_data.get("subtasks", []), 1):
                        planning_section += f"{i}. {subtask.get('title', 'Unknown')} - {subtask.get('estimated_duration', 'Unknown')}\n"
                    
                    planning_section += "\n---\n"
                    
                    # Insert planning section before the final log line
                    final_line_marker = "*Log created by TaskMaster Orchestrator"
                    if final_line_marker in updated_content:
                        updated_content = updated_content.replace(
                            final_line_marker, 
                            planning_section + final_line_marker
                        )
                    else:
                        updated_content += planning_section
                    
                    # Write updated content
                    with open(log_file, 'w') as f:
                        f.write(updated_content)
                    
                    log_update["files_updated"].append(str(log_file))
                    log_update["entries_added"].append("PLAN phase results")
            
            # Update memory bank files
            planning_summary = f"\n### Task {task_id} Planning Completed ({datetime.now().isoformat()})\n"
            planning_summary += f"- **Subtasks Created:** {len(phase_data.get('subtasks', []))}\n"
            planning_summary += f"- **Implementation Plan:** Ready\n"
            planning_summary += f"- **Status:** Planning completed, ready for implementation\n\n"
            
            if self.integration_hub.update_memory_bank_file("progress.md", planning_summary, append=True):
                log_update["files_updated"].append("progress.md")
                log_update["entries_added"].append("Planning completion entry")
            
        except Exception as e:
            error_msg = f"Failed to update workflow logs: {e}"
            self.logger.error(error_msg)
            log_update["errors"].append(error_msg)
        
        return log_update
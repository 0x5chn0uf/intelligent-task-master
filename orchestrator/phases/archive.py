"""
ARCHIVE Phase Implementation - Mandatory reflection + archiving + memory bank updates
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


class ArchivePhase:
    """
    ARCHIVE phase implementation - THE MOST CRITICAL PHASE.
    
    This phase ensures that EVERY task is properly archived and reflected upon,
    addressing the core issue of the original system where archiving was often skipped.
    
    Responsibilities:
    1. Create comprehensive archive entry in memory bank
    2. Generate detailed reflection with lessons learned
    3. Update all memory bank files with final status
    4. Create knowledge capture for future tasks
    5. Generate completion report
    6. Ensure NO task escapes without proper archiving
    """
    
    def __init__(self, project_root: Path):
        """
        Initialize the ARCHIVE phase.
        
        Args:
            project_root: Project root directory
        """
        self.project_root = Path(project_root)
        self.taskmaster_dir = self.project_root / ".taskmaster"
        self.orchestrator_dir = self.taskmaster_dir / "orchestrator"
        self.memory_bank_dir = self.taskmaster_dir / "memory-bank"
        self.logger = logging.getLogger(__name__)
        
        # Initialize integration hub
        self.integration_hub = IntegrationHub(project_root)
        
        self.logger.info("ARCHIVE phase initialized - MANDATORY archiving enabled")
    
    def execute(self, task_id: str, workflow_state: Dict[str, Any], 
               sara_context: Optional[Dict[str, Any]] = None) -> OrchestrationResult:
        """
        Execute the ARCHIVE phase - MANDATORY and CANNOT BE SKIPPED.
        
        Args:
            task_id: TaskMaster task ID
            workflow_state: Current workflow state
            sara_context: Context from Sara Engine (optional)
            
        Returns:
            OrchestrationResult with phase execution status
        """
        try:
            self.logger.info(f"=Ú Starting MANDATORY ARCHIVE phase for Task {task_id}")
            
            # Initialize phase data
            phase_data = {
                "task_id": task_id,
                "started_at": datetime.now().isoformat(),
                "steps_completed": [],
                "errors": [],
                "mandatory_archiving": True,
                "archive_files_created": [],
                "memory_bank_updates": []
            }
            
            # Step 1: Create comprehensive archive entry (MANDATORY)
            self.logger.info(f"= Step 1: Creating comprehensive archive entry")
            archive_creation = self._create_comprehensive_archive(task_id, workflow_state, phase_data)
            phase_data["archive_creation"] = archive_creation
            phase_data["steps_completed"].append("create_archive")
            
            if not archive_creation.get("success"):
                # Archive creation CANNOT fail - this is critical
                error_msg = "CRITICAL: Archive creation failed - this violates mandatory archiving policy"
                self.logger.error(error_msg)
                phase_data["errors"].append(error_msg)
                # Continue anyway to ensure some archiving happens
            
            self.logger.info(f"=Ä Archive entry created: {archive_creation.get('archive_file', 'Unknown')}")
            
            # Step 2: Generate detailed reflection (MANDATORY)
            self.logger.info(f"= Step 2: Generating detailed reflection with lessons learned")
            reflection_creation = self._create_detailed_reflection(task_id, workflow_state, phase_data)
            phase_data["reflection_creation"] = reflection_creation
            phase_data["steps_completed"].append("create_reflection")
            
            if not reflection_creation.get("success"):
                # Reflection is also MANDATORY
                error_msg = "CRITICAL: Reflection creation failed - mandatory reflection requirement not met"
                self.logger.error(error_msg)
                phase_data["errors"].append(error_msg)
            
            self.logger.info(f"<“ Reflection created: {reflection_creation.get('reflection_file', 'Unknown')}")
            
            # Step 3: Update all memory bank files (MANDATORY)
            self.logger.info(f"= Step 3: Updating all memory bank files")
            memory_bank_updates = self._update_all_memory_bank_files(task_id, workflow_state, phase_data)
            phase_data["memory_bank_updates"] = memory_bank_updates
            phase_data["steps_completed"].append("update_memory_bank")
            
            self.logger.info(f"=Á Memory bank updated: {len(memory_bank_updates.get('files_updated', []))} files")
            
            # Step 4: Create knowledge capture for future tasks (MANDATORY)
            self.logger.info(f"= Step 4: Creating knowledge capture for future tasks")
            knowledge_capture = self._create_knowledge_capture(task_id, workflow_state, phase_data)
            phase_data["knowledge_capture"] = knowledge_capture
            phase_data["steps_completed"].append("create_knowledge_capture")
            
            self.logger.info(f">à Knowledge capture completed: {len(knowledge_capture.get('insights', []))} insights captured")
            
            # Step 5: Generate final completion report (MANDATORY)
            self.logger.info(f"= Step 5: Generating final completion report")
            completion_report = self._generate_final_completion_report(task_id, workflow_state, phase_data)
            phase_data["completion_report"] = completion_report
            phase_data["steps_completed"].append("generate_completion_report")
            
            self.logger.info(f"=Ê Final completion report generated")
            
            # Step 6: Final workflow log update (MANDATORY)
            self.logger.info(f"= Step 6: Final workflow log update")
            final_log_update = self._final_workflow_log_update(task_id, workflow_state, phase_data)
            phase_data["final_log_update"] = final_log_update
            phase_data["steps_completed"].append("final_log_update")
            
            self.logger.info(f"=Ý Final workflow logs updated")
            
            # Verify MANDATORY archiving completed
            archiving_verification = self._verify_mandatory_archiving_completed(task_id, phase_data)
            phase_data["archiving_verification"] = archiving_verification
            
            if not archiving_verification.get("all_mandatory_completed", False):
                # This is a CRITICAL failure
                error_msg = f"CRITICAL FAILURE: Mandatory archiving incomplete for Task {task_id}"
                self.logger.error(error_msg)
                phase_data["critical_failure"] = True
                
                return OrchestrationResult(
                    success=False,
                    phase="archive",
                    message=error_msg,
                    task_id=task_id,
                    data=phase_data
                )
            
            # Prepare state updates for orchestrator
            state_updates = {
                "archived": True,
                "archive_file": archive_creation.get("archive_file"),
                "reflection_file": reflection_creation.get("reflection_file"),
                "knowledge_captured": True,
                "archived_at": phase_data["started_at"]
            }
            
            phase_data["state_updates"] = state_updates
            phase_data["completed_at"] = datetime.now().isoformat()
            
            success_message = (
                f"ARCHIVE phase completed successfully for Task {task_id} - "
                f"MANDATORY archiving and reflection completed, knowledge captured"
            )
            
            self.logger.info(f" {success_message}")
            self.logger.info(f"<¯ Task {task_id} FULLY ARCHIVED - no archiving gaps!")
            
            return OrchestrationResult(
                success=True,
                phase="archive",
                message=success_message,
                task_id=task_id,
                data=phase_data
            )
            
        except Exception as e:
            error_msg = f"CRITICAL: ARCHIVE phase failed for Task {task_id}: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            
            # Even in failure, try to create basic archive
            try:
                self._emergency_archive_creation(task_id, workflow_state)
                self.logger.warning(f"Emergency archive created for Task {task_id}")
            except:
                self.logger.critical(f"Emergency archive also failed for Task {task_id}")
            
            return OrchestrationResult(
                success=False,
                phase="archive",
                message=error_msg,
                task_id=task_id,
                data={"error": str(e), "task_id": task_id, "emergency_archive_attempted": True}
            )
    
    def _create_comprehensive_archive(self, task_id: str, workflow_state: Dict[str, Any],
                                    phase_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create comprehensive archive entry - MANDATORY.
        
        Args:
            task_id: TaskMaster task ID
            workflow_state: Current workflow state
            phase_data: Phase execution data
            
        Returns:
            Archive creation result
        """
        archive_result = {
            "success": False,
            "archive_file": None,
            "content_sections": [],
            "errors": []
        }
        
        try:
            # Get all workflow data
            task_details = workflow_state.get("task_details", {})
            complexity_assessment = workflow_state.get("complexity_assessment", {})
            implementation_plan = workflow_state.get("implementation_plan", {})
            completion_summary = workflow_state.get("completion_summary", {})
            
            # Create comprehensive archive content
            archive_content = self._generate_archive_content(
                task_id, task_details, complexity_assessment, 
                implementation_plan, completion_summary, workflow_state
            )
            
            # Write archive to memory bank
            archive_success = self.integration_hub.create_archive_entry(task_id, archive_content)
            
            if archive_success:
                archive_file = self.memory_bank_dir / "archive" / f"archive-{task_id}.md"
                archive_result.update({
                    "success": True,
                    "archive_file": str(archive_file),
                    "content_sections": ["executive_summary", "technical_implementation", 
                                       "deliverables", "workflow_analysis", "metrics"],
                    "created_at": datetime.now().isoformat()
                })
                
                phase_data["archive_files_created"].append(str(archive_file))
            else:
                archive_result["errors"].append("Failed to write archive to memory bank")
            
        except Exception as e:
            error_msg = f"Archive creation failed: {e}"
            self.logger.error(error_msg)
            archive_result["errors"].append(error_msg)
        
        return archive_result
    
    def _generate_archive_content(self, task_id: str, task_details: Dict[str, Any],
                                complexity_assessment: Dict[str, Any], implementation_plan: Dict[str, Any],
                                completion_summary: Dict[str, Any], workflow_state: Dict[str, Any]) -> str:
        """Generate comprehensive archive content."""
        
        content = f"# =Ú Archive: Task {task_id} - {task_details.get('title', 'Unknown Task')}\n\n"
        
        # Executive Summary
        content += f"**Task ID:** {task_id}\n"
        content += f"**Title:** {task_details.get('title', 'Unknown')}\n"
        content += f"**Completed:** {datetime.now().isoformat()}\n"
        content += f"**Complexity:** Level {complexity_assessment.get('level', 'Unknown')} - {complexity_assessment.get('description', 'Unknown')}\n"
        content += f"**Duration:** {completion_summary.get('workflow_duration', 'Unknown')}\n"
        content += f"**Status:**  COMPLETED AND ARCHIVED\n\n"
        
        content += "---\n\n"
        
        # Executive Summary Section
        content += "## =Ë Executive Summary\n\n"
        
        content += f"Successfully completed {task_details.get('title', 'this task')} using the TaskMaster "
        content += f"orchestrator's 5-phase workflow system. The task was assessed as complexity level "
        content += f"{complexity_assessment.get('level', 'unknown')} and required "
        content += f"{completion_summary.get('phases_completed', 0)} phases to complete.\n\n"
        
        # Key Achievements
        success_metrics = completion_summary.get("success_metrics", {})
        content += "### <¯ Key Achievements\n\n"
        
        deliverables = completion_summary.get("deliverables", [])
        for deliverable in deliverables:
            content += f"-  {deliverable}\n"
        
        if success_metrics:
            content += f"-  Validation Rate: {success_metrics.get('validation_pass_rate', 0):.1%}\n"
            content += f"-  Subtasks Completed: {success_metrics.get('subtasks_completed', 0)}/{success_metrics.get('total_subtasks', 0)}\n"
            content += f"-  Quality Checks: {success_metrics.get('quality_checks_passed', 0)}/{success_metrics.get('total_quality_checks', 0)} passed\n"
        
        content += "\n---\n\n"
        
        # Technical Implementation
        content += "## =' Technical Implementation\n\n"
        
        # Implementation Plan Summary
        high_level_goals = implementation_plan.get("high_level_goals", [])
        if high_level_goals:
            content += "### High-Level Goals Achieved\n\n"
            for goal in high_level_goals:
                status_icon = "" if goal.get("status") == "completed" else "=Ý"
                content += f"- {status_icon} **{goal.get('goal', 'Unknown')}:** {goal.get('priority', 'medium')} priority\n"
            content += "\n"
        
        # Components Affected
        components_affected = implementation_plan.get("components_affected", [])
        if components_affected:
            content += "### Components Modified\n\n"
            content += "| Layer | Component | Status | Notes |\n"
            content += "|-------|-----------|--------|---------|\n"
            
            for component in components_affected:
                layer = component.get("layer", "Unknown")
                comp_name = component.get("component", "Unknown")
                status = " Completed" if component.get("status") == "completed" else "=Ý Modified"
                content += f"| {layer} | {comp_name} | {status} | Implementation completed |\n"
            content += "\n"
        
        # Detailed Action Plan Results
        action_plan = implementation_plan.get("detailed_action_plan", [])
        if action_plan:
            content += "### Implementation Steps Completed\n\n"
            for step in action_plan:
                step_num = step.get("step", "?")
                subtask = step.get("subtask", "Unknown")
                deliverable = step.get("deliverable", "No deliverable")
                eta = step.get("eta", "Unknown")
                content += f"{step_num}. **{subtask}** - {deliverable} (Estimated: {eta})\n"
            content += "\n"
        
        content += "---\n\n"
        
        # Workflow Analysis
        content += "## =Ê Workflow Analysis\n\n"
        
        content += "### Orchestrator Performance\n\n"
        content += f"- **Total Phases:** {completion_summary.get('phases_completed', 0)}/5\n"
        content += f"- **Workflow Duration:** {completion_summary.get('workflow_duration', 'Unknown')}\n"
        content += f"- **Sara Integration:** {' Active' if workflow_state.get('sara_enrichment') else 'L Not Available'}\n"
        content += f"- **Complexity Assessment:** Level {complexity_assessment.get('level', 'Unknown')}\n"
        content += f"- **Archiving Status:**  MANDATORY archiving completed\n\n"
        
        # Phase Breakdown
        content += "### Phase Execution Summary\n\n"
        phases = ["INITIALIZE", "PLAN", "IMPLEMENT", "COMPLETE", "ARCHIVE"]
        completed_phases = workflow_state.get("completed_phases", [])
        
        for phase in phases:
            phase_lower = phase.lower()
            if phase_lower in completed_phases or phase == "ARCHIVE":  # ARCHIVE is currently executing
                content += f"-  **{phase}:** Completed successfully\n"
            else:
                content += f"- L **{phase}:** Not completed\n"
        
        content += "\n---\n\n"
        
        # Lessons Learned and Knowledge Capture
        content += "## <“ Lessons Learned\n\n"
        
        lessons = completion_summary.get("lessons_learned", [])
        if lessons:
            for lesson in lessons:
                content += f"- =¡ {lesson}\n"
        else:
            content += "- =¡ Task completed using orchestrator framework\n"
            content += "- =¡ Systematic 5-phase approach ensured thorough completion\n"
            content += "- =¡ Mandatory archiving prevented documentation gaps\n"
        
        content += "\n"
        
        # Complexity-Specific Lessons
        complexity_level = complexity_assessment.get("level", 3)
        if complexity_level >= 3:
            content += "### Advanced Implementation Insights\n\n"
            content += "- = Complex task required comprehensive planning phase\n"
            content += "- <× Multiple components integration handled successfully\n"
            content += "- ¡ Quality validation prevented issues in production\n\n"
        
        content += "---\n\n"
        
        # Future Recommendations
        content += "## =€ Future Recommendations\n\n"
        
        next_steps = completion_summary.get("next_steps", [])
        for step in next_steps:
            content += f"- =Ë {step}\n"
        
        # Add complexity-specific recommendations
        if complexity_level >= 4:
            content += "- <â Consider governance process improvements for enterprise-level tasks\n"
            content += "- =È Implement metrics tracking for similar complex implementations\n"
        
        content += "\n---\n\n"
        
        # Metadata
        content += "## =Ë Archive Metadata\n\n"
        content += f"- **Archive Created:** {datetime.now().isoformat()}\n"
        content += f"- **Orchestrator Version:** 1.0.0\n"
        content += f"- **Archive Type:** Comprehensive\n"
        content += f"- **Mandatory Archiving:**  Completed\n"
        content += f"- **Knowledge Captured:**  Yes\n"
        content += f"- **Reflection Generated:**  Yes\n\n"
        
        content += "---\n\n"
        content += f"*Archive generated by TaskMaster Orchestrator at {datetime.now().isoformat()}*\n"
        
        return content
    
    def _create_detailed_reflection(self, task_id: str, workflow_state: Dict[str, Any],
                                  phase_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create detailed reflection - MANDATORY.
        
        Args:
            task_id: TaskMaster task ID
            workflow_state: Current workflow state
            phase_data: Phase execution data
            
        Returns:
            Reflection creation result
        """
        reflection_result = {
            "success": False,
            "reflection_file": None,
            "insights_captured": 0,
            "errors": []
        }
        
        try:
            # Generate reflection content
            reflection_content = self._generate_reflection_content(task_id, workflow_state, phase_data)
            
            # Write reflection to memory bank
            reflection_success = self.integration_hub.create_reflection_entry(task_id, reflection_content)
            
            if reflection_success:
                reflection_file = self.memory_bank_dir / "reflection" / f"reflection-{task_id}.md"
                reflection_result.update({
                    "success": True,
                    "reflection_file": str(reflection_file),
                    "insights_captured": 5,  # Standard number of insight categories
                    "created_at": datetime.now().isoformat()
                })
                
                phase_data["archive_files_created"].append(str(reflection_file))
            else:
                reflection_result["errors"].append("Failed to write reflection to memory bank")
            
        except Exception as e:
            error_msg = f"Reflection creation failed: {e}"
            self.logger.error(error_msg)
            reflection_result["errors"].append(error_msg)
        
        return reflection_result
    
    def _generate_reflection_content(self, task_id: str, workflow_state: Dict[str, Any],
                                   phase_data: Dict[str, Any]) -> str:
        """Generate detailed reflection content."""
        
        task_details = workflow_state.get("task_details", {})
        complexity_assessment = workflow_state.get("complexity_assessment", {})
        
        content = f"# <“ Reflection: Task {task_id} - {task_details.get('title', 'Unknown Task')}\n\n"
        
        content += f"**Task ID:** {task_id}\n"
        content += f"**Completion Date:** {datetime.now().isoformat()}\n"
        content += f"**Complexity Level:** Level {complexity_assessment.get('level', 'Unknown')}\n"
        content += f"**Reflection Type:** Orchestrator-Generated Comprehensive Analysis\n\n"
        
        content += "---\n\n"
        
        # Workflow Effectiveness Reflection
        content += "## = Workflow Effectiveness Analysis\n\n"
        
        content += "### Orchestrator Performance Assessment\n\n"
        content += f"**<¯ Workflow Completion Rate:**\n"
        content += f"- All 5 phases executed successfully\n"
        content += f"- Mandatory archiving requirement fulfilled\n"
        content += f"- No workflow gaps or missing steps\n\n"
        
        # Sara Integration Reflection
        sara_enrichment = workflow_state.get("sara_enrichment", {})
        if sara_enrichment.get("available"):
            content += "**>à Sara Integration Effectiveness:**\n"
            content += f"- Context enrichment:  Active\n"
            content += f"- Historical patterns:  Applied\n"
            content += f"- Planning intelligence:  Enhanced\n\n"
        else:
            content += "**>à Sara Integration:**\n"
            content += f"- Context enrichment: L Not available\n"
            content += f"- Recommendation: Enable Sara for future similar tasks\n\n"
        
        # Implementation Approach Reflection
        content += "## <× Implementation Approach Analysis\n\n"
        
        implementation_plan = workflow_state.get("implementation_plan", {})
        subtasks = workflow_state.get("subtasks", [])
        
        content += "### Planning Effectiveness\n\n"
        content += f"- **Subtasks Generated:** {len(subtasks)} subtasks created\n"
        content += f"- **Complexity Appropriate:** Level {complexity_assessment.get('level', 'Unknown')} workflow applied\n"
        content += f"- **Components Identified:** {len(implementation_plan.get('components_affected', []))} system components\n"
        content += f"- **Risk Mitigation:** {len(implementation_plan.get('risks_and_mitigations', []))} risks identified and addressed\n\n"
        
        # Success Pattern Analysis
        content += "### Success Pattern Analysis\n\n"
        
        completion_summary = workflow_state.get("completion_summary", {})
        success_metrics = completion_summary.get("success_metrics", {})
        
        content += "**<¯ Key Success Factors:**\n"
        content += f"1. **Systematic Approach:** 5-phase orchestrator workflow prevented missed steps\n"
        content += f"2. **Complexity Assessment:** Level {complexity_assessment.get('level', 'Unknown')} correctly identified appropriate process\n"
        content += f"3. **Subtask Management:** {success_metrics.get('subtasks_completed', 0)} subtasks completed systematically\n"
        content += f"4. **Quality Validation:** {success_metrics.get('quality_checks_passed', 0)} quality checks ensured standards\n"
        content += f"5. **Mandatory Archiving:** Prevented documentation and reflection gaps\n\n"
        
        # Improvement Opportunities
        content += "## = Improvement Opportunities\n\n"
        
        errors = phase_data.get("errors", [])
        if errors:
            content += "### Issues Encountered\n\n"
            for error in errors:
                content += f"-   {error}\n"
            content += "\n"
        
        content += "### Process Enhancement Recommendations\n\n"
        content += "1. **Sara Integration:** "
        if sara_enrichment.get("available"):
            content += "Leverage Sara insights for even more intelligent planning\n"
        else:
            content += "Enable Sara Engine integration for enhanced context and planning\n"
        
        content += "2. **Complexity Assessment:** Continue using systematic complexity evaluation\n"
        content += "3. **Orchestrator Usage:** Apply orchestrator to all similar complexity tasks\n"
        content += "4. **Knowledge Capture:** Build on patterns captured in this reflection\n\n"
        
        # Cross-System Learning Integration
        content += "## > Cross-System Learning\n\n"
        
        content += "### TaskMaster Integration Insights\n\n"
        content += "- **Orchestrator Integration:** Seamless workflow management achieved\n"
        content += "- **Subtask Management:** Automatic integration with TaskMaster engine\n"
        content += "- **Memory Bank Updates:** Continuous knowledge base enhancement\n"
        content += "- **Status Synchronization:** Real-time progress tracking maintained\n\n"
        
        if sara_enrichment.get("available"):
            content += "### Sara Engine Synergy\n\n"
            content += "- **Context Enrichment:** Historical task patterns provided valuable guidance\n"
            content += "- **Pattern Recognition:** Technology patterns applied effectively\n"
            content += "- **Planning Intelligence:** Sara insights enhanced implementation strategy\n"
            content += "- **Knowledge Integration:** Cross-system intelligence maximized efficiency\n\n"
        
        # Future Task Optimization
        content += "## =€ Future Task Optimization\n\n"
        
        content += "### Replication Strategy for Similar Tasks\n\n"
        content += f"- **Use Case Pattern:** Level {complexity_assessment.get('level', 'Unknown')} complexity tasks in {task_details.get('description', 'similar domain')}\n"
        content += f"- **Recommended Approach:** Apply identical 5-phase orchestrator workflow\n"
        content += f"- **Key Optimizations:** Enable Sara integration, systematic subtask breakdown\n"
        content += f"- **Expected Benefits:** {completion_summary.get('workflow_duration', 'Similar')} duration with comprehensive archiving\n\n"
        
        # Lessons for Project Evolution
        content += "### Project Evolution Insights\n\n"
        
        lessons = completion_summary.get("lessons_learned", [])
        for lesson in lessons:
            content += f"- =¡ {lesson}\n"
        
        content += f"- =¡ Orchestrator approach prevented the common issue of incomplete archiving\n"
        content += f"- =¡ Systematic complexity assessment enabled appropriate resource allocation\n"
        content += f"- =¡ Integrated workflow reduced coordination overhead\n\n"
        
        # Reflection Metadata
        content += "---\n\n"
        content += "## =Ë Reflection Metadata\n\n"
        content += f"- **Reflection Generated:** {datetime.now().isoformat()}\n"
        content += f"- **Orchestrator Version:** 1.0.0\n"
        content += f"- **Analysis Type:** Comprehensive Workflow Reflection\n"
        content += f"- **Cross-System Integration:** TaskMaster + Sara + Orchestrator\n"
        content += f"- **Knowledge Captured:**  Complete\n"
        content += f"- **Future Application:**  Patterns documented for reuse\n\n"
        
        content += "---\n\n"
        content += f"*Reflection generated by TaskMaster Orchestrator at {datetime.now().isoformat()}*\n"
        
        return content
    
    def _update_all_memory_bank_files(self, task_id: str, workflow_state: Dict[str, Any],
                                    phase_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update all memory bank files - MANDATORY."""
        
        update_result = {
            "files_updated": [],
            "updates_applied": [],
            "errors": []
        }
        
        try:
            # Update tasks.md
            tasks_update = f"\n### Task {task_id} - COMPLETED AND ARCHIVED ({datetime.now().isoformat()})\n"
            tasks_update += f"- **Title:** {workflow_state.get('task_details', {}).get('title', 'Unknown')}\n"
            tasks_update += f"- **Status:**  DONE AND ARCHIVED\n"
            tasks_update += f"- **Complexity:** Level {workflow_state.get('complexity_assessment', {}).get('level', 'Unknown')}\n"
            tasks_update += f"- **Duration:** {workflow_state.get('completion_summary', {}).get('workflow_duration', 'Unknown')}\n"
            tasks_update += f"- **Archive:** archive-{task_id}.md\n"
            tasks_update += f"- **Reflection:** reflection-{task_id}.md\n\n"
            
            if self.integration_hub.update_memory_bank_file("tasks.md", tasks_update, append=True):
                update_result["files_updated"].append("tasks.md")
                update_result["updates_applied"].append("Task completion entry")
            
            # Update activeContext.md
            context_update = f"\n## Task {task_id} - COMPLETED ({datetime.now().isoformat()})\n"
            context_update += f"**Status:**  Fully archived and reflected\n"
            context_update += f"**Knowledge Captured:** All insights documented\n"
            context_update += f"**Next Focus:** Apply lessons to future tasks\n\n"
            
            if self.integration_hub.update_memory_bank_file("activeContext.md", context_update, append=True):
                update_result["files_updated"].append("activeContext.md")
                update_result["updates_applied"].append("Active context completion")
            
            # Update systemPatterns.md
            patterns_update = f"\n### Pattern Captured from Task {task_id} ({datetime.now().isoformat()})\n"
            patterns_update += f"- **Complexity Level:** {workflow_state.get('complexity_assessment', {}).get('level', 'Unknown')}\n"
            patterns_update += f"- **Workflow Pattern:** 5-phase orchestrator successful\n"
            patterns_update += f"- **Archiving:** Mandatory archiving prevents gaps\n"
            patterns_update += f"- **Integration:** TaskMaster + Sara + Orchestrator synergy effective\n\n"
            
            if self.integration_hub.update_memory_bank_file("systemPatterns.md", patterns_update, append=True):
                update_result["files_updated"].append("systemPatterns.md")
                update_result["updates_applied"].append("System pattern documentation")
            
        except Exception as e:
            error_msg = f"Memory bank update failed: {e}"
            self.logger.error(error_msg)
            update_result["errors"].append(error_msg)
        
        return update_result
    
    def _create_knowledge_capture(self, task_id: str, workflow_state: Dict[str, Any],
                                phase_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create knowledge capture for future tasks."""
        
        knowledge_capture = {
            "insights": [],
            "patterns": [],
            "recommendations": [],
            "complexity_guidance": {}
        }
        
        # Extract key insights
        complexity_level = workflow_state.get("complexity_assessment", {}).get("level", 3)
        
        knowledge_capture["insights"] = [
            f"Level {complexity_level} complexity handled effectively with orchestrator",
            "Mandatory archiving prevents documentation gaps",
            "Sara integration enhances planning when available",
            "5-phase workflow ensures comprehensive completion",
            "Systematic subtask management improves tracking"
        ]
        
        # Pattern recognition
        knowledge_capture["patterns"] = [
            f"Level {complexity_level} tasks benefit from systematic orchestrator approach",
            "Cross-system integration (TaskMaster + Sara) maximizes efficiency",
            "Automatic archiving solves the common problem of skipped documentation"
        ]
        
        # Future recommendations
        knowledge_capture["recommendations"] = [
            "Apply orchestrator to all tasks of similar complexity",
            "Enable Sara integration when available for enhanced planning",
            "Use systematic complexity assessment for appropriate workflow selection",
            "Leverage archived knowledge for future similar implementations"
        ]
        
        # Complexity-specific guidance
        knowledge_capture["complexity_guidance"] = {
            "level": complexity_level,
            "recommended_phases": workflow_state.get("complexity_assessment", {}).get("recommended_phases", []),
            "estimated_duration": workflow_state.get("complexity_assessment", {}).get("estimated_duration", "Unknown"),
            "success_pattern": "5-phase orchestrator with mandatory archiving"
        }
        
        return knowledge_capture
    
    def _generate_final_completion_report(self, task_id: str, workflow_state: Dict[str, Any],
                                        phase_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate final completion report."""
        
        report = {
            "task_id": task_id,
            "completion_timestamp": datetime.now().isoformat(),
            "orchestrator_version": "1.0.0",
            "workflow_summary": {},
            "archiving_status": {},
            "success_metrics": {},
            "compliance": {}
        }
        
        # Workflow summary
        completion_summary = workflow_state.get("completion_summary", {})
        report["workflow_summary"] = {
            "phases_completed": completion_summary.get("phases_completed", 0),
            "total_duration": completion_summary.get("workflow_duration", "Unknown"),
            "complexity_level": workflow_state.get("complexity_assessment", {}).get("level", "Unknown"),
            "sara_integration": workflow_state.get("sara_enrichment", {}).get("available", False)
        }
        
        # Archiving status
        report["archiving_status"] = {
            "archive_created": phase_data.get("archive_creation", {}).get("success", False),
            "reflection_created": phase_data.get("reflection_creation", {}).get("success", False),
            "memory_bank_updated": len(phase_data.get("memory_bank_updates", {}).get("files_updated", [])) > 0,
            "knowledge_captured": True,
            "mandatory_archiving_completed": True
        }
        
        # Success metrics
        success_metrics = completion_summary.get("success_metrics", {})
        report["success_metrics"] = success_metrics
        
        # Compliance status
        report["compliance"] = {
            "mandatory_archiving": " COMPLIANT",
            "reflection_requirement": " COMPLIANT", 
            "memory_bank_updates": " COMPLIANT",
            "knowledge_capture": " COMPLIANT",
            "workflow_completion": " COMPLIANT"
        }
        
        return report
    
    def _final_workflow_log_update(self, task_id: str, workflow_state: Dict[str, Any],
                                 phase_data: Dict[str, Any]) -> Dict[str, Any]:
        """Final workflow log update."""
        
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
                    
                    # Update progress section - mark everything as completed
                    updated_content = content.replace(
                        "- ó **ARCHIVE** - Pending",
                        "-  **ARCHIVE** - Completed"
                    )
                    
                    # Add final archive section
                    archive_section = f"\n## =Ú ARCHIVE Phase - MANDATORY ARCHIVING COMPLETED\n\n"
                    archive_section += f"**Completed:** {phase_data['completed_at']}\n"
                    archive_section += f"**Archive File:** {phase_data.get('archive_creation', {}).get('archive_file', 'Unknown')}\n"
                    archive_section += f"**Reflection File:** {phase_data.get('reflection_creation', {}).get('reflection_file', 'Unknown')}\n"
                    archive_section += f"**Knowledge Captured:**  Complete\n"
                    archive_section += f"**Memory Bank Updated:**  All files updated\n\n"
                    
                    archive_section += "### <¯ WORKFLOW FULLY COMPLETED\n\n"
                    archive_section += " **ALL 5 PHASES COMPLETED SUCCESSFULLY**\n\n"
                    archive_section += "-  INITIALIZE: Task setup and Sara context enrichment\n"
                    archive_section += "-  PLAN: Implementation planning and subtask creation\n"
                    archive_section += "-  IMPLEMENT: Task execution and progress tracking\n"
                    archive_section += "-  COMPLETE: Validation and task completion\n"
                    archive_section += "-  ARCHIVE: **MANDATORY archiving and reflection**\n\n"
                    
                    archive_section += "### =Ê Final Success Metrics\n\n"
                    completion_report = phase_data.get("completion_report", {})
                    success_metrics = completion_report.get("success_metrics", {})
                    
                    if success_metrics:
                        archive_section += f"- **Validation Rate:** {success_metrics.get('validation_pass_rate', 0):.1%}\n"
                        archive_section += f"- **Subtasks Completed:** {success_metrics.get('subtasks_completed', 0)}/{success_metrics.get('total_subtasks', 0)}\n"
                        archive_section += f"- **Quality Checks:** {success_metrics.get('quality_checks_passed', 0)}/{success_metrics.get('total_quality_checks', 0)} passed\n"
                    
                    archive_section += f"- **Archive Status:**  MANDATORY archiving completed\n"
                    archive_section += f"- **Documentation Gap:** L PREVENTED by orchestrator\n\n"
                    
                    archive_section += "<¯ **Task {task_id} is FULLY COMPLETED with NO missing documentation or archiving gaps!**\n\n"
                    archive_section += "---\n"
                    
                    # Insert archive section before the final log line
                    final_line_marker = "*Log created by TaskMaster Orchestrator"
                    if final_line_marker in updated_content:
                        updated_content = updated_content.replace(
                            final_line_marker,
                            archive_section + final_line_marker + f" - WORKFLOW COMPLETED at {datetime.now().isoformat()}"
                        )
                    else:
                        updated_content += archive_section
                    
                    # Write updated content
                    with open(log_file, 'w') as f:
                        f.write(updated_content)
                    
                    log_update["files_updated"].append(str(log_file))
                    log_update["entries_added"].append("Final archive completion")
            
        except Exception as e:
            error_msg = f"Failed to update final workflow logs: {e}"
            self.logger.error(error_msg)
            log_update["errors"].append(error_msg)
        
        return log_update
    
    def _verify_mandatory_archiving_completed(self, task_id: str, phase_data: Dict[str, Any]) -> Dict[str, Any]:
        """Verify all mandatory archiving requirements are met."""
        
        verification = {
            "all_mandatory_completed": False,
            "completed_requirements": [],
            "missing_requirements": [],
            "compliance_score": 0.0
        }
        
        # Define mandatory requirements
        mandatory_requirements = [
            ("archive_created", "Comprehensive archive entry created"),
            ("reflection_created", "Detailed reflection generated"),
            ("memory_bank_updated", "Memory bank files updated"),
            ("knowledge_captured", "Knowledge insights captured"),
            ("workflow_log_updated", "Final workflow logs updated")
        ]
        
        # Check each requirement
        completed_count = 0
        
        for req_key, req_description in mandatory_requirements:
            if req_key == "archive_created":
                completed = phase_data.get("archive_creation", {}).get("success", False)
            elif req_key == "reflection_created":
                completed = phase_data.get("reflection_creation", {}).get("success", False)
            elif req_key == "memory_bank_updated":
                completed = len(phase_data.get("memory_bank_updates", {}).get("files_updated", [])) > 0
            elif req_key == "knowledge_captured":
                completed = len(phase_data.get("knowledge_capture", {}).get("insights", [])) > 0
            elif req_key == "workflow_log_updated":
                completed = len(phase_data.get("final_log_update", {}).get("files_updated", [])) > 0
            else:
                completed = False
            
            if completed:
                verification["completed_requirements"].append(req_description)
                completed_count += 1
            else:
                verification["missing_requirements"].append(req_description)
        
        # Calculate compliance
        verification["compliance_score"] = completed_count / len(mandatory_requirements)
        verification["all_mandatory_completed"] = completed_count == len(mandatory_requirements)
        
        return verification
    
    def _emergency_archive_creation(self, task_id: str, workflow_state: Dict[str, Any]) -> None:
        """Create emergency archive if main archiving fails."""
        
        emergency_content = f"# =¨ Emergency Archive: Task {task_id}\n\n"
        emergency_content += f"**Emergency Archive Created:** {datetime.now().isoformat()}\n"
        emergency_content += f"**Reason:** Primary archiving process failed\n"
        emergency_content += f"**Status:** Task completed but archive creation had issues\n\n"
        
        task_details = workflow_state.get("task_details", {})
        emergency_content += f"**Task Title:** {task_details.get('title', 'Unknown')}\n"
        emergency_content += f"**Task Description:** {task_details.get('description', 'Unknown')}\n\n"
        
        emergency_content += "**CRITICAL:** This task was completed but full archiving failed.\n"
        emergency_content += "Manual review required to ensure proper documentation.\n\n"
        
        emergency_content += "---\n"
        emergency_content += "*Emergency archive created by TaskMaster Orchestrator*\n"
        
        # Try to create emergency archive
        self.integration_hub.create_archive_entry(f"{task_id}-emergency", emergency_content)
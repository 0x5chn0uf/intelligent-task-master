"""
TaskMaster Orchestrator - Streamlined 5-Phase Workflow System

This module provides an automated orchestrator for TaskMaster workflows that:
- Integrates with Sara Engine for context enrichment
- Manages 5-phase streamlined workflow (INITIALIZE -> PLAN -> IMPLEMENT -> COMPLETE -> ARCHIVE)
- Enforces mandatory completion of all phases including archiving and reflection
- Provides checkpoint-based recovery for interrupted workflows
- Automatically integrates subtasks into TaskMaster engine
- Updates memory bank files throughout workflow execution
"""

from .core.orchestrator import TaskOrchestrator
from .core.workflow_engine import WorkflowEngine
from .core.state_manager import StateManager
from .core.integration_hub import IntegrationHub
from .core.sara_enrichment import SaraEnrichment

__version__ = "1.0.0"
__all__ = [
    "TaskOrchestrator", 
    "WorkflowEngine", 
    "StateManager", 
    "IntegrationHub", 
    "SaraEnrichment"
]
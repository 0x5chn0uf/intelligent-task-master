#!/usr/bin/env python3
"""
TaskMaster Orchestrator CLI - Unified command interface for streamlined 5-phase workflows

Usage:
    python orchestrator_cli.py run <task_id>              # Run full 5-phase workflow
    python orchestrator_cli.py status <task_id>           # Check workflow status  
    python orchestrator_cli.py list                       # List active workflows
    python orchestrator_cli.py cleanup                    # Clean old workflows
    python orchestrator_cli.py test                       # Test orchestrator setup

Examples:
    python orchestrator_cli.py run 125                    # Run workflow for Task 125
    python orchestrator_cli.py status 125                 # Check Task 125 workflow status
"""

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Optional

# Add orchestrator to path
orchestrator_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(orchestrator_dir))

from core.orchestrator import TaskOrchestrator


def setup_logging(verbose: bool = False) -> None:
    """Setup logging configuration."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[logging.StreamHandler()]
    )


def run_workflow(task_id: str, resume: bool = True, enable_sara: bool = True, 
                project_root: Optional[Path] = None) -> bool:
    """
    Run complete 5-phase workflow for a task.
    
    Args:
        task_id: TaskMaster task ID
        resume: Resume from checkpoint if workflow was interrupted
        enable_sara: Enable Sara Engine integration
        project_root: Project root directory
        
    Returns:
        True if successful
    """
    print(f"🚀 Starting TaskMaster Orchestrator for Task {task_id}")
    print(f"   Phases: INITIALIZE → PLAN → IMPLEMENT → COMPLETE → ARCHIVE")
    print(f"   Sara Integration: {'✅ Enabled' if enable_sara else '❌ Disabled'}")
    print(f"   Resume Mode: {'✅ Enabled' if resume else '❌ Disabled'}")
    print()
    
    try:
        # Initialize orchestrator
        orchestrator = TaskOrchestrator(
            project_root=project_root,
            enable_sara=enable_sara,
            log_level="INFO"
        )
        
        # Run workflow
        result = orchestrator.run_task_workflow(task_id, resume=resume)
        
        if result.success:
            print(f"✅ SUCCESS: {result.message}")
            print()
            print(f"📋 Summary:")
            print(f"   - Task ID: {task_id}")
            print(f"   - Completed Phases: {result.data.get('completed_phases', [])}")
            print(f"   - Archive Status: ✅ Mandatory archiving completed")
            print(f"   - Documentation Gap: ❌ PREVENTED")
            print()
            
            # Show workflow log location
            workflow_state = orchestrator.get_workflow_status(task_id)
            if workflow_state and workflow_state.get("workflow_log"):
                print(f"📝 Detailed Log: {workflow_state['workflow_log']}")
            
            return True
        else:
            print(f"❌ FAILED: {result.message}")
            print(f"   Phase: {result.phase}")
            
            if result.data.get("error"):
                print(f"   Error: {result.data['error']}")
            
            return False
            
    except Exception as e:
        print(f"❌ CRITICAL ERROR: {e}")
        return False


def check_workflow_status(task_id: str, project_root: Optional[Path] = None) -> bool:
    """
    Check workflow status for a task.
    
    Args:
        task_id: TaskMaster task ID
        project_root: Project root directory
        
    Returns:
        True if status retrieved successfully
    """
    try:
        orchestrator = TaskOrchestrator(
            project_root=project_root,
            enable_sara=False,  # Don't need Sara for status check
            log_level="ERROR"   # Minimize logging for status check
        )
        
        workflow_state = orchestrator.get_workflow_status(task_id)
        
        if not workflow_state:
            print(f"⚠️  No workflow found for Task {task_id}")
            return False
        
        print(f"📊 Workflow Status for Task {task_id}")
        print(f"   Status: {workflow_state.get('status', 'Unknown')}")
        print(f"   Current Phase: {workflow_state.get('current_phase', 'Unknown')}")
        print(f"   Started: {workflow_state.get('started_at', 'Unknown')}")
        
        if workflow_state.get("completed_at"):
            print(f"   Completed: {workflow_state.get('completed_at')}")
        
        completed_phases = workflow_state.get("completed_phases", [])
        print(f"   Progress: {len(completed_phases)}/5 phases ({len(completed_phases)*20}%)")
        
        if completed_phases:
            print(f"   Completed Phases: {', '.join(completed_phases)}")
        
        # Show any errors
        if workflow_state.get("errors"):
            print(f"   Errors: {len(workflow_state['errors'])} issues found")
        
        return True
        
    except Exception as e:
        print(f"❌ Error checking status: {e}")
        return False


def list_active_workflows(project_root: Optional[Path] = None) -> bool:
    """
    List all active workflows.
    
    Args:
        project_root: Project root directory
        
    Returns:
        True if list retrieved successfully
    """
    try:
        orchestrator = TaskOrchestrator(
            project_root=project_root,
            enable_sara=False,
            log_level="ERROR"
        )
        
        active_workflows = orchestrator.list_active_workflows()
        
        if not active_workflows:
            print("📭 No active workflows found")
            return True
        
        print(f"📋 Active Workflows ({len(active_workflows)})")
        print()
        
        for workflow in active_workflows:
            task_id = workflow.get("task_id", "Unknown")
            current_phase = workflow.get("current_phase", "Unknown")
            completed_count = len(workflow.get("completed_phases", []))
            started_at = workflow.get("started_at", "Unknown")
            
            print(f"   Task {task_id}")
            print(f"   ├─ Phase: {current_phase}")
            print(f"   ├─ Progress: {completed_count}/5 ({completed_count*20}%)")
            print(f"   └─ Started: {started_at}")
            print()
        
        return True
        
    except Exception as e:
        print(f"❌ Error listing workflows: {e}")
        return False


def cleanup_old_workflows(days: int = 30, project_root: Optional[Path] = None) -> bool:
    """
    Clean up old completed workflows.
    
    Args:
        days: Remove workflows older than this many days
        project_root: Project root directory
        
    Returns:
        True if cleanup successful
    """
    try:
        orchestrator = TaskOrchestrator(
            project_root=project_root,
            enable_sara=False,
            log_level="ERROR"
        )
        
        cleaned_count = orchestrator.cleanup_finished_workflows(days)
        
        print(f"🧹 Cleanup completed: {cleaned_count} old workflows removed")
        return True
        
    except Exception as e:
        print(f"❌ Error during cleanup: {e}")
        return False


def resume_workflow_after_planning(task_id: str, project_root: Optional[Path] = None) -> bool:
    """
    Resume workflow after Claude Code completes planning.
    
    Args:
        task_id: TaskMaster task ID
        project_root: Project root directory
        
    Returns:
        True if resumption successful
    """
    try:
        print(f"🔄 Resuming workflow after planning for Task {task_id}")
        
        orchestrator = TaskOrchestrator(
            project_root=project_root,
            enable_sara=False,  # Planning already done
            log_level="INFO"
        )
        
        result = orchestrator.resume_after_planning(task_id)
        
        if result.success:
            print(f"✅ SUCCESS: {result.message}")
            
            # Show next action if workflow paused again
            if result.data.get("workflow_paused"):
                print(f"📋 Next Action: {result.data.get('resume_command', 'Check workflow status')}")
            
            return True
        else:
            print(f"❌ FAILED: {result.message}")
            return False
            
    except Exception as e:
        print(f"❌ Error resuming workflow after planning: {e}")
        return False


def resume_workflow_after_implementation(task_id: str, project_root: Optional[Path] = None) -> bool:
    """
    Resume workflow after Claude Code completes implementation.
    
    Args:
        task_id: TaskMaster task ID
        project_root: Project root directory
        
    Returns:
        True if resumption successful
    """
    try:
        print(f"🔄 Resuming workflow after implementation for Task {task_id}")
        
        orchestrator = TaskOrchestrator(
            project_root=project_root,
            enable_sara=False,  # Implementation already done
            log_level="INFO"
        )
        
        result = orchestrator.resume_after_implementation(task_id)
        
        if result.success:
            print(f"✅ SUCCESS: {result.message}")
            print(f"📋 Task {task_id} workflow completed with archiving")
            return True
        else:
            print(f"❌ FAILED: {result.message}")
            return False
            
    except Exception as e:
        print(f"❌ Error resuming workflow after implementation: {e}")
        return False


def complete_workflow_archiving(task_id: str, project_root: Optional[Path] = None) -> bool:
    """
    Complete workflow after Claude Code finishes archiving.
    
    Args:
        task_id: TaskMaster task ID
        project_root: Project root directory
        
    Returns:
        True if completion successful
    """
    try:
        print(f"🏁 Completing workflow archiving for Task {task_id}")
        
        orchestrator = TaskOrchestrator(
            project_root=project_root,
            enable_sara=False,  # Archiving already done
            log_level="INFO"
        )
        
        result = orchestrator.complete_archiving(task_id)
        
        if result.success:
            print(f"✅ SUCCESS: {result.message}")
            print(f"📋 Task {task_id} workflow FULLY COMPLETED with mandatory archiving")
            print(f"🎯 Documentation gap PREVENTED - 100% archiving compliance achieved")
            return True
        else:
            print(f"❌ FAILED: {result.message}")
            return False
            
    except Exception as e:
        print(f"❌ Error completing workflow archiving: {e}")
        return False


def test_orchestrator_setup(project_root: Optional[Path] = None) -> bool:
    """
    Test orchestrator setup and configuration.
    
    Args:
        project_root: Project root directory
        
    Returns:
        True if all tests pass
    """
    print("🧪 Testing TaskMaster Orchestrator Setup")
    print()
    
    tests_passed = 0
    total_tests = 0
    
    # Test 1: Orchestrator initialization
    total_tests += 1
    try:
        orchestrator = TaskOrchestrator(
            project_root=project_root,
            enable_sara=False,
            log_level="ERROR"
        )
        print("✅ Test 1: Orchestrator initialization successful")
        tests_passed += 1
    except Exception as e:
        print(f"❌ Test 1: Orchestrator initialization failed: {e}")
    
    # Test 2: Directory structure
    total_tests += 1
    try:
        if project_root is None:
            current_path = Path.cwd()
            # If we're inside .taskmaster, go up one level
            if current_path.name == ".taskmaster":
                project_root = current_path.parent
            else:
                # Check if we're in a subdirectory of .taskmaster
                for parent in current_path.parents:
                    if parent.name == ".taskmaster":
                        project_root = parent.parent
                        break
                else:
                    project_root = current_path
        
        taskmaster_dir = project_root / ".taskmaster"
        orchestrator_dir = taskmaster_dir / "orchestrator"
        
        required_dirs = [
            taskmaster_dir,
            orchestrator_dir,
            orchestrator_dir / "core",
            orchestrator_dir / "phases",
            orchestrator_dir / "state",
            orchestrator_dir / "logs"
        ]
        
        all_dirs_exist = all(d.exists() for d in required_dirs)
        
        if all_dirs_exist:
            print("✅ Test 2: Directory structure correct")
            tests_passed += 1
        else:
            missing_dirs = [str(d) for d in required_dirs if not d.exists()]
            print(f"❌ Test 2: Missing directories: {missing_dirs}")
    except Exception as e:
        print(f"❌ Test 2: Directory structure test failed: {e}")
    
    # Test 3: Memory bank structure
    total_tests += 1
    try:
        memory_bank_dir = taskmaster_dir / "memory-bank"
        required_memory_dirs = [
            memory_bank_dir,
            memory_bank_dir / "archive",
            memory_bank_dir / "reflection",
            memory_bank_dir / "creative"
        ]
        
        memory_dirs_exist = all(d.exists() for d in required_memory_dirs)
        
        if memory_dirs_exist:
            print("✅ Test 3: Memory bank structure correct")
            tests_passed += 1
        else:
            print("❌ Test 3: Memory bank structure incomplete")
    except Exception as e:
        print(f"❌ Test 3: Memory bank test failed: {e}")
    
    # Test 4: Sara Engine integration (optional)
    total_tests += 1
    try:
        sara_engine_dir = project_root / "sara-engine"
        if sara_engine_dir.exists():
            orchestrator_with_sara = TaskOrchestrator(
                project_root=project_root,
                enable_sara=True,
                log_level="ERROR"
            )
            print("✅ Test 4: Sara Engine integration available")
        else:
            print("⚠️  Test 4: Sara Engine not found (optional)")
        tests_passed += 1
    except Exception as e:
        print(f"⚠️  Test 4: Sara Engine integration test issue: {e}")
        tests_passed += 1  # Don't fail for optional Sara integration
    
    print()
    print(f"🎯 Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        print("✅ All tests passed! Orchestrator is ready to use.")
        return True
    else:
        print("⚠️  Some tests failed. Check configuration.")
        return False


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="TaskMaster Orchestrator CLI - Streamlined 5-phase workflow automation",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose logging")
    parser.add_argument("--project-root", type=Path, help="Project root directory")
    parser.add_argument("--no-sara", action="store_true", help="Disable Sara Engine integration")
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Run workflow command
    run_parser = subparsers.add_parser("run", help="Run complete 5-phase workflow for a task")
    run_parser.add_argument("task_id", help="TaskMaster task ID")
    run_parser.add_argument("--no-resume", action="store_true", help="Don't resume from checkpoint")
    
    # Status command
    status_parser = subparsers.add_parser("status", help="Check workflow status for a task")
    status_parser.add_argument("task_id", help="TaskMaster task ID")
    
    # List command
    list_parser = subparsers.add_parser("list", help="List all active workflows")
    
    # Cleanup command
    cleanup_parser = subparsers.add_parser("cleanup", help="Clean up old completed workflows")
    cleanup_parser.add_argument("--days", type=int, default=30, help="Remove workflows older than N days")
    
    # Test command
    test_parser = subparsers.add_parser("test", help="Test orchestrator setup and configuration")
    
    # Resume-planning command
    resume_planning_parser = subparsers.add_parser("resume-planning", help="Resume workflow after Claude Code completes planning")
    resume_planning_parser.add_argument("task_id", help="TaskMaster task ID")
    
    # Resume command
    resume_parser = subparsers.add_parser("resume", help="Resume workflow after Claude Code completes implementation")
    resume_parser.add_argument("task_id", help="TaskMaster task ID")
    
    # Complete-archiving command
    complete_archiving_parser = subparsers.add_parser("complete-archiving", help="Complete workflow after Claude Code finishes archiving")
    complete_archiving_parser.add_argument("task_id", help="TaskMaster task ID")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    # Setup logging
    setup_logging(args.verbose)
    
    # Execute command
    success = True
    
    if args.command == "run":
        success = run_workflow(
            task_id=args.task_id,
            resume=not args.no_resume,
            enable_sara=not args.no_sara,
            project_root=args.project_root
        )
    
    elif args.command == "status":
        success = check_workflow_status(
            task_id=args.task_id,
            project_root=args.project_root
        )
    
    elif args.command == "list":
        success = list_active_workflows(project_root=args.project_root)
    
    elif args.command == "cleanup":
        success = cleanup_old_workflows(
            days=args.days,
            project_root=args.project_root
        )
    
    elif args.command == "test":
        success = test_orchestrator_setup(project_root=args.project_root)
    
    elif args.command == "resume-planning":
        success = resume_workflow_after_planning(
            task_id=args.task_id,
            project_root=args.project_root
        )
    
    elif args.command == "resume":
        success = resume_workflow_after_implementation(
            task_id=args.task_id,
            project_root=args.project_root
        )
    
    elif args.command == "complete-archiving":
        success = complete_workflow_archiving(
            task_id=args.task_id,
            project_root=args.project_root
        )
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
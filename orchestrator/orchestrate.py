#!/usr/bin/env python3
"""
Rule-Driven TaskMaster Orchestrator CLI

This is the main entry point for the Rule-Driven TaskMaster Orchestrator.
It operates as a phase-based state machine where isolation rules fundamentally
determine execution behavior, Memory Bank integration, and Claude Code handoffs.

Usage:
    python orchestrate.py --task-id 61
    python orchestrate.py --demo-task "Fix login button"
    python orchestrate.py --demo-task "Implement DeFi timeline API"
"""

import sys
import os
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# Add orchestrator core to path to avoid relative imports
orchestrator_core = Path(__file__).parent / "core"
sys.path.insert(0, str(orchestrator_core))

# Import enhanced orchestrator components
try:
    from isolation_rules_integration import IsolationRulesLoader, ComplexityAnalyzer
    from enhanced_orchestrator import EnhancedTaskMasterOrchestrator
    from rule_driven_orchestrator import RuleDrivenOrchestrator
except ImportError as e:
    print(f"❌ Failed to import orchestrator components: {e}")
    print(f"📁 Current working directory: {os.getcwd()}")
    print(f"📁 Orchestrator core path: {orchestrator_core}")
    sys.exit(1)


def main():
    """Enhanced CLI combining concrete steps with rule-driven behavior"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Enhanced TaskMaster Orchestrator - Concrete Steps + Isolation Rules Integration",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
This orchestrator provides both concrete workflow steps AND rule-driven customization:
- Memory search, code navigation, implementation steps (concrete functionality)
- Rule-driven customization based on task complexity (intelligent adaptation)
- Memory Bank integration for state persistence and Claude Code coordination

Examples:
  # Execute task with concrete steps + rule customization  
  python orchestrate.py --task-id 61
  
  # Demo complexity analysis (shows rule-driven behavior)
  python orchestrate.py --demo-task "Fix login button"          # Level 2: Focused approach
  python orchestrate.py --demo-task "Add preferences page"      # Level 2: Standard steps  
  python orchestrate.py --demo-task "Implement timeline API"    # Level 3: + Creative phase
  python orchestrate.py --demo-task "Redesign architecture"     # Level 4: Comprehensive
  
  # Use pure rule-driven approach (phase-based)
  python orchestrate.py --task-id 61 --rule-driven-only
        """
    )
    parser.add_argument("--task-id", help="TaskMaster task ID to execute")
    parser.add_argument("--demo-task", help="Demo task title for complexity demonstration")
    parser.add_argument("--rule-driven-only", action="store_true", 
                       help="Use pure rule-driven phase-based approach (no concrete steps)")
    parser.add_argument("--project-root", default=".", help="Project root directory")
    
    args = parser.parse_args()
    
    try:
        if args.demo_task:
            # Demo mode - show rule-driven complexity analysis
            print(f"🎯 RULE-DRIVEN ORCHESTRATOR DEMONSTRATION")
            print(f"=" * 60)
            print(f"Demo Task: {args.demo_task}")
            
            # Initialize orchestrator components
            rules_loader = IsolationRulesLoader(args.project_root)
            complexity_analyzer = ComplexityAnalyzer(rules_loader)
            
            # Create demo task info
            task_info = {
                "id": "demo",
                "title": args.demo_task,
                "description": f"Demonstration task: {args.demo_task}",
                "status": "pending"
            }
            
            # Show complexity analysis
            complexity_level, analysis = complexity_analyzer.analyze_task_complexity(task_info)
            
            print(f"\n📊 Isolation Rules Analysis:")
            print(f"   Complexity Level: {complexity_level} ({analysis['level_name']})")
            print(f"   Confidence: {analysis['confidence']}")
            print(f"   Matching Keywords: {analysis.get('matching_keywords', {})}")
            print(f"   Decision Factors: {analysis.get('decision_factors', {})}")
            
            # Show phase sequence based on rules
            phases = ["VAN", "PLAN"]
            if complexity_level >= 3:
                phases.append("CREATIVE")
            phases.extend(["IMPLEMENT", "REFLECT", "ARCHIVE"])
            
            print(f"\n🔄 Phase Sequence (Rule-Driven):")
            for i, phase in enumerate(phases, 1):
                required = "✅" if phase != "CREATIVE" or complexity_level >= 3 else "⚠️"
                print(f"   {i}. {phase} Phase {required}")
            
            # Show rule customizations that would be applied
            level_workflow = rules_loader.get_workflow_steps_for_level(complexity_level)
            
            print(f"\n🔧 Rule Customizations Applied:")
            print(f"   Implementation: {'Comprehensive' if complexity_level >= 3 else 'Focused'}")
            print(f"   Testing: {'Extensive' if complexity_level >= 3 else 'Standard'}")
            print(f"   Creative Phase: {'Required' if complexity_level >= 3 else 'Optional'}")
            print(f"   Archive Strategy: {'Feature Package' if complexity_level >= 3 else 'Basic'}")
            print(f"   Total Workflow Steps: {len(level_workflow)}")
            
            # Show Memory Bank files that would be created
            print(f"\n📁 Memory Bank Files (Primary State):")
            print(f"   - memory-bank/tasks.md (phase progression & rule analysis)")
            print(f"   - memory-bank/activeContext.md (Claude Code integration context)")
            print(f"   - memory-bank/progress.md (phase milestones & verification)")
            if complexity_level >= 3:
                print(f"   - memory-bank/creative-*.md (design decisions)")
            
            print(f"\n🤖 Claude Code Integration:")
            print(f"   - MCP Tools: {'Sara + Serena + TaskMaster' if complexity_level >= 3 else 'Serena + TaskMaster'}")
            print(f"   - Context Depth: {'Comprehensive' if complexity_level >= 3 else 'Focused'}")
            print(f"   - Implementation Strategy: {'Multi-component' if complexity_level >= 3 else 'Single-component'}")
            
            print(f"\n🎯 To execute: python orchestrate.py --task-id <real-task-id>")
            print(f"✅ Rule-driven behavior demonstrated!")
            
        elif args.task_id:
            # Real task orchestration - choose approach based on flag
            if args.rule_driven_only:
                print(f"🚀 Starting Pure Rule-Driven Orchestration for Task {args.task_id}")
                
                orchestrator = RuleDrivenOrchestrator(args.project_root)
                result = orchestrator.orchestrate_task(args.task_id)
                
                print(f"\n✅ Rule-Driven Orchestration Completed!")
                print(f"🎯 Complexity Level: {result['complexity_level']}")
                print(f"🔄 Complexity Changes: {result['complexity_changes']}")
                print(f"📊 Phases: {result['phases_successful']}/{result['phases_executed']} successful")
                print(f"⏱️ Duration: {result['total_duration']:.1f}s")
                print(f"📁 Memory Bank: {result['memory_bank_location']}")
                
                if result['complexity_changes'] > 0:
                    print(f"⚡ Complexity escalation occurred {result['complexity_changes']} times during execution")
                    print(f"📈 Final complexity level adapted based on execution context")
            else:
                print(f"🚀 Starting Enhanced Orchestration for Task {args.task_id}")
                print(f"🔧 Using concrete workflow steps with rule-driven customization")
                
                orchestrator = EnhancedTaskMasterOrchestrator(args.project_root)
                result = orchestrator.execute_workflow(args.task_id)
                
                print(f"\n✅ Enhanced Orchestration Completed!")
                print(f"🎯 Complexity Level: {result['complexity_level']}")
                print(f"🔧 Isolation Rules: {'✅ Applied' if result.get('isolation_rules_applied') else '⚠️ Not Applied'}")
                print(f"📊 Steps Executed: {result['steps_executed']}")
                print(f"⏱️ Duration: {result['total_duration']:.1f}s")
                print(f"📁 Memory Bank: {result['memory_bank_location']}")
                print(f"📄 Workflow Log: {result['workflow_log']}")
                
                print(f"\n🎯 Enhanced Features Delivered:")
                print(f"   ✅ Concrete Steps: Memory search, code navigation, implementation")
                print(f"   ✅ Rule Customization: Step behavior adapted to complexity level")  
                print(f"   ✅ Memory Bank: State persistence and Claude Code context")
                print(f"   ✅ Auto-Verification: Git commits and testing per step")
            
        else:
            print("❌ Error: Either --task-id or --demo-task is required")
            parser.print_help()
            return 1
        
        return 0
        
    except Exception as e:
        print(f"❌ Rule-driven orchestration failed: {e}")
        import traceback
        print("📋 Stack trace:")
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
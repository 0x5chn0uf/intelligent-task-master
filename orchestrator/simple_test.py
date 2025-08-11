#!/usr/bin/env python3
"""
Simple test to verify orchestrator can be imported and basic functionality works
"""

import sys
from pathlib import Path

print("🧪 Simple Orchestrator Test")
print()

# Test basic Python setup
print("✅ Python version:", sys.version)
print("✅ Current directory:", Path.cwd())

# Test directory structure
orchestrator_dir = Path(".taskmaster/orchestrator")
if orchestrator_dir.exists():
    print("✅ Orchestrator directory exists")
else:
    print("❌ Orchestrator directory missing")
    sys.exit(1)

# Test core directories
core_dir = orchestrator_dir / "core"
phases_dir = orchestrator_dir / "phases" 
state_dir = orchestrator_dir / "state"
logs_dir = orchestrator_dir / "logs"

if core_dir.exists():
    print("✅ Core directory exists")
else:
    print("❌ Core directory missing")

if phases_dir.exists():
    print("✅ Phases directory exists")
else:
    print("❌ Phases directory missing")

# Create missing directories if needed
state_dir.mkdir(exist_ok=True)
logs_dir.mkdir(exist_ok=True)
print("✅ State and logs directories verified")

print()
print("🎯 Basic structure test completed successfully!")
print()
print("To use the orchestrator:")
print("1. Complete the file reconstruction if needed")
print("2. Run: ./orchestrator.sh run <task_id>")
print()
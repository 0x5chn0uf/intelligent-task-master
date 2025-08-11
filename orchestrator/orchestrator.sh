#!/bin/bash
#
# TaskMaster Orchestrator Shell Wrapper
# Provides convenient access to orchestrator CLI from anywhere
#

set -e

# Determine script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ORCHESTRATOR_CLI="$SCRIPT_DIR/orchestrator_cli.py"

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[0;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Function to print colored output
print_header() {
    echo -e "${BLUE}🎯 TaskMaster Orchestrator${NC}"
    echo -e "${BLUE}   Streamlined 5-Phase Workflow System${NC}"
    echo
}

# Function to show usage
show_usage() {
    print_header
    echo "Usage: $0 <command> [options]"
    echo
    echo "Commands:"
    echo "  run <task_id>         Run complete 5-phase workflow"
    echo "  status <task_id>      Check workflow status"
    echo "  list                  List active workflows"
    echo "  resume-planning <id>  Resume after Claude Code completes planning"
    echo "  resume <task_id>      Resume after Claude Code completes implementation"
    echo "  complete-archiving <id> Complete after Claude Code finishes archiving"
    echo "  cleanup               Clean old workflows"
    echo "  test                  Test orchestrator setup"
    echo "  help                  Show this help message"
    echo
    echo "Examples:"
    echo "  $0 run 125                # Run workflow for Task 125"
    echo "  $0 status 125             # Check Task 125 status"
    echo "  $0 run 125 --no-sara      # Run without Sara integration"
    echo "  $0 cleanup --days 7       # Clean workflows older than 7 days"
    echo
    echo "Features:"
    echo "  ✅ Automated 5-phase workflow (INITIALIZE → PLAN → IMPLEMENT → COMPLETE → ARCHIVE)"
    echo "  ✅ Sara Engine integration for context enrichment"
    echo "  ✅ Mandatory archiving prevents documentation gaps"
    echo "  ✅ Checkpoint-based recovery for interrupted workflows"
    echo "  ✅ Automatic subtask integration with TaskMaster"
}

# Check if Python is available
check_python() {
    if ! command -v python3 &> /dev/null; then
        echo -e "${RED}❌ Error: python3 not found${NC}"
        echo "Please install Python 3.7+ to use the orchestrator"
        exit 1
    fi
}

# Main execution
main() {
    # Check for help first
    if [[ "$1" == "help" || "$1" == "-h" || "$1" == "--help" || -z "$1" ]]; then
        show_usage
        exit 0
    fi
    
    # Check Python availability
    check_python
    
    # Check if orchestrator CLI exists
    if [[ ! -f "$ORCHESTRATOR_CLI" ]]; then
        echo -e "${RED}❌ Error: Orchestrator CLI not found at $ORCHESTRATOR_CLI${NC}"
        exit 1
    fi
    
    # Print header for non-help commands
    print_header
    
    # Execute orchestrator CLI with all arguments
    echo -e "${YELLOW}Executing:${NC} python3 $ORCHESTRATOR_CLI $*"
    echo
    
    python3 "$ORCHESTRATOR_CLI" "$@"
    exit_code=$?
    
    echo
    if [[ $exit_code -eq 0 ]]; then
        echo -e "${GREEN}✅ Orchestrator command completed successfully${NC}"
    else
        echo -e "${RED}❌ Orchestrator command failed with exit code $exit_code${NC}"
    fi
    
    exit $exit_code
}

# Run main function with all arguments
main "$@"
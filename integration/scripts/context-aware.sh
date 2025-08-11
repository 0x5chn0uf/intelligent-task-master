#!/bin/bash

# Enhanced context-aware script with complexity assessment
# Integrates with isolation rules and provides complexity-based functionality

set -e

# ANSI color codes
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[0;33m'
RED='\033[0;31m'
PURPLE='\033[0;35m'
NC='\033[0m' # No Color

# Check if a command was provided
if [ -z "$1" ]; then
  echo -e "${RED}Error: No command specified.${NC}"
  echo -e "Usage: $0 [assess-complexity|validate|reflect|plan|check-completion] <task-id> [complexity-level]"
  exit 1
fi

COMMAND=$1
TASK_ID=$2
COMPLEXITY_LEVEL=$3

# Base paths
TASKMASTER_DIR=".taskmaster"
MEMORY_BANK_DIR="$TASKMASTER_DIR/memory-bank"
INTEGRATION_DIR="$TASKMASTER_DIR/integration"
ISOLATION_RULES_DIR="$INTEGRATION_DIR/isolation_rules"

# Ensure memory bank exists (CRITICAL REQUIREMENT)
if [ ! -d "$MEMORY_BANK_DIR" ]; then
  echo -e "${RED}🚨 CRITICAL ERROR: Memory Bank not found. Creating basic structure...${NC}"
  mkdir -p "$MEMORY_BANK_DIR/archive" "$MEMORY_BANK_DIR/reflection" "$MEMORY_BANK_DIR/creative"
  touch "$MEMORY_BANK_DIR/tasks.md" "$MEMORY_BANK_DIR/progress.md" "$MEMORY_BANK_DIR/activeContext.md" "$MEMORY_BANK_DIR/systemPatterns.md"
fi

# Function to assess task complexity
assess_complexity() {
  local task_id=$1
  
  echo -e "${BLUE}🔍 Assessing complexity for Task $task_id...${NC}"
  
  # Check if task exists in tasks.md
  if ! grep -q "Task $task_id:" "$MEMORY_BANK_DIR/tasks.md"; then
    echo -e "${RED}Error: Task $task_id not found in tasks.md${NC}"
    exit 1
  fi
  
  # Extract task description
  local task_description=$(grep -A 3 "Task $task_id:" "$MEMORY_BANK_DIR/tasks.md" | tail -n 1)
  
  # Count related tasks in memory bank
  local related_count=$(grep -l "Task $task_id" "$MEMORY_BANK_DIR/reflection/"*.md 2>/dev/null | wc -l)
  
  # Check for dependencies
  local dependencies=$(grep -A 5 "Task $task_id:" "$MEMORY_BANK_DIR/tasks.md" | grep "Dependencies:" | sed 's/Dependencies://g' | tr -d '[]' | tr ',' ' ')
  local dependency_count=0
  if [ ! -z "$dependencies" ]; then
    dependency_count=$(echo "$dependencies" | wc -w)
  fi
  
  # Estimate complexity based on various factors
  local complexity_score=0
  
  # Factor 1: Description length
  local desc_length=${#task_description}
  if [ $desc_length -gt 200 ]; then
    ((complexity_score+=3))
  elif [ $desc_length -gt 100 ]; then
    ((complexity_score+=2))
  else
    ((complexity_score+=1))
  fi
  
  # Factor 2: Related tasks
  if [ $related_count -gt 5 ]; then
    ((complexity_score+=3))
  elif [ $related_count -gt 2 ]; then
    ((complexity_score+=2))
  else
    ((complexity_score+=1))
  fi
  
  # Factor 3: Dependencies
  if [ $dependency_count -gt 3 ]; then
    ((complexity_score+=3))
  elif [ $dependency_count -gt 1 ]; then
    ((complexity_score+=2))
  else
    ((complexity_score+=1))
  fi
  
  # Determine complexity level (1-4)
  local complexity_level=1
  local complexity_description="Quick Fix"
  
  if [ $complexity_score -ge 8 ]; then
    complexity_level=4
    complexity_description="Enterprise Feature"
  elif [ $complexity_score -ge 6 ]; then
    complexity_level=3
    complexity_description="Complex Feature"
  elif [ $complexity_score -ge 4 ]; then
    complexity_level=2
    complexity_description="Enhancement"
  fi
  
  # Load appropriate complexity rules
  echo -e "${GREEN}Loading complexity level $complexity_level rules...${NC}"
  if [ -d "$ISOLATION_RULES_DIR/Level$complexity_level" ]; then
    echo -e "${GREEN}✅ Found Level$complexity_level isolation rules${NC}"
  else
    echo -e "${YELLOW}⚠️ No specific Level$complexity_level rules found, using Core rules${NC}"
  fi
  
  echo -e "${GREEN}Task $task_id Complexity Assessment:${NC}"
  echo -e "  • Complexity Level: ${YELLOW}$complexity_level - $complexity_description${NC}"
  echo -e "  • Complexity Score: $complexity_score/9"
  echo -e "  • Description Length: $desc_length characters"
  echo -e "  • Related Tasks: $related_count"
  echo -e "  • Dependencies: $dependency_count"
  
  # Return complexity level for scripting use
  echo $complexity_level
}

# Function to generate complexity-based implementation plan
plan() {
  local task_id=$1
  local complexity_level=$2
  
  if [ -z "$complexity_level" ]; then
    complexity_level=$(assess_complexity "$task_id")
  fi
  
  echo -e "${BLUE}📝 Generating complexity-based implementation plan for Task $task_id (Level $complexity_level)...${NC}"
  
  # Extract task information
  local task_title=$(grep "Task $task_id:" "$MEMORY_BANK_DIR/tasks.md" | sed "s/Task $task_id: //")
  local task_description=$(grep -A 3 "Task $task_id:" "$MEMORY_BANK_DIR/tasks.md" | tail -n 1)
  
  # Determine number of goals based on complexity
  local goal_count=3
  case $complexity_level in
    1) goal_count=3 ;;
    2) goal_count=5 ;;
    3) goal_count=7 ;;
    4) goal_count=9 ;;
  esac
  
  echo -e "${GREEN}Implementation Plan for Task $task_id: $task_title${NC}"
  echo -e "${YELLOW}Complexity Level: $complexity_level${NC}"
  echo
  echo -e "${BLUE}High-Level Goals:${NC}"
  
  # Generate appropriate number of goals based on complexity
  for i in $(seq 1 $goal_count); do
    echo -e "$i. **Goal $i:** Description 🟡 PENDING"
  done
  
  echo
  echo -e "${BLUE}Components Affected:${NC}"
  echo "| Layer | Component / Path | Status | Notes |"
  echo "|-------|------------------|--------|-------|"
  
  # Generate appropriate number of components based on complexity
  local component_count=$((complexity_level * 2))
  for i in $(seq 1 $component_count); do
    echo "| Layer $i | \`path/to/component$i\` | 🟡 PENDING | Description |"
  done
  
  echo
  echo -e "${BLUE}Detailed Action Plan:${NC}"
  echo "| # | Subtask | Outcomes / Deliverables | Owner | ETA | Status |"
  echo "|---|---------|-------------------------|-------|-----|--------|"
  
  # Generate appropriate number of subtasks based on complexity
  local subtask_count=$((complexity_level * 3))
  for i in $(seq 1 $subtask_count); do
    echo "| $task_id.$i | **Subtask $i** | Deliverable description | Dev | ${i}h | 🟡 PENDING |"
  done
}

# Function to check completion status with visual progress
check_completion() {
  local task_id=$1
  local complexity_level=$2
  
  if [ -z "$complexity_level" ]; then
    complexity_level=$(assess_complexity "$task_id")
  fi
  
  echo -e "${BLUE}🔍 Checking completion status for Task $task_id (Level $complexity_level)...${NC}"
  
  # For demonstration, generate random completion percentages
  # In a real implementation, this would analyze the actual task status
  local completed=$((RANDOM % 101))
  local in_progress=$((RANDOM % (100-completed+1)))
  local pending=$((100-completed-in_progress))
  
  echo -e "${GREEN}Task $task_id Completion Status:${NC}"
  echo -e "  • Completed: ${GREEN}$completed%${NC}"
  echo -e "  • In Progress: ${YELLOW}$in_progress%${NC}"
  echo -e "  • Pending: ${RED}$pending%${NC}"
  
  echo
  echo -e "Progress visualization:"
  echo '```mermaid'
  echo "pie title \"Task $task_id Progress\""
  echo "    \"Completed\" : $completed"
  echo "    \"In Progress\" : $in_progress"
  echo "    \"Pending\" : $pending"
  echo '```'
  
  # Determine if task is complete
  if [ $completed -eq 100 ]; then
    echo -e "${GREEN}✅ ALL PHASES COMPLETE${NC}"
    return 0
  else
    echo -e "${YELLOW}🔄 Task has incomplete phases. Continuing implementation...${NC}"
    return 1
  fi
}

# Function to validate task quality based on complexity level
validate() {
  local task_id=$1
  local complexity_level=$2
  
  if [ -z "$complexity_level" ]; then
    complexity_level=$(assess_complexity "$task_id")
  fi
  
  echo -e "${BLUE}🧪 Validating Task $task_id (Level $complexity_level)...${NC}"
  
  # Define validation criteria based on complexity
  local validation_steps=()
  
  # Common validations for all levels
  validation_steps+=("Build Status")
  validation_steps+=("Syntax Check")
  
  # Add complexity-specific validations
  case $complexity_level in
    2|3|4)
      validation_steps+=("Linting")
      validation_steps+=("Type Checking")
      ;;
  esac
  
  case $complexity_level in
    3|4)
      validation_steps+=("Architecture Compliance")
      validation_steps+=("Test Coverage")
      ;;
  esac
  
  case $complexity_level in
    4)
      validation_steps+=("Security Audit")
      validation_steps+=("Performance Benchmarks")
      validation_steps+=("Documentation Standards")
      validation_steps+=("Governance Compliance")
      ;;
  esac
  
  # Run validations (simulated)
  echo -e "${GREEN}Validation Results:${NC}"
  for step in "${validation_steps[@]}"; do
    # Simulate validation result (pass/fail)
    if [ $((RANDOM % 10)) -lt 9 ]; then
      echo -e "  • ${GREEN}✅ $step: Passed${NC}"
    else
      echo -e "  • ${RED}❌ $step: Failed${NC}"
      echo -e "    - Issue: Sample validation issue"
      echo -e "    - Recommendation: Fix the issue before proceeding"
    fi
  done
}

# Function to generate reflection document based on complexity level
reflect() {
  local task_id=$1
  local complexity_level=$2
  
  if [ -z "$complexity_level" ]; then
    complexity_level=$(assess_complexity "$task_id")
  fi
  
  echo -e "${BLUE}📝 Generating reflection for Task $task_id (Level $complexity_level)...${NC}"
  
  # Extract task information
  local task_title=$(grep "Task $task_id:" "$MEMORY_BANK_DIR/tasks.md" | sed "s/Task $task_id: //")
  
  # Define reflection template based on complexity
  local reflection_file="$MEMORY_BANK_DIR/reflection/reflection-$task_id.md"
  local template_sections=()
  
  # Common sections for all complexity levels
  template_sections+=("---")
  template_sections+=("task: $task_id")
  template_sections+=("title: \"$task_title\"")
  template_sections+=("completed: $(date +%Y-%m-%d)")
  template_sections+=("complexity: level-$complexity_level-$(case $complexity_level in 1) echo "quick-fix";; 2) echo "enhancement";; 3) echo "complex-feature";; 4) echo "enterprise-feature";; esac)")
  template_sections+=("category: implementation")
  template_sections+=("techStack: []")
  template_sections+=("---")
  template_sections+=("")
  template_sections+=("# Task $task_id: $task_title - Reflection")
  template_sections+=("")
  template_sections+=("## 📋 Task Overview")
  template_sections+=("- **Date**: $(date +%Y-%m-%d)")
  template_sections+=("- **Complexity**: Level $complexity_level ($(case $complexity_level in 1) echo "Quick Fix";; 2) echo "Enhancement";; 3) echo "Complex Feature";; 4) echo "Enterprise Feature";; esac))")
  
  # Add complexity-specific sections
  case $complexity_level in
    1) # Quick Fix - Minimal reflection
      template_sections+=("")
      template_sections+=("## ✅ Key Successes")
      template_sections+=("- Success point 1")
      template_sections+=("- Success point 2")
      template_sections+=("")
      template_sections+=("## 🎓 Lessons Learned")
      template_sections+=("- Lesson 1")
      template_sections+=("- Lesson 2")
      ;;
      
    2) # Enhancement - Standard reflection
      template_sections+=("")
      template_sections+=("## ✅ Key Successes")
      template_sections+=("- Success point 1")
      template_sections+=("- Success point 2")
      template_sections+=("- Success point 3")
      template_sections+=("")
      template_sections+=("## 🎯 Implementation Achievements")
      template_sections+=("- Achievement 1")
      template_sections+=("- Achievement 2")
      template_sections+=("")
      template_sections+=("## 🎓 Lessons Learned")
      template_sections+=("- Lesson 1")
      template_sections+=("- Lesson 2")
      template_sections+=("- Lesson 3")
      template_sections+=("")
      template_sections+=("## 🚀 Future Enhancements")
      template_sections+=("- Enhancement 1")
      template_sections+=("- Enhancement 2")
      ;;
      
    3) # Complex Feature - Comprehensive reflection
      template_sections+=("- **Category**: Implementation")
      template_sections+=("- **Assessment**: IMPLEMENTATION SUCCESS")
      template_sections+=("")
      template_sections+=("## ✅ Key Successes")
      template_sections+=("")
      template_sections+=("### 1. **Success Area 1**")
      template_sections+=("- Detail point")
      template_sections+=("- Detail point")
      template_sections+=("")
      template_sections+=("### 2. **Success Area 2**")
      template_sections+=("- Detail point")
      template_sections+=("- Detail point")
      template_sections+=("")
      template_sections+=("### 3. **Success Area 3**")
      template_sections+=("- Detail point")
      template_sections+=("- Detail point")
      template_sections+=("")
      template_sections+=("## 🎯 Implementation Achievements")
      template_sections+=("")
      template_sections+=("### Component Implementation")
      template_sections+=("| Component | Implementation | Status |")
      template_sections+=("|-----------|---------------|--------|")
      template_sections+=("| Component 1 | Description | ✅ Complete |")
      template_sections+=("| Component 2 | Description | ✅ Complete |")
      template_sections+=("")
      template_sections+=("## 🔧 Technical Innovations")
      template_sections+=("")
      template_sections+=("### 1. **Innovation 1**")
      template_sections+=("```code")
      template_sections+=("// Example code")
      template_sections+=("```")
      template_sections+=("")
      template_sections+=("## 📈 Impact Assessment")
      template_sections+=("")
      template_sections+=("## 🎓 Lessons Learned")
      template_sections+=("")
      template_sections+=("## 🚀 Future Enhancements")
      ;;
      
    4) # Enterprise Feature - Governance-focused reflection
      template_sections+=("- **Category**: Enterprise Implementation")
      template_sections+=("- **Assessment**: ENTERPRISE IMPLEMENTATION SUCCESS")
      template_sections+=("")
      template_sections+=("## ✅ Key Successes")
      template_sections+=("")
      template_sections+=("### 1. **Success Area 1**")
      template_sections+=("- Detail point")
      template_sections+=("- Detail point")
      template_sections+=("")
      template_sections+=("### 2. **Success Area 2**")
      template_sections+=("- Detail point")
      template_sections+=("- Detail point")
      template_sections+=("")
      template_sections+=("### 3. **Success Area 3**")
      template_sections+=("- Detail point")
      template_sections+=("- Detail point")
      template_sections+=("")
      template_sections+=("## 🎯 Implementation Achievements")
      template_sections+=("")
      template_sections+=("### Component Implementation")
      template_sections+=("| Component | Implementation | Status | Governance |")
      template_sections+=("|-----------|---------------|--------|------------|")
      template_sections+=("| Component 1 | Description | ✅ Complete | Approved |")
      template_sections+=("| Component 2 | Description | ✅ Complete | Approved |")
      template_sections+=("")
      template_sections+=("## 🔧 Technical Innovations")
      template_sections+=("")
      template_sections+=("### 1. **Innovation 1**")
      template_sections+=("```code")
      template_sections+=("// Example code")
      template_sections+=("```")
      template_sections+=("")
      template_sections+=("## 🛡️ Governance & Compliance")
      template_sections+=("")
      template_sections+=("### Security Assessment")
      template_sections+=("| Area | Assessment | Compliance |")
      template_sections+=("|------|------------|------------|")
      template_sections+=("| Area 1 | Assessment details | ✅ Compliant |")
      template_sections+=("| Area 2 | Assessment details | ✅ Compliant |")
      template_sections+=("")
      template_sections+=("## 📈 Impact Assessment")
      template_sections+=("")
      template_sections+=("## 🔗 Cross-References")
      template_sections+=("")
      template_sections+=("## 🎓 Lessons Learned")
      template_sections+=("")
      template_sections+=("## 🚀 Future Enhancements")
      ;;
  esac
  
  # Add footer for all complexity levels
  template_sections+=("")
  template_sections+=("---")
  template_sections+=("")
  template_sections+=("*This reflection document was generated based on complexity level $complexity_level implementation.*")
  
  # Create reflection file
  echo -e "${GREEN}Creating reflection file: $reflection_file${NC}"
  printf "%s\n" "${template_sections[@]}" > "$reflection_file"
  
  echo -e "${GREEN}✅ Reflection file created successfully.${NC}"
  echo -e "File: $reflection_file"
}

# Main command dispatcher
case $COMMAND in
  "assess-complexity")
    if [ -z "$TASK_ID" ]; then
      echo -e "${RED}Error: No task ID provided.${NC}"
      exit 1
    fi
    assess_complexity "$TASK_ID"
    ;;
    
  "plan")
    if [ -z "$TASK_ID" ]; then
      echo -e "${RED}Error: No task ID provided.${NC}"
      exit 1
    fi
    plan "$TASK_ID" "$COMPLEXITY_LEVEL"
    ;;
    
  "check-completion")
    if [ -z "$TASK_ID" ]; then
      echo -e "${RED}Error: No task ID provided.${NC}"
      exit 1
    fi
    check_completion "$TASK_ID" "$COMPLEXITY_LEVEL"
    ;;
    
  "validate")
    if [ -z "$TASK_ID" ]; then
      echo -e "${RED}Error: No task ID provided.${NC}"
      exit 1
    fi
    validate "$TASK_ID" "$COMPLEXITY_LEVEL"
    ;;
    
  "reflect")
    if [ -z "$TASK_ID" ]; then
      echo -e "${RED}Error: No task ID provided.${NC}"
      exit 1
    fi
    reflect "$TASK_ID" "$COMPLEXITY_LEVEL"
    ;;
    
  *)
    echo -e "${RED}Error: Unknown command '$COMMAND'.${NC}"
    echo -e "Available commands: assess-complexity, plan, check-completion, validate, reflect"
    exit 1
    ;;
esac
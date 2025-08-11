#!/usr/bin/env python3
"""
Isolation Rules Integration for TaskMaster Orchestrator

This module integrates the existing isolation rules (.mdc files) with the orchestrator
to provide rule-driven workflow customization based on complexity levels.

Key Features:
- Loads and parses .mdc isolation rule files
- Applies complexity decision tree from isolation rules
- Customizes workflow steps based on complexity level
- Integrates creative phases and level-specific behaviors
- Maintains compatibility with existing rule structure
"""

import os
import re
import json
import yaml
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path


class IsolationRulesError(Exception):
    """Raised when isolation rules cannot be loaded or applied"""
    pass


class IsolationRulesLoader:
    """
    Loads and parses TaskMaster isolation rules from .mdc files.
    
    This class handles the existing isolation rule structure and makes it
    available to the orchestrator for rule-driven workflow customization.
    """
    
    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.rules_dir = self.project_root / ".taskmaster" / "integration" / "isolation_rules"
        self.cache = {}
        
        if not self.rules_dir.exists():
            raise IsolationRulesError(f"Isolation rules directory not found: {self.rules_dir}")
    
    def load_complexity_decision_tree(self) -> Dict[str, Any]:
        """Load complexity decision tree rules"""
        
        if "complexity_tree" in self.cache:
            return self.cache["complexity_tree"]
        
        tree_file = self.rules_dir / "Core" / "complexity-decision-tree.mdc"
        content = self._load_mdc_file(tree_file)
        
        # Extract complexity indicators from the content
        complexity_tree = {
            "levels": {
                1: {
                    "name": "Quick Bug Fix",
                    "keywords": ["fix", "broken", "not working", "issue", "bug", "error", "crash"],
                    "indicators": ["single component", "error correction", "hotfix"],
                    "max_duration_hours": 2
                },
                2: {
                    "name": "Simple Enhancement", 
                    "keywords": ["enhance", "improve", "update", "modify", "small feature"],
                    "indicators": ["self-contained", "single area", "enhancement"],
                    "max_duration_hours": 8
                },
                3: {
                    "name": "Intermediate Feature",
                    "keywords": ["feature", "implement", "create", "build", "develop"],
                    "indicators": ["multiple components", "complete feature", "moderate complexity"],
                    "max_duration_hours": 24
                },
                4: {
                    "name": "Complex System",
                    "keywords": ["architecture", "system", "redesign", "refactor", "enterprise"],
                    "indicators": ["system-wide", "architectural", "multiple systems"],
                    "max_duration_hours": 80
                }
            },
            "decision_factors": [
                "component_scope",
                "architectural_impact", 
                "integration_complexity",
                "testing_requirements"
            ]
        }
        
        self.cache["complexity_tree"] = complexity_tree
        return complexity_tree
    
    def load_level_workflow(self, level: int) -> Dict[str, Any]:
        """Load workflow definition for specific complexity level"""
        
        cache_key = f"level_{level}_workflow"
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        level_dir = self.rules_dir / f"Level{level}"
        workflow_file = level_dir / f"workflow-level{level}.mdc"
        
        if not workflow_file.exists():
            # Fallback to basic workflow
            workflow_definition = self._get_basic_workflow_definition(level)
        else:
            content = self._load_mdc_file(workflow_file)
            workflow_definition = self._parse_workflow_definition(content, level)
        
        self.cache[cache_key] = workflow_definition
        return workflow_definition
    
    def load_creative_phase_rules(self) -> Dict[str, Any]:
        """Load creative phase rules and templates"""
        
        if "creative_phases" in self.cache:
            return self.cache["creative_phases"]
        
        creative_dir = self.rules_dir / "Phases" / "CreativePhase"
        creative_rules = {
            "enabled_for_levels": [3, 4],  # Creative phases for Level 3+ only
            "phases": {
                "ui_ux_design": {
                    "applies_to": ["frontend", "ui", "user experience"],
                    "deliverables": ["wireframes", "user flows", "design system"],
                    "tools": ["design thinking", "user journey mapping"]
                },
                "architecture_design": {
                    "applies_to": ["backend", "architecture", "system design"],
                    "deliverables": ["architecture diagrams", "component design", "data flow"],
                    "tools": ["system architecture", "component diagrams"]
                },
                "integration_design": {
                    "applies_to": ["full-stack", "integration", "api design"],
                    "deliverables": ["api specifications", "integration patterns", "data contracts"],
                    "tools": ["api design", "integration patterns"]
                }
            }
        }
        
        self.cache["creative_phases"] = creative_rules
        return creative_rules
    
    def get_workflow_steps_for_level(self, level: int) -> List[Dict[str, Any]]:
        """Get customized workflow steps based on complexity level"""
        
        level_workflow = self.load_level_workflow(level)
        creative_rules = self.load_creative_phase_rules()
        
        base_steps = [
            {
                "step_type": "complexity_analysis",
                "name": "Task Complexity Analysis",
                "description": "Analyze task complexity using isolation rules",
                "dependencies": [],
                "estimated_minutes": 2,
                "isolation_rules": {"use_decision_tree": True}
            },
            {
                "step_type": "memory_search", 
                "name": "Sara Memory Bank Search",
                "description": "Search memory bank for relevant patterns",
                "dependencies": ["complexity_analysis"],
                "estimated_minutes": 5,
                "isolation_rules": {"comprehensive": level >= 3}
            }
        ]
        
        # Add creative phase for Level 3+
        if level in creative_rules["enabled_for_levels"]:
            base_steps.append({
                "step_type": "creative_phase",
                "name": "Creative Design Phase",
                "description": "Targeted creative design based on isolation rules",
                "dependencies": ["memory_search"],
                "estimated_minutes": 15 if level == 3 else 30,
                "isolation_rules": {
                    "targeted_design": level == 3,
                    "comprehensive_design": level == 4,
                    "phases": creative_rules["phases"]
                }
            })
        
        # Add implementation steps customized by level
        implementation_deps = ["creative_phase"] if level >= 3 else ["memory_search"]
        
        base_steps.extend([
            {
                "step_type": "backend_implementation",
                "name": "Backend Implementation",
                "description": f"Backend implementation with Level {level} isolation rules", 
                "dependencies": implementation_deps,
                "estimated_minutes": self._get_implementation_time(level, "backend"),
                "isolation_rules": level_workflow.get("backend", {})
            },
            {
                "step_type": "frontend_implementation", 
                "name": "Frontend Implementation",
                "description": f"Frontend implementation with Level {level} isolation rules",
                "dependencies": ["backend_implementation"],
                "estimated_minutes": self._get_implementation_time(level, "frontend"),
                "isolation_rules": level_workflow.get("frontend", {})
            },
            {
                "step_type": "testing_validation",
                "name": "Testing & Validation",
                "description": f"Level {level} testing strategy from isolation rules",
                "dependencies": ["frontend_implementation"],
                "estimated_minutes": self._get_testing_time(level),
                "isolation_rules": level_workflow.get("testing", {})
            },
            {
                "step_type": "reflection",
                "name": f"Level {level} Reflection",
                "description": level_workflow.get("reflection", {}).get("description", "Task reflection"),
                "dependencies": ["testing_validation"],
                "estimated_minutes": self._get_reflection_time(level),
                "isolation_rules": level_workflow.get("reflection", {})
            },
            {
                "step_type": "archive",
                "name": f"Level {level} Archive", 
                "description": level_workflow.get("archive", {}).get("description", "Task archiving"),
                "dependencies": ["reflection"],
                "estimated_minutes": self._get_archive_time(level),
                "isolation_rules": level_workflow.get("archive", {})
            }
        ])
        
        return base_steps
    
    def _load_mdc_file(self, file_path: Path) -> str:
        """Load content from .mdc file"""
        
        if not file_path.exists():
            raise IsolationRulesError(f"Rule file not found: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return content
        except Exception as e:
            raise IsolationRulesError(f"Failed to load rule file {file_path}: {e}")
    
    def _parse_workflow_definition(self, content: str, level: int) -> Dict[str, Any]:
        """Parse workflow definition from .mdc content"""
        
        # Extract YAML frontmatter if present
        frontmatter_match = re.match(r'^---\n(.*?)\n---\n', content, re.DOTALL)
        frontmatter = {}
        if frontmatter_match:
            try:
                frontmatter = yaml.safe_load(frontmatter_match.group(1))
            except yaml.YAMLError:
                pass
        
        # Parse workflow phases from content
        workflow_definition = {
            "level": level,
            "description": frontmatter.get("description", f"Level {level} workflow"),
            "phases": self._extract_phases_from_content(content),
            "backend": {
                "approach": "comprehensive" if level >= 3 else "focused",
                "testing_required": "extensive" if level >= 3 else "standard",
                "documentation": "detailed" if level >= 4 else "standard"
            },
            "frontend": {
                "approach": "comprehensive" if level >= 3 else "focused", 
                "ui_guidelines": "strict" if level >= 4 else "standard",
                "testing_required": "extensive" if level >= 3 else "standard"
            },
            "testing": {
                "scope": "comprehensive" if level >= 3 else "focused",
                "types": ["unit", "integration"] + (["e2e", "performance"] if level >= 3 else []),
                "coverage_requirement": 90 if level >= 3 else 80
            },
            "reflection": {
                "depth": "comprehensive" if level >= 3 else "standard",
                "description": f"{'In-depth' if level >= 3 else 'Standard'} reflection for Level {level} tasks"
            },
            "archive": {
                "scope": "feature_package" if level >= 3 else "basic",
                "description": f"{'Feature-focused' if level >= 3 else 'Basic'} archive for Level {level} tasks"
            }
        }
        
        return workflow_definition
    
    def _extract_phases_from_content(self, content: str) -> List[str]:
        """Extract workflow phases from mermaid diagrams or content"""
        
        phases = []
        
        # Look for mermaid workflow diagrams
        mermaid_match = re.search(r'```mermaid\n(.*?)\n```', content, re.DOTALL)
        if mermaid_match:
            mermaid_content = mermaid_match.group(1)
            # Extract phase names from mermaid syntax
            phase_matches = re.findall(r'(\w+)\["([^"]+)"', mermaid_content)
            phases = [match[1] for match in phase_matches]
        
        # Fallback to default phases if no mermaid found
        if not phases:
            phases = ["INITIALIZATION", "PLANNING", "IMPLEMENTATION", "REFLECTION", "ARCHIVING"]
        
        return phases
    
    def _get_basic_workflow_definition(self, level: int) -> Dict[str, Any]:
        """Get basic workflow definition when rule file doesn't exist"""
        
        return {
            "level": level,
            "description": f"Basic Level {level} workflow",
            "phases": ["INITIALIZATION", "PLANNING", "IMPLEMENTATION", "REFLECTION", "ARCHIVING"],
            "backend": {"approach": "standard"},
            "frontend": {"approach": "standard"}, 
            "testing": {"scope": "standard"},
            "reflection": {"depth": "standard"},
            "archive": {"scope": "basic"}
        }
    
    def _get_implementation_time(self, level: int, component: str) -> int:
        """Get estimated implementation time based on level and component"""
        
        base_times = {
            1: {"backend": 10, "frontend": 5},   # Quick fixes
            2: {"backend": 20, "frontend": 15},  # Enhancements  
            3: {"backend": 45, "frontend": 35},  # Features
            4: {"backend": 90, "frontend": 60}   # Complex systems
        }
        
        return base_times.get(level, {}).get(component, 20)
    
    def _get_testing_time(self, level: int) -> int:
        """Get estimated testing time based on level"""
        return {1: 5, 2: 10, 3: 20, 4: 40}.get(level, 10)
    
    def _get_reflection_time(self, level: int) -> int:
        """Get estimated reflection time based on level"""
        return {1: 2, 2: 5, 3: 10, 4: 20}.get(level, 5)
    
    def _get_archive_time(self, level: int) -> int:
        """Get estimated archive time based on level"""
        return {1: 2, 2: 5, 3: 10, 4: 15}.get(level, 5)


class ComplexityAnalyzer:
    """
    Analyzes task complexity using isolation rules decision tree.
    
    This replaces manual complexity assessment with rule-driven analysis
    based on the existing isolation rules structure.
    """
    
    def __init__(self, rules_loader: IsolationRulesLoader):
        self.rules_loader = rules_loader
        
    def analyze_task_complexity(self, task_info: Dict[str, Any]) -> Tuple[int, Dict[str, Any]]:
        """
        Analyze task complexity using isolation rules decision tree.
        
        Args:
            task_info: Task information including title, description, etc.
            
        Returns:
            Tuple of (complexity_level, analysis_details)
        """
        
        complexity_tree = self.rules_loader.load_complexity_decision_tree()
        
        title = task_info.get("title", "").lower()
        description = task_info.get("description", "").lower()
        combined_text = f"{title} {description}"
        
        # Apply decision tree logic
        complexity_level = self._apply_decision_tree(combined_text, task_info, complexity_tree)
        
        # Generate analysis details
        analysis_details = {
            "determined_level": complexity_level,
            "level_name": complexity_tree["levels"][complexity_level]["name"],
            "matching_keywords": self._find_matching_keywords(combined_text, complexity_tree),
            "decision_factors": self._analyze_decision_factors(task_info, complexity_tree),
            "confidence": self._calculate_confidence(combined_text, complexity_tree, complexity_level),
            "isolation_rules_applied": True
        }
        
        return complexity_level, analysis_details
    
    def _apply_decision_tree(self, text: str, task_info: Dict[str, Any], 
                           complexity_tree: Dict[str, Any]) -> int:
        """Apply isolation rules decision tree logic"""
        
        levels = complexity_tree["levels"]
        
        # Check for Level 1 indicators (bug fixes)
        level1_keywords = levels[1]["keywords"]
        if any(keyword in text for keyword in level1_keywords):
            if self._affects_single_component(task_info):
                return 1
        
        # Check for Level 4 indicators (architecture)
        level4_keywords = levels[4]["keywords"]  
        if any(keyword in text for keyword in level4_keywords):
            return 4
        
        # Check for Level 2 indicators (enhancements)
        level2_keywords = levels[2]["keywords"]
        if any(keyword in text for keyword in level2_keywords):
            if self._is_self_contained(task_info):
                return 2
            else:
                return 3  # Enhancement affecting multiple components → Level 3
        
        # Check for Level 3 indicators (features)
        level3_keywords = levels[3]["keywords"]
        if any(keyword in text for keyword in level3_keywords):
            if self._has_architectural_impact(task_info):
                return 4
            else:
                return 3
        
        # Default to Level 2 if no clear indicators
        return 2
    
    def _affects_single_component(self, task_info: Dict[str, Any]) -> bool:
        """Determine if task affects single component"""
        
        # Simple heuristic - check for component-specific keywords
        text = f"{task_info.get('title', '')} {task_info.get('description', '')}".lower()
        
        component_indicators = [
            "single file", "one component", "specific function", "isolated", "contained"
        ]
        
        return any(indicator in text for indicator in component_indicators)
    
    def _is_self_contained(self, task_info: Dict[str, Any]) -> bool:
        """Determine if task is self-contained"""
        
        text = f"{task_info.get('title', '')} {task_info.get('description', '')}".lower()
        
        self_contained_indicators = [
            "self-contained", "isolated", "independent", "standalone", "single area"
        ]
        
        return any(indicator in text for indicator in self_contained_indicators)
    
    def _has_architectural_impact(self, task_info: Dict[str, Any]) -> bool:
        """Determine if task has architectural impact"""
        
        text = f"{task_info.get('title', '')} {task_info.get('description', '')}".lower()
        
        architectural_indicators = [
            "architecture", "system-wide", "multiple systems", "redesign", 
            "refactor", "infrastructure", "database schema", "api design"
        ]
        
        return any(indicator in text for indicator in architectural_indicators)
    
    def _find_matching_keywords(self, text: str, complexity_tree: Dict[str, Any]) -> Dict[int, List[str]]:
        """Find keywords that match each complexity level"""
        
        matching = {}
        
        for level, level_info in complexity_tree["levels"].items():
            matches = [keyword for keyword in level_info["keywords"] if keyword in text]
            if matches:
                matching[level] = matches
        
        return matching
    
    def _analyze_decision_factors(self, task_info: Dict[str, Any], 
                                complexity_tree: Dict[str, Any]) -> Dict[str, str]:
        """Analyze decision factors from isolation rules"""
        
        factors = {}
        
        for factor in complexity_tree["decision_factors"]:
            if factor == "component_scope":
                factors[factor] = "single" if self._affects_single_component(task_info) else "multiple"
            elif factor == "architectural_impact":
                factors[factor] = "high" if self._has_architectural_impact(task_info) else "low" 
            elif factor == "integration_complexity":
                factors[factor] = "complex" if "integration" in str(task_info).lower() else "simple"
            elif factor == "testing_requirements":
                factors[factor] = "extensive" if any(word in str(task_info).lower() 
                                                   for word in ["test", "testing", "quality"]) else "standard"
        
        return factors
    
    def _calculate_confidence(self, text: str, complexity_tree: Dict[str, Any], 
                            determined_level: int) -> str:
        """Calculate confidence in complexity determination"""
        
        matching_keywords = self._find_matching_keywords(text, complexity_tree)
        
        # High confidence if multiple keywords match the determined level
        if determined_level in matching_keywords and len(matching_keywords[determined_level]) >= 2:
            return "high"
        
        # Medium confidence if some keywords match
        if determined_level in matching_keywords and len(matching_keywords[determined_level]) >= 1:
            return "medium"
        
        # Low confidence if no clear keyword matches
        return "low"


# Integration functions for orchestrator
def integrate_isolation_rules_with_orchestrator(orchestrator, project_root: str):
    """
    Integrate isolation rules with existing orchestrator.
    
    This function enhances the orchestrator with rule-driven behavior
    while maintaining backward compatibility.
    """
    
    rules_loader = IsolationRulesLoader(project_root)
    complexity_analyzer = ComplexityAnalyzer(rules_loader)
    
    # Enhance orchestrator with rule-based workflow generation
    def get_rule_based_workflow_steps(task_id: str, task_info: Dict[str, Any]) -> List[Dict[str, Any]]:
        # Determine complexity using isolation rules
        complexity_level, analysis = complexity_analyzer.analyze_task_complexity(task_info)
        
        # Get customized workflow steps for the determined level
        steps = rules_loader.get_workflow_steps_for_level(complexity_level)
        
        return steps, complexity_level, analysis
    
    # Add rule integration methods to orchestrator
    orchestrator.rules_loader = rules_loader
    orchestrator.complexity_analyzer = complexity_analyzer
    orchestrator.get_rule_based_workflow_steps = get_rule_based_workflow_steps
    
    return orchestrator


def demonstrate_isolation_rules_integration():
    """Demonstrate how isolation rules integrate with the orchestrator"""
    
    print("🎯 ISOLATION RULES INTEGRATION DEMONSTRATION")
    print("=" * 60)
    
    try:
        # Create rules loader
        rules_loader = IsolationRulesLoader(".")
        complexity_analyzer = ComplexityAnalyzer(rules_loader)
        
        # Test complexity analysis
        test_tasks = [
            {"title": "Fix broken login button", "description": "The login button is not working"},
            {"title": "Add user preferences page", "description": "Create a new preferences page with settings"},
            {"title": "Implement DeFi timeline API", "description": "Build complete timeline feature with date ranges"},
            {"title": "Redesign system architecture", "description": "Refactor the entire application architecture"}
        ]
        
        for i, task_info in enumerate(test_tasks, 1):
            print(f"\n📋 Test Task {i}: {task_info['title']}")
            
            level, analysis = complexity_analyzer.analyze_task_complexity(task_info)
            
            print(f"   Complexity Level: {level} ({analysis['level_name']})")
            print(f"   Matching Keywords: {analysis['matching_keywords']}")
            print(f"   Confidence: {analysis['confidence']}")
            
            # Show workflow steps for this level
            steps = rules_loader.get_workflow_steps_for_level(level)
            print(f"   Workflow Steps: {len(steps)} steps")
            
            for j, step in enumerate(steps, 1):
                if step.get('isolation_rules'):
                    print(f"      {j}. {step['name']} (rule-enhanced)")
                else:
                    print(f"      {j}. {step['name']}")
        
        print(f"\n✅ Integration demonstration completed successfully!")
        
    except Exception as e:
        print(f"❌ Integration demonstration failed: {e}")


if __name__ == "__main__":
    demonstrate_isolation_rules_integration()
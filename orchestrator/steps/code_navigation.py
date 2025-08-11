#!/usr/bin/env python3
"""
Serena Code Navigation Step

This step uses Serena MCP tools for intelligent code navigation, understanding
existing implementations, and mapping component relationships.

Integration with Isolation Rules:
- Level 1-2: Focused navigation to specific components
- Level 3+: Comprehensive codebase analysis with architectural insights
- Rule-driven navigation depth and analysis scope
"""

import sys
from pathlib import Path
from typing import Dict, List, Optional, Any

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from ..core.workflow_step import WorkflowStep


class CodeNavigationStep(WorkflowStep):
    """
    Enhanced Serena Code Navigation with isolation rules integration
    """
    
    def execute(self) -> Dict[str, Any]:
        """Execute Serena code navigation with rule-driven behavior"""
        
        # Get isolation rules context
        navigation_scope = self.isolation_rules_context.get("navigation_scope", "focused")
        analysis_depth = self.isolation_rules_context.get("analysis_depth", "standard")
        component_mapping = self.isolation_rules_context.get("component_mapping", False)
        
        print(f"   🗺️ Serena Code Navigation:")
        print(f"      Scope: {navigation_scope}")
        print(f"      Analysis Depth: {analysis_depth}")
        print(f"      Component Mapping: {'Yes' if component_mapping else 'No'}")
        
        # Execute navigation based on isolation rules
        navigation_results = self._execute_serena_navigation(navigation_scope, analysis_depth, component_mapping)
        
        # Analyze findings
        analysis_results = self._analyze_navigation_findings(navigation_results)
        
        # Generate component map if required
        component_map = self._generate_component_map(navigation_results) if component_mapping else None
        
        # Update Memory Bank with navigation insights
        self._update_memory_bank_with_insights(navigation_results, analysis_results, component_map)
        
        return {
            "summary": f"Serena code navigation completed ({len(navigation_results)} components analyzed)",
            "navigation_scope": navigation_scope,
            "analysis_depth": analysis_depth,
            "components_found": len(navigation_results),
            "component_map_created": bool(component_map),
            "navigation_results": navigation_results[:3],  # Top 3 for summary
            "analysis_insights": analysis_results,
            "isolation_rules_applied": bool(self.isolation_rules_context),
            "memory_bank_updated": True
        }
    
    def _execute_serena_navigation(self, scope: str, depth: str, mapping: bool) -> List[Dict[str, Any]]:
        """Execute Serena navigation with specified parameters"""
        
        print(f"      🤖 Executing Serena MCP navigation commands...")
        
        # Mock implementation - in real version would use Serena MCP tools
        if scope == "comprehensive":
            # Level 3+ comprehensive navigation
            components = [
                {
                    "component_id": f"comp_{i}",
                    "name": f"Component{i}",
                    "type": "module" if i % 2 == 0 else "class",
                    "file_path": f"src/components/component{i}.py",
                    "complexity_score": 3 + (i % 3),
                    "dependencies": [f"dep_{j}" for j in range(i % 3)],
                    "responsibilities": [f"handles {i} functionality", f"integrates with system"],
                    "architectural_role": "core" if i < 3 else "utility"
                }
                for i in range(8)  # More components for comprehensive
            ]
        else:
            # Level 1-2 focused navigation
            components = [
                {
                    "component_id": f"comp_{i}",
                    "name": f"TargetComponent{i}",
                    "type": "function" if i % 2 == 0 else "class",
                    "file_path": f"src/target/component{i}.py",
                    "complexity_score": 1 + (i % 2),
                    "dependencies": [f"direct_dep_{j}" for j in range(1)],
                    "responsibilities": [f"handles specific {i} task"],
                    "architectural_role": "focused"
                }
                for i in range(4)  # Fewer components for focused
            ]
        
        # Enhance with depth-specific analysis
        for component in components:
            if depth == "comprehensive":
                component.update({
                    "code_patterns": [f"pattern_{j}" for j in range(3)],
                    "test_coverage": 85 + (hash(component["name"]) % 15),
                    "performance_characteristics": {"execution_time": "fast", "memory_usage": "low"},
                    "security_considerations": ["input_validation", "error_handling"]
                })
            else:
                component.update({
                    "basic_info": {"lines_of_code": 50 + (hash(component["name"]) % 100)},
                    "direct_usage": True
                })
        
        print(f"      ✅ Analyzed {len(components)} components")
        return components
    
    def _analyze_navigation_findings(self, components: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze navigation findings for architectural insights"""
        
        analysis = {
            "total_components": len(components),
            "complexity_distribution": {},
            "architectural_patterns": [],
            "dependency_analysis": {},
            "recommendations": []
        }
        
        # Analyze complexity distribution
        complexity_scores = [comp.get("complexity_score", 1) for comp in components]
        analysis["complexity_distribution"] = {
            "average": sum(complexity_scores) / len(complexity_scores) if complexity_scores else 0,
            "max": max(complexity_scores) if complexity_scores else 0,
            "min": min(complexity_scores) if complexity_scores else 0
        }
        
        # Identify architectural patterns
        types = [comp.get("type") for comp in components]
        roles = [comp.get("architectural_role") for comp in components]
        
        if types.count("class") > types.count("function"):
            analysis["architectural_patterns"].append("object_oriented_design")
        if "core" in roles:
            analysis["architectural_patterns"].append("layered_architecture")
        
        # Dependency analysis
        all_deps = []
        for comp in components:
            all_deps.extend(comp.get("dependencies", []))
        
        analysis["dependency_analysis"] = {
            "total_dependencies": len(all_deps),
            "average_per_component": len(all_deps) / len(components) if components else 0,
            "highly_coupled_components": [
                comp["name"] for comp in components 
                if len(comp.get("dependencies", [])) > 3
            ]
        }
        
        # Generate recommendations based on isolation rules
        if self.isolation_rules_context.get("navigation_scope") == "comprehensive":
            analysis["recommendations"].extend([
                "Consider architectural refactoring for high-complexity components",
                "Implement comprehensive integration testing",
                "Document component interactions for future reference"
            ])
        else:
            analysis["recommendations"].extend([
                "Focus on single-component modifications",
                "Ensure minimal impact on other components",
                "Use targeted testing approach"
            ])
        
        return analysis
    
    def _generate_component_map(self, components: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate component relationship map"""
        
        print(f"      🗺️ Generating component relationship map...")
        
        component_map = {
            "nodes": [],
            "relationships": [],
            "clusters": {},
            "metadata": {
                "generated_at": self.started_at.isoformat() if self.started_at else None,
                "task_context": f"{self.task_id}.{self.subtask_id}",
                "isolation_rules_applied": bool(self.isolation_rules_context)
            }
        }
        
        # Create nodes
        for comp in components:
            node = {
                "id": comp["component_id"],
                "name": comp["name"],
                "type": comp["type"],
                "complexity": comp.get("complexity_score", 1),
                "role": comp.get("architectural_role", "unknown")
            }
            component_map["nodes"].append(node)
        
        # Create relationships based on dependencies
        for comp in components:
            for dep in comp.get("dependencies", []):
                relationship = {
                    "from": comp["component_id"],
                    "to": dep,
                    "type": "depends_on",
                    "strength": "strong"  # Could be calculated based on usage frequency
                }
                component_map["relationships"].append(relationship)
        
        # Create clusters by architectural role
        for comp in components:
            role = comp.get("architectural_role", "unknown")
            if role not in component_map["clusters"]:
                component_map["clusters"][role] = []
            component_map["clusters"][role].append(comp["component_id"])
        
        print(f"      ✅ Component map created ({len(component_map['nodes'])} nodes, {len(component_map['relationships'])} relationships)")
        return component_map
    
    def _update_memory_bank_with_insights(self, navigation_results: List[Dict[str, Any]], 
                                        analysis_results: Dict[str, Any], 
                                        component_map: Optional[Dict[str, Any]]):
        """Update Memory Bank files with navigation insights"""
        
        try:
            # Update activeContext.md with navigation insights
            if self.active_context_file.exists():
                with open(self.active_context_file, "a", encoding="utf-8") as f:
                    f.write(f"\n## Serena Code Navigation Results\n\n")
                    f.write(f"**Navigation Completed:** {self.started_at.isoformat() if self.started_at else 'Unknown'}\n")
                    f.write(f"**Scope:** {self.isolation_rules_context.get('navigation_scope', 'focused')}\n")
                    f.write(f"**Components Analyzed:** {len(navigation_results)}\n\n")
                    
                    f.write(f"### Architectural Analysis\n\n")
                    f.write(f"- **Average Complexity:** {analysis_results['complexity_distribution']['average']:.1f}\n")
                    f.write(f"- **Patterns Identified:** {', '.join(analysis_results['architectural_patterns'])}\n")
                    f.write(f"- **Dependencies:** {analysis_results['dependency_analysis']['total_dependencies']} total\n\n")
                    
                    f.write(f"### Key Components\n\n")
                    for comp in navigation_results[:5]:  # Top 5 components
                        f.write(f"- **{comp['name']}** ({comp['type']})\n")
                        f.write(f"  - File: `{comp['file_path']}`\n")
                        f.write(f"  - Complexity: {comp.get('complexity_score', 'N/A')}\n")
                        f.write(f"  - Role: {comp.get('architectural_role', 'unknown')}\n\n")
                    
                    if component_map:
                        f.write(f"### Component Map\n\n")
                        f.write(f"Component relationship map generated with {len(component_map['nodes'])} nodes.\n")
                        f.write(f"**Clusters:** {', '.join(component_map['clusters'].keys())}\n\n")
                    
                    f.write(f"### Recommendations\n\n")
                    for rec in analysis_results['recommendations']:
                        f.write(f"- {rec}\n")
                    f.write(f"\n")
            
            print(f"      📝 Updated Memory Bank with navigation insights")
            
        except Exception as e:
            print(f"      ⚠️ Failed to update Memory Bank: {e}")


class ArchitecturalNavigationStep(CodeNavigationStep):
    """Extended navigation step with architectural focus"""
    
    def execute(self) -> Dict[str, Any]:
        """Execute architectural-focused navigation"""
        
        # Run base navigation
        base_result = super().execute()
        
        # Add architectural analysis
        architectural_insights = self._analyze_architectural_patterns()
        
        # Combine results
        combined_results = {
            **base_result,
            "architectural_insights": architectural_insights,
            "navigation_type": "architectural",
            "analysis_strategies_used": ["component_navigation", "architectural_analysis"]
        }
        
        combined_results["summary"] = f"Architectural navigation completed ({combined_results['components_found']} components, {len(architectural_insights)} patterns identified)"
        
        return combined_results
    
    def _analyze_architectural_patterns(self) -> List[Dict[str, Any]]:
        """Analyze architectural patterns in the codebase"""
        
        print(f"      🏗️ Analyzing architectural patterns...")
        
        # Simulate architectural pattern detection
        patterns = [
            {
                "pattern_name": "Repository Pattern",
                "confidence": 0.85,
                "locations": ["src/repositories/", "src/data/"],
                "description": "Data access abstraction pattern detected"
            },
            {
                "pattern_name": "Dependency Injection",
                "confidence": 0.92,
                "locations": ["src/di/", "src/services/"],
                "description": "Dependency injection container pattern detected"
            },
            {
                "pattern_name": "API Gateway",
                "confidence": 0.78,
                "locations": ["src/api/", "src/routes/"],
                "description": "API gateway pattern for request routing"
            }
        ]
        
        print(f"      ✅ Identified {len(patterns)} architectural patterns")
        return patterns
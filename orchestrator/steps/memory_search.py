#!/usr/bin/env python3
"""
Sara Memory Search Step

This step performs comprehensive memory search using Sara Engine to find
relevant patterns, code examples, and context for the current task.

Integration with Isolation Rules:
- Level 1-2: Focused search for specific patterns
- Level 3+: Comprehensive search across multiple domains
- Rule-driven search depth and strategy selection
"""

import sys
from pathlib import Path
from typing import Dict, List, Optional, Any

# Add project root to path for Sara imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from ..core.workflow_step import WorkflowStep


class MemorySearchStep(WorkflowStep):
    """
    Enhanced Sara Memory Search with isolation rules integration
    """
    
    def execute(self) -> Dict[str, Any]:
        """Execute Sara memory search with rule-driven behavior"""
        
        # Get isolation rules context
        comprehensive = self.isolation_rules_context.get("comprehensive", False)
        search_domains = self.isolation_rules_context.get("search_domains", ["general"])
        max_results = self.isolation_rules_context.get("max_results", 10 if comprehensive else 5)
        
        print(f"   🔍 Sara Memory Search:")
        print(f"      Mode: {'Comprehensive' if comprehensive else 'Focused'}")
        print(f"      Domains: {', '.join(search_domains)}")
        print(f"      Max Results: {max_results}")
        
        # Determine search strategy based on isolation rules
        search_results = self._execute_sara_search(comprehensive, search_domains, max_results)
        
        # Process and enhance results
        enhanced_results = self._enhance_search_results(search_results)
        
        # Update Memory Bank with search findings
        self._update_memory_bank_with_findings(enhanced_results)
        
        return {
            "summary": f"Sara memory search completed ({len(enhanced_results)} relevant patterns found)",
            "search_mode": "comprehensive" if comprehensive else "focused",
            "domains_searched": search_domains,
            "patterns_found": len(enhanced_results),
            "search_results": enhanced_results[:3],  # Top 3 for summary
            "isolation_rules_applied": bool(self.isolation_rules_context),
            "memory_bank_updated": True
        }
    
    def _execute_sara_search(self, comprehensive: bool, domains: List[str], max_results: int) -> List[Dict[str, Any]]:
        """Execute Sara memory search with specified parameters"""
        
        # Mock implementation - in real version would use Sara CLI/API
        print(f"      🤖 Executing Sara search commands...")
        
        # Simulate different search strategies based on rules
        if comprehensive:
            # Level 3+ comprehensive search
            search_results = [
                {
                    "memory_id": f"mem_{i}",
                    "title": f"Pattern {i}: Comprehensive Analysis",
                    "content": f"Detailed pattern analysis for comprehensive implementation approach",
                    "relevance_score": 0.9 - (i * 0.1),
                    "domain": domains[i % len(domains)] if domains else "general",
                    "complexity_level": 3 + (i % 2)
                }
                for i in range(max_results)
            ]
        else:
            # Level 1-2 focused search
            search_results = [
                {
                    "memory_id": f"mem_{i}",
                    "title": f"Pattern {i}: Focused Solution",
                    "content": f"Direct solution pattern for focused implementation",
                    "relevance_score": 0.8 - (i * 0.15),
                    "domain": domains[0] if domains else "general",
                    "complexity_level": 1 + (i % 2)
                }
                for i in range(max_results)
            ]
        
        print(f"      ✅ Found {len(search_results)} memory patterns")
        return search_results
    
    def _enhance_search_results(self, search_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Enhance search results with additional context and analysis"""
        
        enhanced = []
        
        for result in search_results:
            enhanced_result = {
                **result,
                "enhancement_timestamp": self.started_at.isoformat() if self.started_at else None,
                "task_context": {
                    "task_id": self.task_id,
                    "subtask_id": self.subtask_id,
                    "isolation_rules_applied": bool(self.isolation_rules_context)
                },
                "applicability_score": self._calculate_applicability_score(result),
                "implementation_guidance": self._generate_implementation_guidance(result)
            }
            enhanced.append(enhanced_result)
        
        # Sort by applicability score
        enhanced.sort(key=lambda x: x["applicability_score"], reverse=True)
        
        return enhanced
    
    def _calculate_applicability_score(self, result: Dict[str, Any]) -> float:
        """Calculate how applicable this memory is to current task"""
        
        base_relevance = result.get("relevance_score", 0.5)
        
        # Boost score if complexity level matches isolation rules context
        complexity_boost = 0.0
        if self.isolation_rules_context:
            # Simulate complexity matching logic
            task_complexity = self.isolation_rules_context.get("task_complexity_level", 2)
            memory_complexity = result.get("complexity_level", 2)
            
            if abs(task_complexity - memory_complexity) <= 1:
                complexity_boost = 0.2  # Boost for similar complexity
        
        return min(1.0, base_relevance + complexity_boost)
    
    def _generate_implementation_guidance(self, result: Dict[str, Any]) -> str:
        """Generate specific implementation guidance based on memory content"""
        
        memory_title = result.get("title", "Unknown")
        domain = result.get("domain", "general")
        
        if self.isolation_rules_context.get("comprehensive", False):
            # Comprehensive guidance for Level 3+
            guidance = f"Apply {memory_title} pattern with comprehensive approach. "
            guidance += f"Consider integration with {domain} domain patterns. "
            guidance += f"Implement with extensive testing and documentation."
        else:
            # Focused guidance for Level 1-2
            guidance = f"Use {memory_title} for direct implementation. "
            guidance += f"Focus on {domain} domain specifics. "
            guidance += f"Implement with standard testing approach."
        
        return guidance
    
    def _update_memory_bank_with_findings(self, enhanced_results: List[Dict[str, Any]]):
        """Update Memory Bank files with search findings"""
        
        try:
            # Update activeContext.md with search findings
            if self.active_context_file.exists():
                with open(self.active_context_file, "a", encoding="utf-8") as f:
                    f.write(f"\n## Sara Memory Search Results\n\n")
                    f.write(f"**Search Completed:** {self.started_at.isoformat() if self.started_at else 'Unknown'}\n")
                    f.write(f"**Mode:** {'Comprehensive' if self.isolation_rules_context.get('comprehensive') else 'Focused'}\n")
                    f.write(f"**Patterns Found:** {len(enhanced_results)}\n\n")
                    
                    f.write(f"### Top Relevant Patterns\n\n")
                    for i, result in enumerate(enhanced_results[:3], 1):
                        f.write(f"{i}. **{result['title']}** (Score: {result['applicability_score']:.2f})\n")
                        f.write(f"   - Domain: {result['domain']}\n")
                        f.write(f"   - Guidance: {result['implementation_guidance']}\n")
                        f.write(f"   - Memory ID: `{result['memory_id']}`\n\n")
            
            print(f"      📝 Updated Memory Bank with {len(enhanced_results)} search findings")
            
        except Exception as e:
            print(f"      ⚠️ Failed to update Memory Bank: {e}")


class EnhancedMemorySearchStep(MemorySearchStep):
    """Enhanced version with additional search strategies"""
    
    def execute(self) -> Dict[str, Any]:
        """Execute enhanced memory search with multiple strategies"""
        
        # Run base search
        base_result = super().execute()
        
        # Add enhancement-specific search strategies
        enhancement_results = self._run_enhancement_search()
        
        # Combine results
        combined_results = {
            **base_result,
            "enhancement_patterns": enhancement_results,
            "total_patterns": base_result["patterns_found"] + len(enhancement_results),
            "search_strategies_used": ["base_search", "enhancement_search"]
        }
        
        combined_results["summary"] = f"Enhanced Sara search completed ({combined_results['total_patterns']} patterns found)"
        
        return combined_results
    
    def _run_enhancement_search(self) -> List[Dict[str, Any]]:
        """Run additional enhancement-focused search"""
        
        print(f"      🚀 Running enhancement-specific search...")
        
        # Simulate enhancement-specific patterns
        enhancement_patterns = [
            {
                "pattern_id": f"enh_{i}",
                "type": "enhancement",
                "title": f"Enhancement Pattern {i}",
                "description": f"Specific enhancement approach for task optimization",
                "applicability": "high" if i < 2 else "medium"
            }
            for i in range(3)
        ]
        
        print(f"      ✅ Found {len(enhancement_patterns)} enhancement patterns")
        return enhancement_patterns
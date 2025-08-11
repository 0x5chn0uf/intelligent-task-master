"""
Sara Engine Integration for TaskMaster Orchestrator - Context enrichment and intelligent planning
"""

import json
import logging
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class SaraEnrichment:
    """
    Integrates with Sara Engine to enrich TaskMaster workflows with:
    - Historical task context from Sara's memory
    - Semantic search for relevant past implementations
    - Intelligent context extraction for task planning
    - Code patterns and architectural insights
    """
    
    def __init__(self, project_root: Path):
        """
        Initialize Sara enrichment integration.
        
        Args:
            project_root: Project root directory
        """
        self.project_root = Path(project_root)
        self.sara_engine_dir = self.project_root / "sara-engine"
        self.logger = logging.getLogger(__name__)
        
        # Verify Sara Engine is available
        if not self.sara_engine_dir.exists():
            raise RuntimeError(f"Sara Engine not found at {self.sara_engine_dir}")
        
        self.logger.info("Sara enrichment integration initialized")
    
    def get_task_context(self, task_id: str, max_results: int = 5) -> Dict[str, Any]:
        """
        Get enriched context for a task using Sara Engine.
        
        Args:
            task_id: TaskMaster task ID
            max_results: Maximum number of search results to include
            
        Returns:
            Dictionary with enriched context from Sara
        """
        try:
            # Get task details from TaskMaster first
            task_details = self._get_taskmaster_task_details(task_id)
            if not task_details:
                self.logger.warning(f"Could not retrieve TaskMaster details for Task {task_id}")
                return {"error": "Task details not found"}
            
            # Search Sara for relevant context
            context_data = {
                "task_id": task_id,
                "task_details": task_details,
                "sara_context": {}
            }
            
            # 1. Search for similar tasks by title/keywords
            if task_details.get("title"):
                similar_tasks = self._search_sara_memory(
                    task_details["title"], 
                    max_results=max_results
                )
                context_data["sara_context"]["similar_tasks"] = similar_tasks
            
            # 2. Search for technology-specific patterns
            if task_details.get("description"):
                tech_patterns = self._extract_and_search_tech_patterns(
                    task_details["description"], 
                    max_results=max_results
                )
                context_data["sara_context"]["tech_patterns"] = tech_patterns
            
            # 3. Get latest relevant memories
            latest_context = self._get_latest_sara_memories(limit=max_results)
            context_data["sara_context"]["recent_context"] = latest_context
            
            # 4. Search for architectural patterns if this is a complex task
            if self._is_complex_task(task_details):
                arch_patterns = self._search_architectural_patterns(task_details)
                context_data["sara_context"]["architectural_patterns"] = arch_patterns
            
            self.logger.info(f"Sara context enrichment completed for Task {task_id}")
            return context_data
            
        except Exception as e:
            self.logger.error(f"Sara context enrichment failed for Task {task_id}: {e}")
            return {"error": str(e), "task_id": task_id}
    
    def enrich_planning_phase(self, task_id: str, task_details: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enrich the planning phase with Sara intelligence.
        
        Args:
            task_id: TaskMaster task ID
            task_details: Task details from TaskMaster
            
        Returns:
            Planning enrichment data
        """
        try:
            enrichment = {
                "planning_insights": [],
                "implementation_patterns": [],
                "potential_challenges": [],
                "recommended_approach": None
            }
            
            # Search for implementation patterns
            if task_details.get("description"):
                patterns = self._search_implementation_patterns(task_details["description"])
                enrichment["implementation_patterns"] = patterns
            
            # Look for similar task outcomes and lessons learned
            similar_outcomes = self._search_task_outcomes(task_details)
            enrichment["planning_insights"] = similar_outcomes
            
            # Extract potential challenges from similar tasks
            challenges = self._extract_potential_challenges(task_details)
            enrichment["potential_challenges"] = challenges
            
            # Generate recommended approach based on patterns
            recommended = self._generate_recommended_approach(task_details, patterns)
            enrichment["recommended_approach"] = recommended
            
            return enrichment
            
        except Exception as e:
            self.logger.error(f"Planning enrichment failed for Task {task_id}: {e}")
            return {"error": str(e)}
    
    def _get_taskmaster_task_details(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get task details from TaskMaster using MCP tools."""
        try:
            # This would integrate with TaskMaster MCP tools
            # For now, return a placeholder - in real implementation would call:
            # mcp__taskmaster-ai__get_task with task_id
            
            # Placeholder implementation
            return {
                "id": task_id,
                "title": f"Task {task_id}",
                "description": "Task description would be retrieved from TaskMaster",
                "complexity": "unknown"
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get TaskMaster task details for {task_id}: {e}")
            return None
    
    def _search_sara_memory(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Search Sara memory using CLI."""
        try:
            cmd = [
                sys.executable, "-m", "sara.cli.main", 
                "search", query, 
                "--limit", str(max_results),
                "--format", "json"
            ]
            
            result = subprocess.run(
                cmd, 
                cwd=self.sara_engine_dir,
                capture_output=True, 
                text=True, 
                timeout=30
            )
            
            if result.returncode == 0 and result.stdout:
                try:
                    return json.loads(result.stdout)
                except json.JSONDecodeError:
                    # If JSON parsing fails, return structured text results
                    return [{"content": result.stdout, "type": "text_search"}]
            else:
                self.logger.warning(f"Sara search failed: {result.stderr}")
                return []
                
        except Exception as e:
            self.logger.error(f"Sara memory search failed: {e}")
            return []
    
    def _get_latest_sara_memories(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Get latest memories from Sara."""
        try:
            cmd = [
                sys.executable, "-m", "sara.cli.main",
                "latest",
                "--limit", str(limit),
                "--format", "json"
            ]
            
            result = subprocess.run(
                cmd,
                cwd=self.sara_engine_dir,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0 and result.stdout:
                try:
                    return json.loads(result.stdout)
                except json.JSONDecodeError:
                    return [{"content": result.stdout, "type": "latest_memories"}]
            else:
                return []
                
        except Exception as e:
            self.logger.error(f"Failed to get latest Sara memories: {e}")
            return []
    
    def _extract_and_search_tech_patterns(self, description: str, max_results: int = 3) -> List[Dict[str, Any]]:
        """Extract technology keywords and search for patterns."""
        # Extract common technology keywords
        tech_keywords = self._extract_tech_keywords(description)
        
        patterns = []
        for keyword in tech_keywords[:3]:  # Limit to top 3 keywords
            results = self._search_sara_memory(keyword, max_results=2)
            if results:
                patterns.extend(results)
        
        return patterns
    
    def _extract_tech_keywords(self, text: str) -> List[str]:
        """Extract technology-related keywords from text."""
        # Common technology keywords to look for
        tech_terms = [
            "FastAPI", "React", "PostgreSQL", "Redis", "SQLAlchemy", "TypeScript",
            "authentication", "2FA", "JWT", "OAuth", "API", "database", "backend",
            "frontend", "security", "testing", "deployment", "Docker", "Kubernetes"
        ]
        
        text_lower = text.lower()
        found_keywords = []
        
        for term in tech_terms:
            if term.lower() in text_lower:
                found_keywords.append(term)
        
        return found_keywords
    
    def _is_complex_task(self, task_details: Dict[str, Any]) -> bool:
        """Determine if task is complex enough to need architectural patterns."""
        # Simple heuristics for complexity
        description = task_details.get("description", "")
        title = task_details.get("title", "")
        
        complexity_indicators = [
            "architecture", "system", "integration", "microservice", "database",
            "authentication", "security", "performance", "scalability"
        ]
        
        combined_text = (description + " " + title).lower()
        
        return any(indicator in combined_text for indicator in complexity_indicators)
    
    def _search_architectural_patterns(self, task_details: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Search for architectural patterns relevant to the task."""
        arch_queries = [
            "architecture pattern",
            "system design", 
            "integration pattern",
            "hexagonal architecture",
            "dependency injection"
        ]
        
        patterns = []
        for query in arch_queries:
            results = self._search_sara_memory(query, max_results=2)
            patterns.extend(results)
        
        return patterns
    
    def _search_implementation_patterns(self, description: str) -> List[Dict[str, Any]]:
        """Search for implementation patterns based on task description."""
        # Extract key action words and technical terms
        pattern_queries = self._generate_pattern_queries(description)
        
        patterns = []
        for query in pattern_queries:
            results = self._search_sara_memory(query, max_results=2)
            patterns.extend(results)
        
        return patterns
    
    def _generate_pattern_queries(self, description: str) -> List[str]:
        """Generate search queries for implementation patterns."""
        # Extract action verbs and technical nouns
        action_words = ["implement", "create", "build", "develop", "design", "integrate"]
        tech_words = ["API", "endpoint", "component", "service", "model", "database"]
        
        queries = []
        desc_lower = description.lower()
        
        for action in action_words:
            if action in desc_lower:
                queries.append(f"{action} pattern")
        
        for tech in tech_words:
            if tech.lower() in desc_lower:
                queries.append(f"{tech} implementation")
        
        return queries[:3]  # Limit to avoid too many searches
    
    def _search_task_outcomes(self, task_details: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Search for outcomes of similar tasks."""
        title = task_details.get("title", "")
        
        # Search for reflection documents which contain outcomes
        outcome_queries = [
            f"{title} reflection",
            f"{title} outcome",
            "lessons learned",
            "task completion"
        ]
        
        outcomes = []
        for query in outcome_queries:
            results = self._search_sara_memory(query, max_results=2)
            outcomes.extend(results)
        
        return outcomes
    
    def _extract_potential_challenges(self, task_details: Dict[str, Any]) -> List[str]:
        """Extract potential challenges from similar task experiences."""
        # This is a simplified implementation
        # In a real system, this would analyze reflection documents for challenges
        
        common_challenges = [
            "Integration complexity",
            "Testing edge cases", 
            "Performance optimization",
            "Security considerations",
            "Database migration issues",
            "Frontend-backend synchronization"
        ]
        
        # Return a subset based on task characteristics
        description = task_details.get("description", "").lower()
        
        relevant_challenges = []
        if "integration" in description:
            relevant_challenges.append("Integration complexity")
        if "test" in description:
            relevant_challenges.append("Testing edge cases")
        if "security" in description or "auth" in description:
            relevant_challenges.append("Security considerations")
        if "database" in description or "db" in description:
            relevant_challenges.append("Database migration issues")
        
        return relevant_challenges[:3]  # Limit to top 3
    
    def _generate_recommended_approach(self, task_details: Dict[str, Any], 
                                     patterns: List[Dict[str, Any]]) -> Optional[str]:
        """Generate a recommended approach based on patterns and task details."""
        if not patterns:
            return None
        
        # Simple approach recommendation based on found patterns
        approach_elements = []
        
        # Extract approach hints from patterns
        for pattern in patterns[:2]:  # Use top 2 patterns
            content = pattern.get("content", "")
            if content:
                # Extract key implementation insights
                if "start with" in content.lower():
                    approach_elements.append("Follow incremental development approach")
                if "test" in content.lower():
                    approach_elements.append("Implement comprehensive testing")
                if "architecture" in content.lower():
                    approach_elements.append("Design architecture first")
        
        if approach_elements:
            return "; ".join(approach_elements)
        
        return "Follow established patterns from similar implementations"
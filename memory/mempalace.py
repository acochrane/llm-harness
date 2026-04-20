"""MemPalace integration module."""
import subprocess
from typing import Any, Dict, List, Optional


class MemPalaceClient:
    """Client for interacting with MemPalace memory system."""

    def __init__(self, wing: str = "general"):
        self.wing = wing

    def search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search memories using MemPalace."""
        try:
            # Use the mem_helper.py wrapper
            result = subprocess.run(
                ["mem_helper.py", "search", query, "--wing", self.wing],
                capture_output=True,
                text=True,
                timeout=30
            )
            return self._parse_search_result(result.stdout)
        except Exception as e:
            return [{"error": str(e), "query": query}]

    def _parse_search_result(self, output: str) -> List[Dict[str, Any]]:
        """Parse search result output."""
        results = []
        lines = output.strip().split('\n')

        for line in lines:
            if 'Source:' in line or 'path:' in line.lower() or 'line' in line.lower():
                # This is metadata, skip for now
                continue
            if line.strip():
                results.append({
                    "content": line.strip(),
                    "wing": self.wing
                })

        return results

    def store(self, data: str, category: str = "general", tags: Optional[List[str]] = None) -> bool:
        """Store data in MemPalace."""
        try:
            # Note: mem_helper.py doesn't have a direct store command
            # This would need to be implemented or use a different approach
            return False
        except Exception as e:
            print(f"Error storing to MemPalace: {e}")
            return False

    def mine(self, source: str, wing: str = "general") -> bool:
        """Mine memories from a source."""
        try:
            subprocess.run(
                ["mem_helper.py", "mine", source, "--wing", wing],
                capture_output=True,
                timeout=60
            )
            return True
        except Exception as e:
            print(f"Error mining from source: {e}")
            return False

    def status(self) -> Dict[str, Any]:
        """Get MemPalace status."""
        try:
            result = subprocess.run(
                ["mem_helper.py", "status"],
                capture_output=True,
                text=True,
                timeout=30
            )
            return {
                "status": "online",
                "wing": self.wing,
                "output": result.stdout
            }
        except Exception as e:
            return {
                "status": "offline",
                "wing": self.wing,
                "error": str(e)
            }
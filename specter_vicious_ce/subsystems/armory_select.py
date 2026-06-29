"""
ARMORY-SELECT Subsystem
Exploit selection from NIGHTFALL ARMORY
"""
from typing import List, Dict, Any, Optional
from rich.console import Console
from ..core.target import Target
from ..engines.armory import ARMORYSelector

console = Console()


class ArmorySelectSubsystem:
    """ARMORY exploit selection"""

    def __init__(self):
        self.selector = ARMORYSelector()

    def select_exploits_for_vector(
        self,
        attack_vector: str,
        target: Target,
        max_exploits: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Select exploits for specific attack vector

        Args:
            attack_vector: Type of attack (sql_injection, xss, etc.)
            target: Target information
            max_exploits: Maximum exploits to return

        Returns:
            List of exploit payloads
        """
        console.print(f"[cyan]ARMORY-SELECT: Querying {attack_vector} exploits[/cyan]")

        # Extract target tech
        target_tech = None
        if target.tech_stack.framework:
            target_tech = target.tech_stack.framework.lower()
        elif target.tech_stack.server:
            target_tech = target.tech_stack.server.lower()

        # Build defense profile
        defense_profile = {
            "waf": target.defenses.waf_detected,
            "waf_vendor": target.defenses.waf_vendor,
            "rate_limiting": target.defenses.rate_limiting,
        }

        # Query ARMORY
        exploits = self.selector.select_exploits(
            attack_vector=attack_vector,
            target_tech=target_tech,
            defense_profile=defense_profile
        )

        # Limit results
        exploits = exploits[:max_exploits]

        console.print(f"[green]ARMORY-SELECT: {len(exploits)} exploits selected[/green]")
        return exploits

    def select_multi_vector(
        self,
        attack_vectors: List[str],
        target: Target
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Select exploits for multiple attack vectors

        Args:
            attack_vectors: List of attack types
            target: Target information

        Returns:
            Dictionary mapping vectors to exploit lists
        """
        console.print(f"[cyan]ARMORY-SELECT: Querying {len(attack_vectors)} attack vectors[/cyan]")

        results = {}
        for vector in attack_vectors:
            exploits = self.select_exploits_for_vector(vector, target, max_exploits=10)
            results[vector] = exploits

        total_exploits = sum(len(e) for e in results.values())
        console.print(f"[green]ARMORY-SELECT: {total_exploits} total exploits selected[/green]")

        return results

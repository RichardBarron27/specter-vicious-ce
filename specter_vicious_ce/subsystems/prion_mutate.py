"""
PRION-MUTATE Subsystem
GPU-accelerated payload mutation
"""
from typing import List, Dict, Any
from rich.console import Console
from ..core.target import Target
from ..engines.prion import PRIONMutator

console = Console()


class PrionMutateSubsystem:
    """PRION payload mutation engine"""

    def __init__(self):
        self.mutator = PRIONMutator()

    def mutate_payloads(
        self,
        exploits: List[Dict[str, Any]],
        target: Target,
        mutations_per_payload: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Generate mutated payload variants

        Args:
            exploits: Base exploits from ARMORY
            target: Target for mutation context
            mutations_per_payload: Variants per payload

        Returns:
            List of mutated exploit variants
        """
        console.print(f"[cyan]PRION-MUTATE: Generating mutations ({len(exploits)} base payloads)[/cyan]")

        mutated_exploits = []

        # Determine target defense type
        defense_type = "generic"
        if target.defenses.waf_detected:
            if target.defenses.cloudflare_detected:
                defense_type = "cloudflare_waf"
            else:
                defense_type = f"{target.defenses.waf_vendor}_waf".lower()

        # Mutate each payload
        for exploit in exploits:
            base_payload = exploit.get("payload", "")

            # Generate mutations
            mutations = self.mutator.mutate_payload(
                base_payload=base_payload,
                target_defense=defense_type,
                mutation_count=mutations_per_payload,
                gpu_accelerate=self.mutator.gpu_available
            )

            # Add mutations to results
            for idx, mutated_payload in enumerate(mutations):
                mutated_exploit = exploit.copy()
                mutated_exploit["payload"] = mutated_payload
                mutated_exploit["mutation_id"] = idx
                mutated_exploit["base_exploit_id"] = exploit.get("id", "unknown")
                mutated_exploits.append(mutated_exploit)

        console.print(f"[green]PRION-MUTATE: {len(mutated_exploits)} mutations generated[/green]")
        return mutated_exploits

    def mutate_single(
        self,
        payload: str,
        target: Target,
        count: int = 20
    ) -> List[str]:
        """
        Generate mutations for single payload

        Args:
            payload: Base payload
            target: Target context
            count: Number of mutations

        Returns:
            List of mutated payloads
        """
        defense_type = "waf" if target.defenses.waf_detected else "generic"

        mutations = self.mutator.mutate_payload(
            base_payload=payload,
            target_defense=defense_type,
            mutation_count=count,
            gpu_accelerate=self.mutator.gpu_available
        )

        return mutations

"""
SPECTER VICIOUS Campaign Orchestrator
Coordinates subsystems for intelligent web app pentesting
"""
import asyncio
from pathlib import Path
from typing import Optional, Dict, Any
from rich.console import Console
from rich.panel import Panel

from .core.target import Target
from .core.gates import Gate, GateController
from .core.roe import load_roe, ROE
from .subsystems.reconnaissance import ReconnaissanceSubsystem
from .subsystems.reasoning import ReasoningSubsystem
from .subsystems.armory_select import ArmorySelectSubsystem
from .subsystems.prion_mutate import PrionMutateSubsystem
from .subsystems.orchestrate import OrchestrateSubsystem
from .subsystems.adapt import AdaptSubsystem
from .subsystems.report import ReportSubsystem

console = Console()


class ViciousCampaign:
    """SPECTER VICIOUS campaign orchestrator"""

    def __init__(
        self,
        target_url: str,
        gate: Gate,
        roe: ROE,
        deepseek_model: str = "deepseek-r1:7b"
    ):
        self.target = Target(url=target_url)
        self.gate = gate
        self.gate_controller = GateController(gate)
        self.roe = roe

        # Initialize subsystems
        self.reconnaissance = ReconnaissanceSubsystem()
        self.reasoning = ReasoningSubsystem(deepseek_model=deepseek_model)
        self.armory = ArmorySelectSubsystem()
        self.prion = PrionMutateSubsystem()
        self.orchestrate = OrchestrateSubsystem()
        self.adapt = AdaptSubsystem()
        self.report = ReportSubsystem()

    async def execute(self) -> Dict[str, Any]:
        """
        Execute full campaign based on gate level

        Returns:
            Campaign results
        """
        self._print_banner()
        self._print_roe_status()

        # PHASE 1: RECONNAISSANCE (all gates)
        console.print("\n[bold cyan]=== PHASE 1: RECONNAISSANCE ===[/bold cyan]")
        self.target = await self.reconnaissance.profile_target(self.target)

        if not self.target.reachable:
            console.print("[bold red]Target unreachable. Campaign aborted.[/bold red]")
            return {"status": "failed", "reason": "target_unreachable"}

        # OPEN gate: Stop here
        if self.gate == Gate.OPEN:
            console.print("\n[bold yellow]OPEN gate: Reconnaissance only[/bold yellow]")
            return self._finalize_campaign({"status": "reconnaissance_only"})

        # PHASE 2: REASONING (INJECT+)
        console.print("\n[bold cyan]=== PHASE 2: REASONING ===[/bold cyan]")
        strategy = self.reasoning.plan_initial_strategy(self.target)

        # PHASE 3: ARMORY SELECTION (INJECT+)
        console.print("\n[bold cyan]=== PHASE 3: ARMORY SELECTION ===[/bold cyan]")
        exploits_by_vector = self.armory.select_multi_vector(
            strategy.attack_vectors[:3],
            self.target
        )

        # PHASE 4: PRION MUTATION (INJECT+)
        console.print("\n[bold cyan]=== PHASE 4: PRION MUTATION ===[/bold cyan]")
        all_exploits = []
        for vector, exploits in exploits_by_vector.items():
            all_exploits.extend(exploits[:10])

        mutated_exploits = self.prion.mutate_payloads(
            all_exploits,
            self.target,
            mutations_per_payload=20
        )

        # PHASE 5: ORCHESTRATE & ADAPT (INJECT+)
        console.print("\n[bold cyan]=== PHASE 5: ORCHESTRATION ===[/bold cyan]")
        results = await self.orchestrate.execute_attack_wave(
            self.target,
            mutated_exploits[:100],  # Limit initial wave
            parallel=False
        )

        # PHASE 6: ADAPTATION
        console.print("\n[bold cyan]=== PHASE 6: ADAPTATION ===[/bold cyan]")
        analysis = self.adapt.analyze_attack_results(results)

        campaign_results = {
            "status": "completed",
            "gate": self.gate.value,
            "initial_wave": {
                "total_attacks": len(results),
                "successful": analysis["successful"],
                "blocked": analysis["blocked"],
            }
        }

        return self._finalize_campaign(campaign_results)

    def _finalize_campaign(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Finalize campaign and generate reports"""
        console.print("\n[bold cyan]=== PHASE 7: REPORTING ===[/bold cyan]")

        # Generate summary
        self.report.print_summary_table(results)

        # Save report
        output_dir = Path.home() / "reports"
        report_path = self.report.save_report(
            self.target,
            self.gate,
            results,
            output_dir
        )

        results["report_path"] = str(report_path)
        return results

    def _print_banner(self):
        """Print campaign banner"""
        banner = f"""
[bold cyan]SPECTER VICIOUS v1.0.0[/bold cyan]
AI-Driven Web Application Penetration Testing

[bold]Target[/bold]:  {self.target.url}
[bold]Gate[/bold]:    {self.gate.value} - {self.gate_controller.describe()}
[bold]ROE[/bold]:     {self.roe.roe_id} ({self.roe.minutes_remaining()} min remaining)
"""
        console.print(Panel(banner, title="Campaign Initialized", border_style="cyan"))

    def _print_roe_status(self):
        """Print ROE verification status"""
        console.print(f"\n[green]✓ ROE VERIFIED[/green]")
        console.print(f"[cyan]Authorized gates: {', '.join(self.roe.gates_authorized)}[/cyan]")
        console.print(f"[cyan]Scope: {', '.join(self.roe.scope)}[/cyan]")

"""
REASONING Subsystem
DeepSeek R1 strategic attack planning
"""
from typing import Dict, Any, List
from rich.console import Console
from ..core.target import Target
from ..engines.deepseek import DeepSeekEngine, ReasoningResult

console = Console()


class ReasoningSubsystem:
    """AI-powered attack strategy reasoning"""

    def __init__(self, deepseek_model: str = "deepseek-r1:7b"):
        self.engine = DeepSeekEngine(model=deepseek_model)
        self.current_strategy: str = ""
        self.attack_history: List[Dict[str, Any]] = []

    def plan_initial_strategy(self, target: Target) -> ReasoningResult:
        """
        Generate initial attack strategy based on target profile

        Args:
            target: Profiled target

        Returns:
            ReasoningResult with attack plan
        """
        console.print("[cyan]REASONING: Planning attack strategy with DeepSeek R1[/cyan]")

        # Build target profile for reasoning
        profile = {
            "url": target.url,
            "domain": target.domain,
            "tech_stack": {
                "server": target.tech_stack.server,
                "framework": target.tech_stack.framework,
                "cms": target.tech_stack.cms,
                "js_frameworks": target.tech_stack.javascript_frameworks,
            },
            "defenses": {
                "waf": target.defenses.waf_detected,
                "waf_vendor": target.defenses.waf_vendor,
                "cloudflare": target.defenses.cloudflare_detected,
                "rate_limiting": target.defenses.rate_limiting,
                "csrf": target.defenses.csrf_protection,
                "csp": target.defenses.content_security_policy,
                "defense_score": target.defenses.defense_score(),
            },
            "attack_surface": {
                "forms": len(target.attack_surface.forms),
                "endpoints": len(target.attack_surface.endpoints),
                "upload_points": len(target.attack_surface.upload_endpoints),
            }
        }

        # Use DeepSeek R1 for reasoning
        result = self.engine.reason_about_target(profile)

        self.current_strategy = result.strategy
        console.print(f"[green]REASONING complete: {len(result.attack_vectors)} vectors identified[/green]")
        console.print(f"[cyan]Primary vectors: {', '.join(result.attack_vectors[:3])}[/cyan]")

        return result

    def adapt_strategy(
        self,
        attack_result: Dict[str, Any],
        defense_response: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Adapt strategy based on defense response

        Args:
            attack_result: Result of attack attempt
            defense_response: Detected defense behavior

        Returns:
            Updated strategy with countermeasures
        """
        console.print("[cyan]REASONING: Analyzing defense response and adapting[/cyan]")

        # Record attack in history
        self.attack_history.append({
            "attack": attack_result,
            "defense": defense_response
        })

        # Use DeepSeek for countermeasure reasoning
        countermeasures = self.engine.reason_about_defense_response(
            attack_result,
            defense_response
        )

        console.print(f"[green]REASONING: Countermeasures identified[/green]")
        return countermeasures

    def evolve_continuous(
        self,
        failures: List[Dict[str, Any]],
        successes: List[Dict[str, Any]]
    ) -> str:
        """
        Evolve strategy based on attack feedback

        Args:
            failures: Failed attack attempts
            successes: Successful techniques

        Returns:
            Evolved strategy
        """
        console.print(f"[cyan]REASONING: Evolving strategy ({len(failures)} failures, {len(successes)} successes)[/cyan]")

        evolved = self.engine.evolve_strategy(
            self.current_strategy,
            failures,
            successes
        )

        self.current_strategy = evolved
        return evolved

"""
ADAPT Subsystem
Defense response analysis and real-time adaptation
"""
from typing import Dict, Any, List
from rich.console import Console
from .orchestrate import AttackResult

console = Console()


class AdaptSubsystem:
    """Defense analysis and adaptation"""

    def __init__(self):
        self.defense_signatures: Dict[str, int] = {}
        self.block_patterns: List[str] = []

    def analyze_attack_results(
        self,
        results: List[AttackResult]
    ) -> Dict[str, Any]:
        """
        Analyze attack results to detect defense behavior

        Args:
            results: List of attack results

        Returns:
            Defense analysis
        """
        console.print(f"[cyan]ADAPT: Analyzing {len(results)} attack results[/cyan]")

        analysis = {
            "total_attacks": len(results),
            "successful": 0,
            "blocked": 0,
            "errors": 0,
            "defense_behavior": {},
            "block_patterns_detected": [],
            "adaptation_needed": False,
        }

        # Categorize results
        for result in results:
            if result.success:
                analysis["successful"] += 1
            elif result.blocked:
                analysis["blocked"] += 1
            elif result.error:
                analysis["errors"] += 1

        # Detect blocking patterns
        block_status_codes = {}
        for result in results:
            if result.blocked and result.status_code:
                block_status_codes[result.status_code] = block_status_codes.get(result.status_code, 0) + 1

        # Analyze response patterns
        if analysis["blocked"] > 0:
            analysis["defense_behavior"]["blocking_detected"] = True
            analysis["defense_behavior"]["block_rate"] = analysis["blocked"] / len(results)

            # Check for WAF signatures
            waf_detected = self._detect_waf_signatures(results)
            if waf_detected:
                analysis["defense_behavior"]["waf_active"] = True
                analysis["defense_behavior"]["waf_type"] = waf_detected

            # Check for rate limiting
            if 429 in block_status_codes:
                analysis["defense_behavior"]["rate_limiting"] = True

            # Adaptation needed if block rate > 30%
            if analysis["defense_behavior"]["block_rate"] > 0.3:
                analysis["adaptation_needed"] = True

        console.print(f"[yellow]ADAPT: {analysis['blocked']} blocked | {analysis['successful']} successful[/yellow]")

        if analysis["adaptation_needed"]:
            console.print("[red]ADAPT: High block rate - adaptation required[/red]")

        return analysis

    def _detect_waf_signatures(self, results: List[AttackResult]) -> str:
        """Detect WAF type from responses"""
        for result in results:
            if not result.blocked:
                continue

            # Check headers
            for header, value in result.response_headers.items():
                header_lower = header.lower()
                value_lower = str(value).lower()

                if "cloudflare" in value_lower or header_lower == "cf-ray":
                    return "Cloudflare"
                elif "sucuri" in value_lower:
                    return "Sucuri"
                elif "akamai" in value_lower:
                    return "Akamai"
                elif "imperva" in value_lower:
                    return "Imperva"

            # Check response body
            body_lower = result.response_body.lower()
            if "cloudflare" in body_lower:
                return "Cloudflare"
            elif "access denied" in body_lower or "forbidden" in body_lower:
                return "Generic WAF"

        return ""

    def recommend_adaptations(
        self,
        analysis: Dict[str, Any]
    ) -> List[str]:
        """
        Recommend adaptation strategies

        Args:
            analysis: Defense analysis results

        Returns:
            List of adaptation recommendations
        """
        recommendations = []

        if analysis.get("defense_behavior", {}).get("rate_limiting"):
            recommendations.append("increase_delay_between_requests")
            recommendations.append("rotate_user_agents")

        if analysis.get("defense_behavior", {}).get("waf_active"):
            recommendations.append("increase_payload_mutation")
            recommendations.append("use_encoding_variations")
            recommendations.append("fragment_payloads")

        if analysis.get("defense_behavior", {}).get("block_rate", 0) > 0.5:
            recommendations.append("switch_attack_vector")
            recommendations.append("pause_and_retry")

        if not recommendations:
            recommendations.append("continue_current_strategy")

        console.print(f"[cyan]ADAPT: {len(recommendations)} recommendations[/cyan]")
        return recommendations

    def should_continue_attack(self, analysis: Dict[str, Any]) -> bool:
        """Determine if attack should continue"""
        # Stop if everything is blocked
        if analysis["blocked"] == analysis["total_attacks"]:
            return False

        # Continue if any success
        if analysis["successful"] > 0:
            return True

        # Continue if block rate is reasonable
        block_rate = analysis.get("defense_behavior", {}).get("block_rate", 0)
        return block_rate < 0.9

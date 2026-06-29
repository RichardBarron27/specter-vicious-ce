"""
DeepSeek R1 Reasoning Engine
Real integration with local Ollama instance
"""
import os
import json
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
import ollama
from rich.console import Console

console = Console()


@dataclass
class ReasoningResult:
    """Result from DeepSeek R1 reasoning"""
    strategy: str
    reasoning: str
    attack_vectors: List[str]
    priority_order: List[str]
    expected_defenses: List[str]
    countermeasures: List[str]
    confidence: float


class DeepSeekEngine:
    """DeepSeek R1 reasoning engine via Ollama"""

    def __init__(self, model: str = "deepseek-r1:7b", host: str = "http://localhost:11434"):
        self.model = model
        self.host = host
        self.conversation_history: List[Dict[str, str]] = []

        # Verify Ollama connection
        try:
            ollama.list()
        except Exception as e:
            console.print(f"[red]WARNING: Ollama not reachable: {e}[/red]")
            console.print("[yellow]DeepSeek reasoning will be degraded[/yellow]")

    def reason_about_target(self, target_profile: Dict[str, Any]) -> ReasoningResult:
        """
        Use DeepSeek R1 to reason about attack strategy

        Args:
            target_profile: Target information (tech stack, defenses, etc.)

        Returns:
            ReasoningResult with attack strategy
        """
        prompt = self._build_target_analysis_prompt(target_profile)

        try:
            response = ollama.chat(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are an expert penetration tester analyzing web application targets. "
                            "Provide detailed attack strategies based on the target profile. "
                            "Focus on practical exploitation techniques and defense evasion."
                        )
                    },
                    {"role": "user", "content": prompt}
                ]
            )

            response_text = response["message"]["content"]
            return self._parse_reasoning_response(response_text)

        except Exception as e:
            console.print(f"[red]DeepSeek reasoning error: {e}[/red]")
            # Fallback to basic strategy
            return self._fallback_strategy(target_profile)

    def reason_about_defense_response(
        self,
        attack_result: Dict[str, Any],
        defense_response: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Analyze defense response and suggest countermeasures

        Args:
            attack_result: Result of attack attempt
            defense_response: Detected defense behavior

        Returns:
            Countermeasure strategy
        """
        prompt = f"""
Analyze this defense response and suggest countermeasures:

Attack Attempted:
{json.dumps(attack_result, indent=2)}

Defense Response:
{json.dumps(defense_response, indent=2)}

Provide:
1. Defense mechanism identified
2. Evasion techniques
3. Alternative attack vectors
4. Payload mutations needed
"""

        try:
            response = ollama.chat(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a defense evasion expert."},
                    {"role": "user", "content": prompt}
                ]
            )

            return self._parse_countermeasure_response(response["message"]["content"])

        except Exception as e:
            console.print(f"[red]DeepSeek countermeasure reasoning error: {e}[/red]")
            return {"evasion": "fallback", "techniques": ["rate_limiting", "user_agent_rotation"]}

    def evolve_strategy(
        self,
        current_strategy: str,
        failures: List[Dict[str, Any]],
        successes: List[Dict[str, Any]]
    ) -> str:
        """
        Continuously evolve attack strategy based on results

        Args:
            current_strategy: Current attack approach
            failures: Failed attack attempts
            successes: Successful techniques

        Returns:
            Evolved strategy
        """
        prompt = f"""
Current Strategy: {current_strategy}

Failures ({len(failures)} attempts):
{json.dumps(failures[-5:], indent=2)}

Successes ({len(successes)} attempts):
{json.dumps(successes[-3:], indent=2)}

Evolve the attack strategy. What should we try next?
"""

        try:
            response = ollama.chat(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an adaptive penetration testing AI."},
                    {"role": "user", "content": prompt}
                ]
            )

            return response["message"]["content"]

        except Exception as e:
            console.print(f"[red]Strategy evolution error: {e}[/red]")
            return current_strategy

    def _build_target_analysis_prompt(self, profile: Dict[str, Any]) -> str:
        """Build prompt for target analysis"""
        return f"""
Analyze this web application target and provide an attack strategy:

URL: {profile.get('url', 'unknown')}
Tech Stack: {profile.get('tech_stack', {})}
Defenses Detected: {profile.get('defenses', {})}
Attack Surface: {profile.get('attack_surface', {})}

Provide:
1. Primary attack vectors (ranked by likelihood)
2. Defense evasion techniques needed
3. Exploitation sequence
4. Expected challenges
"""

    def _parse_reasoning_response(self, response: str) -> ReasoningResult:
        """Parse DeepSeek response into structured result"""
        # Simple parsing - extract key information
        lines = response.lower()

        attack_vectors = []
        if "sql injection" in lines or "sqli" in lines:
            attack_vectors.append("sql_injection")
        if "xss" in lines or "cross-site scripting" in lines:
            attack_vectors.append("xss")
        if "csrf" in lines:
            attack_vectors.append("csrf")
        if "file upload" in lines:
            attack_vectors.append("file_upload")
        if "authentication" in lines or "auth bypass" in lines:
            attack_vectors.append("auth_bypass")

        if not attack_vectors:
            attack_vectors = ["reconnaissance", "parameter_fuzzing"]

        return ReasoningResult(
            strategy=response[:200],
            reasoning=response,
            attack_vectors=attack_vectors,
            priority_order=attack_vectors,
            expected_defenses=["waf", "rate_limiting"],
            countermeasures=["payload_mutation", "timing_variation"],
            confidence=0.7
        )

    def _parse_countermeasure_response(self, response: str) -> Dict[str, Any]:
        """Parse countermeasure response"""
        return {
            "analysis": response,
            "evasion": "adaptive",
            "techniques": ["payload_mutation", "encoding_variation", "timing_jitter"]
        }

    def _fallback_strategy(self, profile: Dict[str, Any]) -> ReasoningResult:
        """Fallback strategy if DeepSeek unavailable"""
        return ReasoningResult(
            strategy="Progressive exploitation with defense adaptation",
            reasoning="Fallback strategy: systematic testing with mutation",
            attack_vectors=["sql_injection", "xss", "auth_bypass", "file_upload"],
            priority_order=["reconnaissance", "sql_injection", "xss"],
            expected_defenses=["waf", "rate_limiting", "csrf_protection"],
            countermeasures=["payload_mutation", "rate_limiting", "encoding"],
            confidence=0.5
        )

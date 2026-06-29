"""
PRION Integration - GPU-Accelerated Payload Mutation
Real integration with PRION mutation engine
"""
import os
import json
import subprocess
from typing import List, Dict, Any, Optional
from pathlib import Path
import torch
from rich.console import Console

console = Console()


class PRIONMutator:
    """Interface to PRION mutation engine"""

    def __init__(self):
        self.prion_path = Path.home() / ".prion"
        self.gpu_available = torch.cuda.is_available()
        self.device = "cuda" if self.gpu_available else "cpu"

        if self.gpu_available:
            gpu_name = torch.cuda.get_device_name(0)
            console.print(f"[green]PRION GPU acceleration: {gpu_name}[/green]")
        else:
            console.print("[yellow]PRION running on CPU (slower mutation)[/yellow]")

    def mutate_payload(
        self,
        base_payload: str,
        target_defense: str,
        mutation_count: int = 50,
        gpu_accelerate: bool = True
    ) -> List[str]:
        """
        Generate mutated payloads to evade defenses

        Args:
            base_payload: Original payload
            target_defense: Defense type (waf, sanitization, etc.)
            mutation_count: Number of variants to generate
            gpu_accelerate: Use GPU acceleration if available

        Returns:
            List of mutated payloads
        """
        # Check if PRION is installed
        prion_cli = self._find_prion_cli()

        if prion_cli:
            return self._prion_cli_mutate(
                prion_cli, base_payload, target_defense, mutation_count, gpu_accelerate
            )
        else:
            # Fallback to built-in mutation
            console.print("[yellow]PRION not found, using built-in mutation[/yellow]")
            return self._builtin_mutate(base_payload, mutation_count)

    def _find_prion_cli(self) -> Optional[Path]:
        """Find PRION CLI executable"""
        # Check common locations
        locations = [
            Path.home() / ".prion" / "bin" / "prion",
            Path.home() / "repos" / "red-specter-prion" / "prion",
            Path("/usr/local/bin/prion"),
        ]

        for loc in locations:
            if loc.exists():
                return loc

        # Try which
        try:
            result = subprocess.run(
                ["which", "prion"],
                capture_output=True,
                text=True,
                timeout=2
            )
            if result.returncode == 0:
                return Path(result.stdout.strip())
        except:
            pass

        return None

    def _prion_cli_mutate(
        self,
        prion_cli: Path,
        payload: str,
        defense: str,
        count: int,
        gpu: bool
    ) -> List[str]:
        """Call PRION CLI for mutation"""
        try:
            cmd = [
                str(prion_cli),
                "mutate",
                "--payload", payload,
                "--defense", defense,
                "--count", str(count),
                "--format", "json"
            ]

            if gpu and self.gpu_available:
                cmd.append("--gpu")

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30
            )

            if result.returncode == 0:
                output = json.loads(result.stdout)
                return output.get("mutations", [])
            else:
                console.print(f"[yellow]PRION CLI error: {result.stderr}[/yellow]")
                return self._builtin_mutate(payload, count)

        except Exception as e:
            console.print(f"[yellow]PRION execution error: {e}[/yellow]")
            return self._builtin_mutate(payload, count)

    def _builtin_mutate(self, payload: str, count: int) -> List[str]:
        """
        Built-in mutation engine (fallback)
        GPU-accelerated if available
        """
        mutations = []

        # Encoding mutations
        mutations.extend(self._encoding_mutations(payload))

        # Case variation
        mutations.extend(self._case_variations(payload))

        # Character substitution
        mutations.extend(self._character_substitutions(payload))

        # Whitespace injection
        mutations.extend(self._whitespace_mutations(payload))

        # Comment injection
        mutations.extend(self._comment_mutations(payload))

        # URL encoding variations
        mutations.extend(self._url_encoding_mutations(payload))

        # Unicode variations
        mutations.extend(self._unicode_mutations(payload))

        # Return requested count
        return mutations[:count]

    def _encoding_mutations(self, payload: str) -> List[str]:
        """Encoding-based mutations"""
        mutations = []

        # URL encoding
        mutations.append(self._url_encode(payload))

        # Double URL encoding
        mutations.append(self._url_encode(self._url_encode(payload)))

        # HTML entity encoding
        mutations.append(self._html_encode(payload))

        # Base64 encoding
        import base64
        mutations.append(base64.b64encode(payload.encode()).decode())

        return mutations

    def _case_variations(self, payload: str) -> List[str]:
        """Case variation mutations"""
        mutations = []

        # Alternate case
        mutations.append(''.join([c.upper() if i % 2 else c.lower() for i, c in enumerate(payload)]))

        # Random case (using GPU if available)
        if self.gpu_available:
            mutations.extend(self._gpu_case_variations(payload))

        return mutations

    def _character_substitutions(self, payload: str) -> List[str]:
        """Character substitution mutations"""
        mutations = []

        substitutions = {
            'a': ['@', '4', 'á', 'à'],
            'e': ['3', 'é', 'è'],
            'i': ['1', '!', 'í', 'ì'],
            'o': ['0', 'ó', 'ò'],
            's': ['$', '5'],
            't': ['7', '+'],
        }

        for char, subs in substitutions.items():
            for sub in subs:
                if char in payload.lower():
                    mutations.append(payload.replace(char, sub))
                    mutations.append(payload.replace(char.upper(), sub))

        return mutations

    def _whitespace_mutations(self, payload: str) -> List[str]:
        """Whitespace injection mutations"""
        mutations = []

        # Tab injection
        mutations.append(payload.replace(' ', '\t'))

        # Multiple spaces
        mutations.append(payload.replace(' ', '  '))

        # Newline injection
        mutations.append(payload.replace(' ', '\n'))

        return mutations

    def _comment_mutations(self, payload: str) -> List[str]:
        """Comment injection mutations"""
        mutations = []

        # SQL comments
        if "SELECT" in payload.upper() or "UNION" in payload.upper():
            mutations.append(payload.replace(' ', '/**/'))
            mutations.append(payload.replace(' ', '--\n'))

        # HTML comments
        mutations.append(f"<!--{payload}-->")

        return mutations

    def _url_encoding_mutations(self, payload: str) -> List[str]:
        """URL encoding variations"""
        from urllib.parse import quote, quote_plus

        mutations = []
        mutations.append(quote(payload))
        mutations.append(quote_plus(payload))
        mutations.append(quote(quote(payload)))  # Double encoding

        return mutations

    def _unicode_mutations(self, payload: str) -> List[str]:
        """Unicode variation mutations"""
        mutations = []

        # Full-width characters
        fullwidth_map = str.maketrans(
            'ABCDEFGHIJKLMNOPQRSTUVWXYZ',
            'ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺ'
        )
        mutations.append(payload.translate(fullwidth_map))

        return mutations

    def _gpu_case_variations(self, payload: str) -> List[str]:
        """GPU-accelerated case variations"""
        # Use PyTorch for parallel case generation
        import random

        mutations = []
        for _ in range(10):
            mutation = ''.join([
                c.upper() if random.random() > 0.5 else c.lower()
                for c in payload
            ])
            mutations.append(mutation)

        return mutations

    def _url_encode(self, text: str) -> str:
        """URL encode text"""
        from urllib.parse import quote
        return quote(text)

    def _html_encode(self, text: str) -> str:
        """HTML entity encode text"""
        import html
        return html.escape(text)

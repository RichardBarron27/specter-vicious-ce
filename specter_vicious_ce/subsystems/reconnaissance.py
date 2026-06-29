"""
RECONNAISSANCE Subsystem
Active target profiling and defense detection
"""
import asyncio
import time
from typing import Dict, Any
import httpx
from bs4 import BeautifulSoup
from rich.console import Console
from ..core.target import Target, DefenseProfile, TechStack, AttackSurface

console = Console()


class ReconnaissanceSubsystem:
    """Target reconnaissance and profiling"""

    def __init__(self):
        self.timeout = 10
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

    async def profile_target(self, target: Target) -> Target:
        """
        Comprehensive target profiling

        Args:
            target: Target object to profile

        Returns:
            Updated Target with profiling data
        """
        console.print(f"[cyan]RECONNAISSANCE: Profiling {target.url}[/cyan]")

        async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
            # Basic connectivity
            target = await self._check_connectivity(client, target)

            if not target.reachable:
                console.print(f"[red]Target unreachable: {target.url}[/red]")
                return target

            # Technology stack detection
            target.tech_stack = await self._detect_tech_stack(client, target)

            # Defense profiling
            target.defenses = await self._detect_defenses(client, target)

            # Attack surface mapping
            target.attack_surface = await self._map_attack_surface(client, target)

        console.print(f"[green]RECONNAISSANCE complete. Defense score: {target.defenses.defense_score()}/10[/green]")
        return target

    async def _check_connectivity(self, client: httpx.AsyncClient, target: Target) -> Target:
        """Check if target is reachable"""
        try:
            start_time = time.time()
            response = await client.get(
                target.url,
                headers={"User-Agent": self.user_agent}
            )
            end_time = time.time()

            target.reachable = True
            target.status_code = response.status_code
            target.response_time_ms = (end_time - start_time) * 1000

            console.print(f"[green]Target reachable: {response.status_code} ({target.response_time_ms:.0f}ms)[/green]")

        except Exception as e:
            console.print(f"[red]Target unreachable: {e}[/red]")
            target.reachable = False

        return target

    async def _detect_tech_stack(self, client: httpx.AsyncClient, target: Target) -> TechStack:
        """Detect technology stack"""
        tech_stack = TechStack()

        try:
            response = await client.get(
                target.url,
                headers={"User-Agent": self.user_agent}
            )

            # Extract headers
            tech_stack.headers = dict(response.headers)

            # Server detection
            if "server" in response.headers:
                tech_stack.server = response.headers["server"]

            # Framework detection from headers
            if "x-powered-by" in response.headers:
                tech_stack.framework = response.headers["x-powered-by"]

            # Parse HTML for more clues
            if "text/html" in response.headers.get("content-type", ""):
                soup = BeautifulSoup(response.text, "lxml")

                # JavaScript frameworks
                scripts = soup.find_all("script", src=True)
                for script in scripts:
                    src = script.get("src", "").lower()
                    if "react" in src:
                        tech_stack.javascript_frameworks.append("React")
                    elif "vue" in src:
                        tech_stack.javascript_frameworks.append("Vue")
                    elif "angular" in src:
                        tech_stack.javascript_frameworks.append("Angular")

                # CMS detection
                if "wp-content" in response.text or "wp-includes" in response.text:
                    tech_stack.cms = "WordPress"
                elif "Joomla" in response.text:
                    tech_stack.cms = "Joomla"
                elif "Drupal" in response.text:
                    tech_stack.cms = "Drupal"

            console.print(f"[cyan]Tech stack: {tech_stack.server or 'unknown'} | {tech_stack.framework or 'unknown'}[/cyan]")

        except Exception as e:
            console.print(f"[yellow]Tech stack detection error: {e}[/yellow]")

        return tech_stack

    async def _detect_defenses(self, client: httpx.AsyncClient, target: Target) -> DefenseProfile:
        """Detect defense mechanisms"""
        defenses = DefenseProfile()

        try:
            response = await client.get(
                target.url,
                headers={"User-Agent": self.user_agent}
            )

            # WAF detection
            waf_headers = ["cf-ray", "x-cdn", "x-sucuri-id", "x-akamai", "server"]
            for header, value in response.headers.items():
                header_lower = header.lower()

                # Cloudflare
                if header_lower == "cf-ray" or "cloudflare" in str(value).lower():
                    defenses.cloudflare_detected = True
                    defenses.waf_detected = True
                    defenses.waf_vendor = "Cloudflare"

                # Other WAFs
                elif "sucuri" in str(value).lower():
                    defenses.waf_detected = True
                    defenses.waf_vendor = "Sucuri"
                elif "akamai" in str(value).lower():
                    defenses.waf_detected = True
                    defenses.waf_vendor = "Akamai"

            # CSP detection
            if "content-security-policy" in response.headers:
                defenses.content_security_policy = True

            # Test for rate limiting (multiple rapid requests)
            rate_limit_detected = await self._test_rate_limiting(client, target)
            defenses.rate_limiting = rate_limit_detected

            # CSRF detection (look for tokens in forms)
            if "text/html" in response.headers.get("content-type", ""):
                soup = BeautifulSoup(response.text, "lxml")
                forms = soup.find_all("form")
                for form in forms:
                    inputs = form.find_all("input")
                    for inp in inputs:
                        name = inp.get("name", "").lower()
                        if "csrf" in name or "token" in name:
                            defenses.csrf_protection = True
                            break

            defense_score = defenses.defense_score()
            console.print(f"[cyan]Defenses: WAF={defenses.waf_detected} ({defenses.waf_vendor}) | Score={defense_score}/10[/cyan]")

        except Exception as e:
            console.print(f"[yellow]Defense detection error: {e}[/yellow]")

        return defenses

    async def _test_rate_limiting(self, client: httpx.AsyncClient, target: Target) -> bool:
        """Test for rate limiting"""
        try:
            # Send 5 rapid requests
            for _ in range(5):
                response = await client.get(
                    target.url,
                    headers={"User-Agent": self.user_agent}
                )
                if response.status_code == 429:
                    return True

            return False

        except Exception:
            return False

    async def _map_attack_surface(self, client: httpx.AsyncClient, target: Target) -> AttackSurface:
        """Map attack surface"""
        surface = AttackSurface()

        try:
            response = await client.get(
                target.url,
                headers={"User-Agent": self.user_agent}
            )

            if "text/html" in response.headers.get("content-type", ""):
                soup = BeautifulSoup(response.text, "lxml")

                # Find forms
                forms = soup.find_all("form")
                for form in forms:
                    form_data = {
                        "action": form.get("action", ""),
                        "method": form.get("method", "GET"),
                        "inputs": []
                    }

                    inputs = form.find_all("input")
                    for inp in inputs:
                        form_data["inputs"].append({
                            "name": inp.get("name", ""),
                            "type": inp.get("type", "text")
                        })

                        # Track file uploads
                        if inp.get("type") == "file":
                            action = form.get("action", target.url)
                            if action not in surface.upload_endpoints:
                                surface.upload_endpoints.append(action)

                    surface.forms.append(form_data)

                # Find links (endpoints)
                links = soup.find_all("a", href=True)
                for link in links[:50]:  # Limit to 50
                    href = link["href"]
                    if href.startswith("/") or target.domain in href:
                        if href not in surface.endpoints:
                            surface.endpoints.append(href)

                console.print(f"[cyan]Attack surface: {len(surface.forms)} forms | {len(surface.endpoints)} endpoints[/cyan]")

        except Exception as e:
            console.print(f"[yellow]Attack surface mapping error: {e}[/yellow]")

        return surface

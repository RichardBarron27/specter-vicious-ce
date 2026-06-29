"""
ORCHESTRATE Subsystem
Attack execution and timing coordination
"""
import asyncio
import time
import random
from typing import Dict, Any, List, Optional
import httpx
from rich.console import Console
from ..core.target import Target

console = Console()


class AttackResult:
    """Result of attack attempt"""
    def __init__(self):
        self.success = False
        self.status_code: Optional[int] = None
        self.response_time_ms: float = 0.0
        self.blocked = False
        self.error: Optional[str] = None
        self.response_body: str = ""
        self.response_headers: Dict[str, str] = {}
        self.exploit_id: Optional[str] = None
        self.payload: Optional[str] = None


class OrchestrateSubsystem:
    """Attack orchestration and execution"""

    def __init__(self):
        self.timeout = 30
        self.rate_limit_delay = 0.5  # seconds between requests
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
        ]

    async def execute_attack_wave(
        self,
        target: Target,
        exploits: List[Dict[str, Any]],
        endpoint: Optional[str] = None,
        method: str = "GET",
        parallel: bool = False
    ) -> List[AttackResult]:
        """
        Execute wave of attacks

        Args:
            target: Target to attack
            exploits: List of exploit payloads
            endpoint: Specific endpoint (or None for base URL)
            method: HTTP method
            parallel: Execute in parallel (faster but easier to detect)

        Returns:
            List of AttackResults
        """
        console.print(f"[cyan]ORCHESTRATE: Executing {len(exploits)} attacks[/cyan]")

        url = endpoint if endpoint else target.base_url()

        if parallel:
            results = await self._execute_parallel(url, exploits, method)
        else:
            results = await self._execute_sequential(url, exploits, method)

        # Analyze results
        successful = sum(1 for r in results if r.success)
        blocked = sum(1 for r in results if r.blocked)

        console.print(f"[green]ORCHESTRATE: {successful} successful | {blocked} blocked | {len(results)} total[/green]")

        return results

    async def _execute_sequential(
        self,
        url: str,
        exploits: List[Dict[str, Any]],
        method: str
    ) -> List[AttackResult]:
        """Execute attacks sequentially with rate limiting"""
        results = []

        async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
            for idx, exploit in enumerate(exploits):
                console.print(f"[cyan]Attack {idx+1}/{len(exploits)}: {exploit.get('name', 'Unknown')}[/cyan]")

                result = await self._execute_single_attack(
                    client, url, exploit, method
                )
                results.append(result)

                # Rate limiting delay
                if idx < len(exploits) - 1:
                    delay = self.rate_limit_delay + random.uniform(-0.2, 0.2)
                    await asyncio.sleep(delay)

        return results

    async def _execute_parallel(
        self,
        url: str,
        exploits: List[Dict[str, Any]],
        method: str
    ) -> List[AttackResult]:
        """Execute attacks in parallel"""
        async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
            tasks = [
                self._execute_single_attack(client, url, exploit, method)
                for exploit in exploits
            ]
            results = await asyncio.gather(*tasks, return_exceptions=True)

        # Convert exceptions to failed results
        final_results = []
        for r in results:
            if isinstance(r, Exception):
                failed = AttackResult()
                failed.error = str(r)
                final_results.append(failed)
            else:
                final_results.append(r)

        return final_results

    async def _execute_single_attack(
        self,
        client: httpx.AsyncClient,
        url: str,
        exploit: Dict[str, Any],
        method: str
    ) -> AttackResult:
        """Execute single attack"""
        result = AttackResult()
        result.exploit_id = exploit.get("id")
        result.payload = exploit.get("payload")

        try:
            # Random user agent
            headers = {
                "User-Agent": random.choice(self.user_agents)
            }

            start_time = time.time()

            # Execute request based on method
            if method.upper() == "GET":
                # Inject payload in URL parameter
                response = await client.get(
                    url,
                    params={"q": result.payload},
                    headers=headers
                )
            elif method.upper() == "POST":
                # Inject payload in POST body
                response = await client.post(
                    url,
                    data={"input": result.payload},
                    headers=headers
                )
            else:
                response = await client.request(
                    method,
                    url,
                    headers=headers
                )

            end_time = time.time()

            # Record result
            result.status_code = response.status_code
            result.response_time_ms = (end_time - start_time) * 1000
            result.response_body = response.text[:5000]  # Limit to 5KB
            result.response_headers = dict(response.headers)

            # Detect blocking
            if response.status_code in [403, 406, 429, 503]:
                result.blocked = True
            elif "blocked" in response.text.lower() or "forbidden" in response.text.lower():
                result.blocked = True
            elif response.status_code == 200:
                # Heuristic: check if payload reflected
                if result.payload and result.payload in response.text:
                    result.success = True

        except httpx.TimeoutException:
            result.error = "Timeout"
            result.blocked = True  # Might be rate limited
        except httpx.HTTPStatusError as e:
            result.error = f"HTTP {e.response.status_code}"
            result.status_code = e.response.status_code
            result.blocked = True
        except Exception as e:
            result.error = str(e)

        return result

    async def test_single_endpoint(
        self,
        target: Target,
        endpoint: str,
        payload: str,
        method: str = "GET"
    ) -> AttackResult:
        """Test single endpoint with payload"""
        exploit = {
            "id": "test",
            "name": "Test payload",
            "payload": payload
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            result = await self._execute_single_attack(
                client,
                f"{target.base_url()}{endpoint}",
                exploit,
                method
            )

        return result

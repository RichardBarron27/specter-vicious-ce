"""
Target representation and profiling
"""
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from urllib.parse import urlparse


@dataclass
class DefenseProfile:
    """Detected defense mechanisms"""
    waf_detected: bool = False
    waf_vendor: Optional[str] = None
    rate_limiting: bool = False
    ip_blocking: bool = False
    csrf_protection: bool = False
    content_security_policy: bool = False
    sanitization_detected: bool = False
    cloudflare_detected: bool = False

    def defense_score(self) -> int:
        """Calculate defense strength (0-10)"""
        score = 0
        if self.waf_detected:
            score += 3
        if self.cloudflare_detected:
            score += 2
        if self.rate_limiting:
            score += 2
        if self.csrf_protection:
            score += 1
        if self.content_security_policy:
            score += 1
        if self.sanitization_detected:
            score += 1
        return min(score, 10)


@dataclass
class TechStack:
    """Technology stack detection"""
    server: Optional[str] = None
    framework: Optional[str] = None
    language: Optional[str] = None
    database: Optional[str] = None
    cms: Optional[str] = None
    javascript_frameworks: List[str] = field(default_factory=list)
    headers: Dict[str, str] = field(default_factory=dict)


@dataclass
class AttackSurface:
    """Attack surface mapping"""
    endpoints: List[str] = field(default_factory=list)
    forms: List[Dict[str, Any]] = field(default_factory=list)
    parameters: List[str] = field(default_factory=list)
    cookies: List[str] = field(default_factory=list)
    headers_accepted: List[str] = field(default_factory=list)
    upload_endpoints: List[str] = field(default_factory=list)
    api_endpoints: List[str] = field(default_factory=list)


@dataclass
class Target:
    """Web application target"""
    url: str
    domain: str = field(init=False)
    scheme: str = field(init=False)

    # Profiling data
    tech_stack: TechStack = field(default_factory=TechStack)
    defenses: DefenseProfile = field(default_factory=DefenseProfile)
    attack_surface: AttackSurface = field(default_factory=AttackSurface)

    # Status tracking
    reachable: bool = False
    response_time_ms: float = 0.0
    status_code: Optional[int] = None

    def __post_init__(self):
        """Parse URL components"""
        parsed = urlparse(self.url)
        self.domain = parsed.netloc
        self.scheme = parsed.scheme

        # Ensure scheme
        if not self.scheme:
            self.scheme = "https"
            self.url = f"https://{self.url}"
            parsed = urlparse(self.url)
            self.domain = parsed.netloc

    def base_url(self) -> str:
        """Get base URL without path"""
        return f"{self.scheme}://{self.domain}"

    def is_defended(self) -> bool:
        """Check if target has significant defenses"""
        return self.defenses.defense_score() >= 3

    def requires_evolution(self) -> bool:
        """Check if target requires evolution mode"""
        return self.defenses.defense_score() >= 5

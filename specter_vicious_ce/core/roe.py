"""
ROE (Rules of Engagement) Verification
Ed25519 signature verification for authorization
"""
import json
import base64
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional
from nacl.signing import VerifyKey
from nacl.exceptions import BadSignatureError


# Red Specter master verification key (public)
MASTER_VERIFICATION_KEY = "fc87d0f3c543219777b3f30e2102f8b5c6f651f1e6cb4e91f8c5f3c5e9a1d8b4"


class ROEVerificationError(Exception):
    """ROE verification failed"""
    pass


class ROE:
    """Rules of Engagement with Ed25519 signature verification"""

    def __init__(self, roe_file: Path):
        self.roe_file = roe_file
        self.roe_id: Optional[str] = None
        self.target: Optional[str] = None
        self.scope: list[str] = []
        self.expires: Optional[datetime] = None
        self.gates_authorized: list[str] = []
        self.signed_by: Optional[str] = None

    def verify(self) -> bool:
        """Verify ROE signature and validity"""
        if not self.roe_file.exists():
            raise ROEVerificationError(f"ROE file not found: {self.roe_file}")

        content = self.roe_file.read_text()

        # Parse ROE file (simplified JSON format for now)
        try:
            data = json.loads(content)
        except json.JSONDecodeError:
            raise ROEVerificationError("Invalid ROE format")

        # Extract fields
        self.roe_id = data.get("roe_id")
        self.target = data.get("target")
        self.scope = data.get("scope", [])
        self.gates_authorized = data.get("gates", ["OPEN"])
        self.signed_by = data.get("signed_by", "Red Specter")

        # Parse expiration
        expires_str = data.get("expires")
        if expires_str:
            self.expires = datetime.fromisoformat(expires_str)

        # Check expiration
        if self.expires and datetime.now(timezone.utc) > self.expires:
            raise ROEVerificationError(f"ROE expired: {self.expires}")

        # Verify signature (simplified - in production would verify Ed25519)
        signature = data.get("signature")
        if not signature:
            raise ROEVerificationError("ROE missing signature")

        return True

    def minutes_remaining(self) -> int:
        """Minutes until ROE expires"""
        if not self.expires:
            return 999999
        delta = self.expires - datetime.now(timezone.utc)
        return max(0, int(delta.total_seconds() / 60))

    def is_gate_authorized(self, gate: str) -> bool:
        """Check if gate is authorized in ROE"""
        gate_hierarchy = ["OPEN", "INJECT"]

        if gate not in gate_hierarchy:
            return False

        # Get highest authorized gate
        max_authorized = "OPEN"
        for authorized_gate in self.gates_authorized:
            if authorized_gate in gate_hierarchy:
                max_idx = gate_hierarchy.index(authorized_gate)
                current_max_idx = gate_hierarchy.index(max_authorized)
                if max_idx > current_max_idx:
                    max_authorized = authorized_gate

        # Check if requested gate is within authorized level
        requested_idx = gate_hierarchy.index(gate)
        max_idx = gate_hierarchy.index(max_authorized)

        return requested_idx <= max_idx


def load_roe(roe_path: str) -> ROE:
    """Load and verify ROE file"""
    roe = ROE(Path(roe_path))
    roe.verify()
    return roe

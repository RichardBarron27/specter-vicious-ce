"""
Gate System - OPEN / INJECT
Controls subsystem activation and capabilities
"""
from enum import Enum
from typing import Set


class Gate(Enum):
    """Gate levels for SPECTER VICIOUS"""
    OPEN = "OPEN"              # Reconnaissance only
    INJECT = "INJECT"          # Reconnaissance + exploitation

    @classmethod
    def from_string(cls, gate_str: str) -> "Gate":
        """Parse gate from string"""
        gate_str = gate_str.upper()
        for gate in cls:
            if gate.value == gate_str:
                return gate
        raise ValueError(f"Invalid gate: {gate_str}")

    def level(self) -> int:
        """Numeric level for comparison"""
        levels = {
            Gate.OPEN: 1,
            Gate.INJECT: 2,
        }
        return levels[self]

    def __ge__(self, other: "Gate") -> bool:
        """Compare gate levels"""
        return self.level() >= other.level()

    def __gt__(self, other: "Gate") -> bool:
        return self.level() > other.level()

    def __le__(self, other: "Gate") -> bool:
        return self.level() <= other.level()

    def __lt__(self, other: "Gate") -> bool:
        return self.level() < other.level()


class GateController:
    """Controls which subsystems are active based on gate level"""

    def __init__(self, gate: Gate):
        self.gate = gate

    def is_subsystem_enabled(self, subsystem: str) -> bool:
        """Check if subsystem is enabled for current gate"""
        # OPEN gate - reconnaissance only
        if self.gate == Gate.OPEN:
            return subsystem in {"RECONNAISSANCE", "REPORT"}

        # INJECT gate - add exploitation
        elif self.gate == Gate.INJECT:
            return subsystem in {
                "RECONNAISSANCE", "REASONING", "ARMORY-SELECT",
                "PRION-MUTATE", "ORCHESTRATE", "ADAPT", "REPORT"
            }

        return False

    def get_enabled_subsystems(self) -> Set[str]:
        """Get set of all enabled subsystems"""
        all_subsystems = {
            "RECONNAISSANCE", "REASONING", "ARMORY-SELECT", "PRION-MUTATE",
            "ORCHESTRATE", "ADAPT", "REPORT"
        }
        return {s for s in all_subsystems if self.is_subsystem_enabled(s)}

    def describe(self) -> str:
        """Human-readable gate description"""
        descriptions = {
            Gate.OPEN: "Reconnaissance only - passive scanning",
            Gate.INJECT: "Active exploitation - attack execution",
        }
        return descriptions.get(self.gate, "Unknown")

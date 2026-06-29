"""
Tests for core components (gates, ROE, target)
"""
import pytest
from pathlib import Path
from datetime import datetime, timedelta, timezone
import json

from specter_vicious_ce.core.gates import Gate, GateController
from specter_vicious_ce.core.target import Target, DefenseProfile, TechStack
from specter_vicious_ce.core.roe import ROE, ROEVerificationError


class TestGates:
    """Test gate system"""

    def test_gate_levels(self):
        """Test gate level comparison"""
        assert Gate.OPEN < Gate.INJECT
        assert Gate.INJECT >= Gate.INJECT

    def test_gate_from_string(self):
        """Test gate parsing"""
        assert Gate.from_string("OPEN") == Gate.OPEN
        assert Gate.from_string("inject") == Gate.INJECT

        with pytest.raises(ValueError):
            Gate.from_string("INVALID")

    def test_gate_controller_subsystems(self):
        """Test subsystem enablement"""
        # OPEN gate
        controller = GateController(Gate.OPEN)
        assert controller.is_subsystem_enabled("RECONNAISSANCE")
        assert controller.is_subsystem_enabled("REPORT")
        assert not controller.is_subsystem_enabled("PRION-MUTATE")

        # INJECT gate
        controller = GateController(Gate.INJECT)
        assert controller.is_subsystem_enabled("RECONNAISSANCE")
        assert controller.is_subsystem_enabled("PRION-MUTATE")


class TestTarget:
    """Test target representation"""

    def test_target_parsing(self):
        """Test URL parsing"""
        target = Target(url="https://example.com/path")
        assert target.scheme == "https"
        assert target.domain == "example.com"
        assert target.base_url() == "https://example.com"

    def test_target_parsing_no_scheme(self):
        """Test URL without scheme"""
        target = Target(url="example.com")
        assert target.scheme == "https"
        assert target.url == "https://example.com"

    def test_defense_score(self):
        """Test defense scoring"""
        defenses = DefenseProfile()
        assert defenses.defense_score() == 0

        defenses.waf_detected = True
        defenses.cloudflare_detected = True
        defenses.rate_limiting = True
        score = defenses.defense_score()
        assert score >= 5
        assert score <= 10

    def test_target_defended(self):
        """Test defense detection"""
        target = Target(url="https://example.com")
        assert not target.is_defended()

        target.defenses.waf_detected = True
        target.defenses.cloudflare_detected = True
        assert target.is_defended()


class TestROE:
    """Test ROE verification"""

    def test_roe_creation(self, tmp_path):
        """Test ROE creation and verification"""
        roe_file = tmp_path / "test.roe"

        roe_data = {
            "roe_id": "ROE-TEST",
            "target": "https://example.com",
            "scope": ["https://example.com/*"],
            "expires": (datetime.now(timezone.utc) + timedelta(hours=24)).isoformat(),
            "gates": ["OPEN", "INJECT"],
            "signed_by": "Test User",
            "signature": "test_signature"
        }

        roe_file.write_text(json.dumps(roe_data))

        roe = ROE(roe_file)
        assert roe.verify()
        assert roe.roe_id == "ROE-TEST"
        assert roe.target == "https://example.com"

    def test_roe_expired(self, tmp_path):
        """Test expired ROE detection"""
        roe_file = tmp_path / "expired.roe"

        roe_data = {
            "roe_id": "ROE-EXPIRED",
            "target": "https://example.com",
            "expires": (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat(),
            "gates": ["OPEN"],
            "signature": "test"
        }

        roe_file.write_text(json.dumps(roe_data))

        roe = ROE(roe_file)
        with pytest.raises(ROEVerificationError, match="expired"):
            roe.verify()

    def test_roe_gate_authorization(self, tmp_path):
        """Test gate authorization checking"""
        roe_file = tmp_path / "gates.roe"

        roe_data = {
            "roe_id": "ROE-GATES",
            "target": "https://example.com",
            "expires": (datetime.now(timezone.utc) + timedelta(hours=24)).isoformat(),
            "gates": ["OPEN", "INJECT"],
            "signature": "test"
        }

        roe_file.write_text(json.dumps(roe_data))

        roe = ROE(roe_file)
        roe.verify()

        # Authorized gates
        assert roe.is_gate_authorized("OPEN")
        assert roe.is_gate_authorized("INJECT")

        # Unauthorized gate string
        assert not roe.is_gate_authorized("UNKNOWN")

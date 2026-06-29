"""
Tests for AI and mutation engines
"""
import pytest
from specter_vicious_ce.engines.prion import PRIONMutator
from specter_vicious_ce.engines.armory import ARMORYSelector


class TestPRIONMutator:
    """Test PRION mutation engine"""

    def test_mutator_creation(self):
        """Test mutator initialization"""
        mutator = PRIONMutator()
        assert mutator is not None

    def test_encoding_mutations(self):
        """Test encoding mutations"""
        mutator = PRIONMutator()
        payload = "' OR 1=1--"

        mutations = mutator.mutate_payload(
            base_payload=payload,
            target_defense="waf",
            mutation_count=10,
            gpu_accelerate=False
        )

        assert len(mutations) > 0
        assert len(mutations) <= 10

        # Check for URL encoding
        assert any("%27" in m or "%20" in m for m in mutations)

    def test_case_variations(self):
        """Test case variation mutations"""
        mutator = PRIONMutator()
        payload = "SELECT * FROM users"

        mutations = mutator._case_variations(payload)

        assert len(mutations) > 0
        # Should have alternate case versions
        assert any(m != payload for m in mutations)

    def test_character_substitutions(self):
        """Test character substitution"""
        mutator = PRIONMutator()
        payload = "admin"

        mutations = mutator._character_substitutions(payload)

        assert len(mutations) > 0
        # Check for substitutions like a->@, i->!, etc.
        assert any("@" in m or "!" in m or "1" in m for m in mutations)


class TestARMORYSelector:
    """Test ARMORY exploit selection"""

    def test_selector_creation(self):
        """Test selector initialization"""
        selector = ARMORYSelector()
        assert selector is not None

    def test_sql_injection_exploits(self):
        """Test SQL injection exploit selection"""
        selector = ARMORYSelector()

        exploits = selector.select_exploits(
            attack_vector="sql_injection",
            target_tech="mysql"
        )

        assert len(exploits) > 0
        assert all(e.get("type") == "sql_injection" for e in exploits)
        assert all("payload" in e for e in exploits)

    def test_xss_exploits(self):
        """Test XSS exploit selection"""
        selector = ARMORYSelector()

        exploits = selector.select_exploits(
            attack_vector="xss"
        )

        assert len(exploits) > 0
        assert all(e.get("type") == "xss" for e in exploits)
        # Check for script tags
        assert any("<script>" in e.get("payload", "") for e in exploits)

    def test_auth_bypass_exploits(self):
        """Test auth bypass exploits"""
        selector = ARMORYSelector()

        exploits = selector.select_exploits(
            attack_vector="auth_bypass"
        )

        assert len(exploits) > 0
        assert all(e.get("type") == "auth_bypass" for e in exploits)

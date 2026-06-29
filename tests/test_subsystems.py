"""
Tests for subsystems
"""
import pytest
import asyncio
from specter_vicious_ce.core.target import Target
from specter_vicious_ce.subsystems.reasoning import ReasoningSubsystem
from specter_vicious_ce.subsystems.armory_select import ArmorySelectSubsystem
from specter_vicious_ce.subsystems.prion_mutate import PrionMutateSubsystem
from specter_vicious_ce.subsystems.adapt import AdaptSubsystem
from specter_vicious_ce.subsystems.orchestrate import AttackResult


class TestReasoningSubsystem:
    """Test REASONING subsystem"""

    def test_reasoning_creation(self):
        """Test reasoning subsystem creation"""
        reasoning = ReasoningSubsystem()
        assert reasoning is not None

    def test_plan_initial_strategy(self):
        """Test initial strategy planning"""
        reasoning = ReasoningSubsystem()
        target = Target(url="https://example.com")

        # Set up target profile
        target.defenses.waf_detected = True
        target.defenses.cloudflare_detected = True

        result = reasoning.plan_initial_strategy(target)

        assert result is not None
        assert len(result.attack_vectors) > 0
        assert result.confidence > 0


class TestArmorySelectSubsystem:
    """Test ARMORY-SELECT subsystem"""

    def test_armory_select_creation(self):
        """Test armory select creation"""
        armory = ArmorySelectSubsystem()
        assert armory is not None

    def test_select_exploits_for_vector(self):
        """Test exploit selection"""
        armory = ArmorySelectSubsystem()
        target = Target(url="https://example.com")

        exploits = armory.select_exploits_for_vector(
            attack_vector="sql_injection",
            target=target,
            max_exploits=5
        )

        assert len(exploits) > 0
        assert len(exploits) <= 5

    def test_select_multi_vector(self):
        """Test multi-vector selection"""
        armory = ArmorySelectSubsystem()
        target = Target(url="https://example.com")

        vectors = ["sql_injection", "xss"]
        results = armory.select_multi_vector(vectors, target)

        assert len(results) == 2
        assert "sql_injection" in results
        assert "xss" in results


class TestPrionMutateSubsystem:
    """Test PRION-MUTATE subsystem"""

    def test_prion_mutate_creation(self):
        """Test PRION mutate creation"""
        prion = PrionMutateSubsystem()
        assert prion is not None

    def test_mutate_payloads(self):
        """Test payload mutation"""
        prion = PrionMutateSubsystem()
        target = Target(url="https://example.com")
        target.defenses.waf_detected = True

        exploits = [
            {"id": "test1", "payload": "' OR 1=1--"},
            {"id": "test2", "payload": "<script>alert(1)</script>"}
        ]

        mutated = prion.mutate_payloads(
            exploits=exploits,
            target=target,
            mutations_per_payload=5
        )

        # Should have mutations
        assert len(mutated) > len(exploits)

    def test_mutate_single(self):
        """Test single payload mutation"""
        prion = PrionMutateSubsystem()
        target = Target(url="https://example.com")

        mutations = prion.mutate_single(
            payload="admin' OR 1=1--",
            target=target,
            count=10
        )

        assert len(mutations) > 0
        assert len(mutations) <= 10


class TestAdaptSubsystem:
    """Test ADAPT subsystem"""

    def test_adapt_creation(self):
        """Test adapt creation"""
        adapt = AdaptSubsystem()
        assert adapt is not None

    def test_analyze_attack_results(self):
        """Test attack result analysis"""
        adapt = AdaptSubsystem()

        # Create mock results
        results = []
        for i in range(10):
            result = AttackResult()
            result.status_code = 403 if i < 5 else 200
            result.blocked = i < 5
            result.success = i >= 5
            results.append(result)

        analysis = adapt.analyze_attack_results(results)

        assert analysis["total_attacks"] == 10
        assert analysis["successful"] == 5
        assert analysis["blocked"] == 5

    def test_recommend_adaptations(self):
        """Test adaptation recommendations"""
        adapt = AdaptSubsystem()

        analysis = {
            "defense_behavior": {
                "rate_limiting": True,
                "waf_active": True,
                "block_rate": 0.6
            }
        }

        recommendations = adapt.recommend_adaptations(analysis)

        assert len(recommendations) > 0
        assert "increase_payload_mutation" in recommendations

    def test_should_continue_attack(self):
        """Test continue decision"""
        adapt = AdaptSubsystem()

        # Low block rate - should continue
        analysis = {
            "total_attacks": 10,
            "blocked": 3,
            "successful": 5,
            "defense_behavior": {"block_rate": 0.3}
        }
        assert adapt.should_continue_attack(analysis)

        # High block rate - should not continue
        analysis = {
            "total_attacks": 10,
            "blocked": 9,
            "successful": 0,
            "defense_behavior": {"block_rate": 0.9}
        }
        assert not adapt.should_continue_attack(analysis)

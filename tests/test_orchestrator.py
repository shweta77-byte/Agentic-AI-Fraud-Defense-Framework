from datetime import datetime, timedelta, timezone
from fastapi import HTTPException
from fastapi.routing import APIRoute
import pytest
import app.main as main_module
from app.models import Action, Decision, Transaction
from app.services.orchestrator import (
    FraudDefenseOrchestrator,
    TransactionIdConflictError,
)

def make_tx(txid, amount, timestamp, device="known", cp="normal"):
    return Transaction(
        transaction_id=txid,
        account_id="acct",
        merchant_id="merchant",
        counterparty_id=cp,
        device_id=device,
        amount=amount,
        currency="USD",
        country="US",
        channel="RTP",
        timestamp=timestamp,
        kyc_score=0.9,
    )

def test_low_risk_transaction_releases():
    engine = FraudDefenseOrchestrator()
    now = datetime.now(timezone.utc)
    decision = engine.evaluate(make_tx("t1", 50, now))
    assert decision.action == Action.RELEASE
    assert decision.composite_risk < 0.45

def test_suspicious_transaction_is_not_straight_through():
    engine = FraudDefenseOrchestrator()
    now = datetime.now(timezone.utc)

    for i, amount in enumerate([40, 45, 55, 50, 60]):
        engine.evaluate(make_tx(f"base-{i}", amount, now - timedelta(hours=6-i)))

    engine.graph.mark_flagged("counterparty", "risky")
    decision = engine.evaluate(make_tx("suspicious", 3000, now, device="new-device", cp="risky"))

    assert decision.composite_risk >= 0.45
    assert decision.action in {Action.STEP_UP, Action.SOFT_HOLD, Action.ESCALATE}
    assert len(decision.explanation) > 0

def test_feedback_is_audited():
    from app.models import Feedback
    engine = FraudDefenseOrchestrator()
    result = engine.learn(Feedback(transaction_id="x", confirmed_fraud=True, analyst_notes="confirmed"))
    assert result["status"] == "feedback-recorded"
    assert len(engine.audit.for_transaction("x")) == 1


def test_duplicate_identical_transaction_returns_original_decision_without_side_effects():
    engine = FraudDefenseOrchestrator()
    now = datetime.now(timezone.utc)
    tx1 = make_tx("dup-1", 50, now)
    tx2 = make_tx("dup-1", 50, now)

    first = engine.evaluate(tx1)
    events_before = list(engine.events.recent("acct"))
    audit_before = list(engine.audit.for_transaction("dup-1"))
    edges_before = {
        (u, v): dict(data)
        for u, v, data in engine.graph.graph.edges(data=True)
    }

    second = engine.evaluate(tx2)

    assert second == first
    assert second.audit_id == first.audit_id
    assert engine.events.recent("acct") == events_before
    assert len(engine.events.recent("acct")) == 1
    assert engine.audit.for_transaction("dup-1") == audit_before
    assert len(engine.audit.for_transaction("dup-1")) == 1

    edges_after = {
        (u, v): dict(data)
        for u, v, data in engine.graph.graph.edges(data=True)
    }
    assert edges_after == edges_before
    for data in edges_after.values():
        assert data["count"] == 1
        assert data["amount"] == 50.0


def test_transaction_id_reuse_with_different_payload_raises_conflict():
    engine = FraudDefenseOrchestrator()
    now = datetime.now(timezone.utc)
    first = engine.evaluate(make_tx("conflict-1", 50, now))

    with pytest.raises(TransactionIdConflictError):
        engine.evaluate(make_tx("conflict-1", 75, now))

    assert len(engine.events.recent("acct")) == 1
    assert len(engine.audit.for_transaction("conflict-1")) == 1
    assert engine.evaluate(make_tx("conflict-1", 50, now)) == first


def test_failed_evaluation_is_not_cached(monkeypatch):
    engine = FraudDefenseOrchestrator()
    now = datetime.now(timezone.utc)
    tx = make_tx("fail-then-succeed", 50, now)

    original_propose = engine.response.propose

    def fail_once(*args, **kwargs):
        raise RuntimeError("transient detector/response failure")

    monkeypatch.setattr(engine.response, "propose", fail_once)
    with pytest.raises(RuntimeError, match="transient detector/response failure"):
        engine.evaluate(tx)

    assert len(engine.events.recent("acct")) == 0
    assert len(engine.audit.for_transaction("fail-then-succeed")) == 0
    assert engine.graph.graph.number_of_edges() == 0

    monkeypatch.setattr(engine.response, "propose", original_propose)
    decision = engine.evaluate(tx)
    assert decision.transaction_id == "fail-then-succeed"
    assert len(engine.events.recent("acct")) == 1
    assert len(engine.audit.for_transaction("fail-then-succeed")) == 1


def test_api_evaluate_idempotency_and_409_conflict(monkeypatch):
    monkeypatch.setattr(main_module, "engine", FraudDefenseOrchestrator())

    evaluate_routes = [
        r for r in main_module.app.routes
        if isinstance(r, APIRoute) and r.path == "/v1/transactions/evaluate" and "POST" in r.methods
    ]
    assert len(evaluate_routes) == 1
    assert evaluate_routes[0].endpoint is main_module.evaluate
    assert evaluate_routes[0].response_model is Decision

    payload = {
        "transaction_id": "api-tx-1",
        "account_id": "acct-api",
        "merchant_id": "merchant-api",
        "counterparty_id": "cp-api",
        "device_id": "dev-api",
        "amount": 125.0,
        "currency": "USD",
        "country": "US",
        "channel": "RTP",
        "timestamp": "2026-12-16T00:00:00Z",
        "kyc_score": 0.9,
    }

    r1 = main_module.evaluate(Transaction.model_validate(payload))
    r2 = main_module.evaluate(Transaction.model_validate(payload))
    assert r2 == r1
    assert len(main_module.engine.audit.for_transaction("api-tx-1")) == 1

    conflicting_payload = {**payload, "amount": 250.0}
    with pytest.raises(HTTPException) as exc_info:
        main_module.evaluate(Transaction.model_validate(conflicting_payload))
    assert exc_info.value.status_code == 409
    assert "api-tx-1" in exc_info.value.detail

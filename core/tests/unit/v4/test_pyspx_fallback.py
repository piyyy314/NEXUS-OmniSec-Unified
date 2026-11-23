"""Regression tests for the SLH-DSA signing path used by 313-BIND."""
from __future__ import annotations

import pytest
from pqcrypto.sign import sphincs_sha2_128f_simple as slh

from shadow313.v4.temporal_binding.temporal_binding import _sign_slh_dsa, TemporalBindingEngine


class TestSLHDSAAvailability:
    def test_pqcrypto_importable(self):
        assert slh is not None

    def test_key_generation_and_signature_verification(self):
        public_key, secret_key = slh.generate_keypair()
        message = b"shadow313 test"
        signature = slh.sign(secret_key, message)
        assert len(public_key) == 32
        assert len(secret_key) == 64
        assert len(signature) == 17088
        result = slh.verify(public_key, message, signature)
        assert result is None or result is True

    def test_tamper_detection(self):
        public_key, secret_key = slh.generate_keypair()
        signature = slh.sign(secret_key, b"original")
        with pytest.raises((ValueError, TypeError)):
            slh.verify(public_key, b"tampered", signature)


class TestSignSLHDSA:
    def test_returns_hex_signature_and_algorithm(self):
        signature, algorithm = _sign_slh_dsa(b"test")
        assert isinstance(signature, str)
        assert all(char in "0123456789abcdef" for char in signature)
        assert "SLH-DSA" in algorithm
        assert "HMAC" not in algorithm

    def test_algorithm_identifies_fips_205_parameter_set(self):
        _, algorithm = _sign_slh_dsa(b"test")
        assert "FIPS 205" in algorithm
        assert "SHA2-128f" in algorithm

    def test_signature_length_is_slhdsa(self):
        signature, _ = _sign_slh_dsa(b"test")
        assert len(signature) == 34176

    def test_different_messages_produce_different_signatures(self):
        first, _ = _sign_slh_dsa(b"message one")
        second, _ = _sign_slh_dsa(b"message two")
        assert first != second

    def test_empty_and_large_messages_work(self):
        empty_signature, empty_algorithm = _sign_slh_dsa(b"")
        large_signature, large_algorithm = _sign_slh_dsa(b"x" * 100_000)
        assert len(empty_signature) == 34176
        assert len(large_signature) == 34176
        assert "SLH-DSA" in empty_algorithm
        assert "SLH-DSA" in large_algorithm


class TestReceiptWithSLHDSA:
    @pytest.fixture
    def engine(self):
        return TemporalBindingEngine()

    def test_receipt_uses_slhdsa_algorithm(self, engine):
        receipt = engine.bind({"test": "data"})
        assert "SLH-DSA" in receipt.algorithm
        assert "HMAC" not in receipt.algorithm

    def test_receipt_timestamp_ends_313(self, engine):
        receipt = engine.bind({"test": "data"})
        assert receipt.timestamp % 1000 == 313

    def test_receipt_has_real_signature(self, engine):
        receipt = engine.bind({"test": "data"})
        assert len(receipt.slh_sig) == 34176

    def test_receipt_has_ipfs_reference_and_sha3_hash(self, engine):
        receipt = engine.bind({"test": "data"})
        assert receipt.ipfs_cid
        assert len(receipt.sha3_512) == 128

    def test_multiple_receipts_have_unique_signatures(self, engine):
        first = engine.bind({"id": 1})
        second = engine.bind({"id": 2})
        assert first.slh_sig != second.slh_sig

    def test_bind_index_increments(self, engine):
        first = engine.bind({"id": 1})
        second = engine.bind({"id": 2})
        assert second.bind_index == first.bind_index + 1


class TestHMACFallbackBehavior:
    def test_fallback_is_explicit_and_warned(self):
        import inspect
        from shadow313.v4.temporal_binding import temporal_binding as module
        source = inspect.getsource(module._sign_slh_dsa)
        assert "HMAC-SHA256 (fallback)" in source
        assert "CRQC-012" in source
        assert "WARNING" in source

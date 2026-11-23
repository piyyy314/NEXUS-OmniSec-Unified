"""Regression tests for the SLH-DSA signing path used by 313-BIND."""
from __future__ import annotations

import pytest

try:
    # pqcrypto 1.x: standardized FIPS 205 naming and keygen API.
    from pqcrypto.sign.slh_dsa_sha2_128f import keygen, sign, verify
except ImportError:
    # pqcrypto 0.3.x compatibility.
    from pqcrypto.sign.sphincs_sha2_128f_simple import (
        generate_keypair as keygen,
        sign,
        verify,
    )

from shadow313.v4.temporal_binding.temporal_binding import (
    TemporalBindingEngine,
    _sign_slh_dsa,
)


class TestSLHDSAAvailability:
    def test_pqcrypto_importable(self):
        assert callable(keygen)
        assert callable(sign)
        assert callable(verify)

    def test_key_generation_and_signature_verification(self):
        public_key, secret_key = keygen()
        message = b"shadow313 test"
        signature = sign(secret_key, message)
        assert len(public_key) == 32
        assert len(secret_key) == 64
        assert len(signature) == 17088
        result = verify(public_key, message, signature)
        assert result is None or result is True

    def test_tamper_detection(self):
        public_key, secret_key = keygen()
        signature = sign(secret_key, b"original")
        try:
            result = verify(public_key, b"tampered", signature)
        except Exception as exc:
            # pqcrypto 1.x raises InvalidSignatureError for invalid signatures.
            assert exc.__class__.__name__ == "InvalidSignatureError"
        else:
            # pqcrypto 0.3.x returns False for invalid signatures.
            assert result is False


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

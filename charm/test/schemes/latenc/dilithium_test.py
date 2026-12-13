"""Tests for Dilithium signature scheme."""

import unittest

try:
    from charm.toolbox.latticegroup import LatticeGroup
    from charm.schemes.latenc.dilithium_sig import DilithiumSig
    LATTICE_AVAILABLE = True
except ImportError:
    LATTICE_AVAILABLE = False


@unittest.skipUnless(LATTICE_AVAILABLE, "Lattice module not available (NTL not installed)")
class DilithiumSigTest(unittest.TestCase):
    """Test Dilithium sign/verify."""

    def setUp(self):
        self.group = LatticeGroup('DILITHIUM-2')
        self.sig = DilithiumSig(self.group, 'DILITHIUM-2')

    def test_keygen(self):
        pk, sk = self.sig.keygen()
        self.assertIn('A', pk)
        self.assertIn('t', pk)
        self.assertIn('s1', sk)
        self.assertIn('s2', sk)

    def test_sign_verify(self):
        pk, sk = self.sig.keygen()
        msg = b"Test message"
        signature = self.sig.sign(sk, msg)
        self.assertTrue(self.sig.verify(pk, msg, signature))

    def test_wrong_message_fails(self):
        pk, sk = self.sig.keygen()
        msg = b"Original message"
        signature = self.sig.sign(sk, msg)
        self.assertFalse(self.sig.verify(pk, b"Tampered message", signature))

    def test_multiple_roundtrips(self):
        """Test 10 sign/verify cycles with fresh keys."""
        for i in range(10):
            pk, sk = self.sig.keygen()
            msg = f"Message {i}".encode()
            signature = self.sig.sign(sk, msg)
            self.assertTrue(self.sig.verify(pk, msg, signature), f"Failed on trial {i}")

    def test_empty_message(self):
        pk, sk = self.sig.keygen()
        msg = b""
        signature = self.sig.sign(sk, msg)
        self.assertTrue(self.sig.verify(pk, msg, signature))

    def test_long_message(self):
        pk, sk = self.sig.keygen()
        msg = b"A" * 1000
        signature = self.sig.sign(sk, msg)
        self.assertTrue(self.sig.verify(pk, msg, signature))

    def test_string_message(self):
        pk, sk = self.sig.keygen()
        msg = "Unicode string 🔐"
        signature = self.sig.sign(sk, msg)
        self.assertTrue(self.sig.verify(pk, msg, signature))

    def test_public_key_only_forgery_fails(self):
        """A challenge computed by the attacker over self-chosen bytes must not verify."""
        pk, _ = self.sig.keygen()
        msg = b"never signed"
        w_bytes = b"anything"
        c = self.sig._sample_challenge(self.group.serialize(pk['t']) + w_bytes + msg)
        forged_z = self.sig._vec_from_coeffs([[0] * self.sig.n] * self.sig.l)
        for z in (None, forged_z):
            forged = {'z': z, 'c': c, 'w_bytes': w_bytes}
            self.assertFalse(self.sig.verify(pk, msg, forged))

    def test_signature_bound_to_public_key(self):
        pk1, sk1 = self.sig.keygen()
        pk2, _ = self.sig.keygen()
        msg = b"Message"
        signature = self.sig.sign(sk1, msg)
        self.assertFalse(self.sig.verify(pk2, msg, signature))

    def test_tampered_z_fails(self):
        pk, sk = self.sig.keygen()
        msg = b"Message"
        signature = self.sig.sign(sk, msg)
        coeffs = self.sig._vec_coeffs(signature['z'])
        coeffs[0][0] += 2 * self.sig.gamma2
        tampered = {'z': self.sig._vec_from_coeffs(coeffs), 'c': signature['c']}
        self.assertFalse(self.sig.verify(pk, msg, tampered))

    def test_norm_bound_enforced(self):
        pk, sk = self.sig.keygen()
        msg = b"Message"
        signature = self.sig.sign(sk, msg)
        self.assertLess(self.sig._inf_norm_vec(signature['z']), self.sig.gamma1 - self.sig.beta)
        coeffs = self.sig._vec_coeffs(signature['z'])
        coeffs[0][0] = self.sig.gamma1 - self.sig.beta
        oversized = {'z': self.sig._vec_from_coeffs(coeffs), 'c': signature['c']}
        self.assertFalse(self.sig.verify(pk, msg, oversized))

    def test_malformed_signature_fails(self):
        pk, sk = self.sig.keygen()
        msg = b"Message"
        signature = self.sig.sign(sk, msg)
        short_z = self.sig._vec_from_coeffs([[0] * self.sig.n] * (self.sig.l - 1))
        for bad in (None, {}, {'z': signature['z']}, {'c': signature['c']},
                    {'z': signature['c'], 'c': signature['c']},
                    {'z': signature['z'], 'c': signature['z']},
                    {'z': short_z, 'c': signature['c']}):
            self.assertFalse(self.sig.verify(pk, msg, bad))

    def test_all_parameter_sets(self):
        for param_id in ('DILITHIUM-2', 'DILITHIUM-3', 'DILITHIUM-5'):
            group = LatticeGroup(param_id)
            sig = DilithiumSig(group, param_id)
            pk, sk = sig.keygen()
            signature = sig.sign(sk, b"Message")
            self.assertTrue(sig.verify(pk, b"Message", signature), param_id)
            self.assertFalse(sig.verify(pk, b"Other", signature), param_id)


if __name__ == '__main__':
    unittest.main()

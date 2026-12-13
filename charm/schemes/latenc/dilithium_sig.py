"""
Dilithium-style Digital Signature (simplified ML-DSA)

| From: CRYSTALS-Dilithium / ML-DSA (FIPS 204)
| Published in: NIST Post-Quantum Standard
| Assumption: Module-LWE and Module-SIS hardness

* type:           digital signature
* setting:        lattice-based (Module-LWE/SIS)
* security:       EUF-CMA (simplified; full ML-DSA has additional hardening)

This is a simplified Dilithium implementation for prototyping.
It implements the core Fiat-Shamir with Aborts paradigm: the challenge is
derived from HighBits(A*y), and verification recomputes HighBits(A*z - c*t)
and enforces ||z||_inf < gamma1 - beta. Unlike FIPS 204, t is not compressed
(no hints), A is not expanded from a seed, and the code is not constant-time.
It is not interoperable with ML-DSA and is not intended for production use.

:Authors:    J. Ayo Akinyele
:Date:       04/2026
"""

import hashlib
import secrets
from charm.core.math.lattice import LatticeElement
from charm.toolbox.latticegroup import LatticeGroup, POLY, VEC, MAT
from charm.toolbox.LatticeSig import LatticeSig


DILITHIUM_PARAMS = {
    'DILITHIUM-2': {'k': 4, 'l': 4, 'eta': 2, 'gamma1': 2**17, 'gamma2': 95232, 'tau': 39, 'beta': 78},
    'DILITHIUM-3': {'k': 6, 'l': 5, 'eta': 4, 'gamma1': 2**19, 'gamma2': 261888, 'tau': 49, 'beta': 196},
    'DILITHIUM-5': {'k': 8, 'l': 7, 'eta': 2, 'gamma1': 2**19, 'gamma2': 261888, 'tau': 60, 'beta': 120},
}


class DilithiumSig(LatticeSig):
    """Simplified Dilithium (ML-DSA) Digital Signature."""

    def __init__(self, group, param_id='DILITHIUM-2'):
        super().__init__(group)
        if param_id not in DILITHIUM_PARAMS:
            raise ValueError(f"Unknown params: {param_id}. Use: {list(DILITHIUM_PARAMS.keys())}")
        self.params = DILITHIUM_PARAMS[param_id]
        self.k = self.params['k']
        self.l = self.params['l']
        self.eta = self.params['eta']
        self.gamma1 = self.params['gamma1']
        self.gamma2 = self.params['gamma2']
        self.tau = self.params['tau']
        self.beta = self.params['beta']
        self.n = group.degree()
        self.q = group.order()

    def _inf_norm_poly(self, poly):
        """Compute infinity norm of a polynomial (max |coefficient|)."""
        q = self.q
        max_val = 0
        for i in range(self.n):
            c = self.group.get_coeff(poly, i)
            c_centered = min(c, q - c)
            max_val = max(max_val, c_centered)
        return max_val

    def _center(self, c):
        """Map a coefficient in [0, q) to its centered representative."""
        c %= self.q
        return c - self.q if c > (self.q - 1) // 2 else c

    def _vec_coeffs(self, vec_elem):
        """Return the centered coefficients of each polynomial in a VEC."""
        parts = self.group.serialize(vec_elem).decode('ascii').split('|')
        if parts[0] != str(int(VEC)):
            raise ValueError("Expected a VEC element")
        length = int(parts[1])
        polys = []
        for p in parts[2:2 + length]:
            p = p.strip()
            if not (p.startswith('[') and p.endswith(']')):
                raise ValueError("Malformed polynomial")
            coeffs = [int(x) for x in p[1:-1].split()]
            if len(coeffs) > self.n:
                raise ValueError("Polynomial degree too large")
            coeffs += [0] * (self.n - len(coeffs))
            polys.append([self._center(c) for c in coeffs])
        if len(polys) != length:
            raise ValueError("Malformed VEC element")
        return polys

    def _vec_from_coeffs(self, polys):
        """Build a VEC element from lists of integer coefficients."""
        q = self.q
        body = '|'.join('[' + ' '.join(str(c % q) for c in p) + ']' for p in polys)
        return self.group.deserialize(f"{int(VEC)}|{len(polys)}|{body}".encode('ascii'))

    def _inf_norm_vec(self, vec_elem):
        """Compute infinity norm of a vector of polynomials (max over all)."""
        return max(abs(c) for p in self._vec_coeffs(vec_elem) for c in p)

    def _decompose(self, r):
        """FIPS 204 Decompose: r = r1 * 2*gamma2 + r0 with r0 centered."""
        alpha = 2 * self.gamma2
        r %= self.q
        r0 = r % alpha
        if r0 > alpha // 2:
            r0 -= alpha
        if r - r0 == self.q - 1:
            return 0, r0 - 1
        return (r - r0) // alpha, r0

    def _high_bits(self, vec_elem):
        """Encode HighBits of every coefficient of a VEC as bytes."""
        return bytes(self._decompose(c)[0] for p in self._vec_coeffs(vec_elem) for c in p)

    def _low_bits_norm(self, vec_elem):
        """Infinity norm of LowBits over every coefficient of a VEC."""
        return max(abs(self._decompose(c)[1]) for p in self._vec_coeffs(vec_elem) for c in p)

    def _challenge_seed(self, A, t, w1_bytes, msg):
        """Bind the challenge to the public key, HighBits(w) and the message."""
        tr = hashlib.sha256(self.group.serialize(A) + self.group.serialize(t)).digest()
        return tr + w1_bytes + msg

    def _sample_small_vec(self, length):
        """Sample a VEC with CBD(eta) coefficients, so ||s||_inf <= eta."""
        return self._vec_from_coeffs(
            [[self._center(self.group.get_coeff(self.group.cbd_sample(self.eta), i))
              for i in range(self.n)] for _ in range(length)])

    def _sample_mask_vec(self):
        """Sample y with uniform coefficients in [-gamma1 + 1, gamma1]."""
        g1 = self.gamma1
        return self._vec_from_coeffs(
            [[secrets.randbelow(2 * g1) - g1 + 1 for _ in range(self.n)]
             for _ in range(self.l)])

    def _sample_challenge(self, seed):
        """Sample a sparse polynomial c with tau coefficients in {-1, 1}."""
        q = self.q
        coeffs = [0] * self.n
        h = hashlib.sha256(seed).digest()
        pos = 0
        for i in range(self.tau):
            # Deterministic position and sign from hash
            idx_hash = hashlib.sha256(h + i.to_bytes(4, 'little') + b'idx').digest()
            sign_hash = hashlib.sha256(h + i.to_bytes(4, 'little') + b'sign').digest()
            idx = int.from_bytes(idx_hash[:4], 'little') % self.n
            sign = 1 if sign_hash[0] & 1 else -1
            coeffs[idx] = sign
        return self.group.poly_from_coeffs(coeffs)

    def keygen(self):
        """
        Dilithium KeyGen.

        Returns (pk, sk) where:
            pk = (A, t)   -- A is k×l matrix, t = A*s1 + s2
            sk = (s1, s2) -- secret vectors
        """
        A = self.group.random_mat(self.k, self.l)
        s1 = self._sample_small_vec(self.l)
        s2 = self._sample_small_vec(self.k)
        t = A * s1 + s2
        pk = {'A': A, 't': t}
        sk = {'s1': s1, 's2': s2, 'A': A, 't': t}
        return pk, sk

    def sign(self, sk, msg):
        """
        Dilithium Sign (Fiat-Shamir with Aborts).

        Returns signature (z, c) or raises if too many rejections.
        """
        A, s1, s2 = sk['A'], sk['s1'], sk['s2']
        if isinstance(msg, str):
            msg = msg.encode('utf-8')
        t = sk['t']
        max_attempts = 100
        for attempt in range(max_attempts):
            # Sample masking vector y with uniform coefficients in [-gamma1 + 1, gamma1]
            y = self._sample_mask_vec()
            # w = A * y
            w = A * y
            # Commit: hash(tr || HighBits(w) || msg)
            c = self._sample_challenge(self._challenge_seed(A, t, self._high_bits(w), msg))
            # z = y + c * s1
            # c * s1: POLY * VEC = componentwise multiply each poly in s1 by c
            z = y + s1 * c
            # Rejection: z must not leak s1, and HighBits(A*z - c*t) must equal HighBits(w)
            if self._inf_norm_vec(z) >= self.gamma1 - self.beta:
                continue
            if self._low_bits_norm(w - s2 * c) >= self.gamma2 - self.beta:
                continue
            return {'z': z, 'c': c}
        raise RuntimeError("Signing failed: too many rejections")

    def verify(self, pk, msg, sig):
        """
        Dilithium Verify (simplified).

        Checks:
        1. z is a length-l VEC with ||z||_inf < gamma1 - beta
        2. Recompute w1 = HighBits(A*z - c*t) and verify c == H(tr || w1 || msg)

        Returns True if the signature is valid.
        """
        A, t = pk['A'], pk['t']
        if not isinstance(sig, dict) or 'z' not in sig or 'c' not in sig:
            return False
        z, c = sig['z'], sig['c']
        if not isinstance(z, LatticeElement) or not isinstance(c, LatticeElement):
            return False
        if isinstance(msg, str):
            msg = msg.encode('utf-8')
        try:
            if not self.group.serialize(c).startswith(f"{int(POLY)}|".encode('ascii')):
                return False
            z_coeffs = self._vec_coeffs(z)
            if len(z_coeffs) != self.l:
                return False

            # Step 1: norm bound on z
            if max(abs(v) for p in z_coeffs for v in p) >= self.gamma1 - self.beta:
                return False

            # Step 2: A*z - c*t = A*y - c*s2, whose HighBits equal HighBits(w)
            w1_bytes = self._high_bits(A * z - t * c)
        except (ValueError, TypeError):
            return False
        c_prime = self._sample_challenge(self._challenge_seed(A, t, w1_bytes, msg))
        return c == c_prime


def main():
    """Example usage and self-test."""
    group = LatticeGroup('DILITHIUM-2')
    sig_scheme = DilithiumSig(group, 'DILITHIUM-2')

    pk, sk = sig_scheme.keygen()
    print("Dilithium KeyGen OK")

    msg = b"Sign this message!"
    signature = sig_scheme.sign(sk, msg)
    print("Dilithium Sign OK")

    valid = sig_scheme.verify(pk, msg, signature)
    print(f"Dilithium Verify: {valid}")

    # Verify with wrong message should fail
    invalid = sig_scheme.verify(pk, b"Wrong message", signature)
    print(f"Dilithium Wrong msg verify: {invalid} (should be False)")

    # Multiple trials
    success = 0
    trials = 20
    for i in range(trials):
        pk, sk = sig_scheme.keygen()
        m = f"Message {i}".encode()
        s = sig_scheme.sign(sk, m)
        if sig_scheme.verify(pk, m, s):
            success += 1
    print(f"\nSign/Verify roundtrip: {success}/{trials}")


if __name__ == "__main__":
    main()

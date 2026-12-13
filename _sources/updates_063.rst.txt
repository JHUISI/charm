Changes in v0.63
=======================

This release adds lattice-based (post-quantum) cryptography: a C++ extension backed by
the NTL library, a Python wrapper, and four lattice-based schemes. The lattice module is
opt-in: build it with ``LAT_MOD=yes`` (requires NTL) or ``./configure.sh --enable-lattice``.

.. note::

   The lattice schemes are simplified prototypes. They are not interoperable with
   FIPS 203 / FIPS 204 and are not constant-time. Do not use them in production.

Lattice Module
^^^^^^^^^^^^^^

- C++ extension ``charm.core.math.lattice`` backed by NTL:

  - Polynomial ring arithmetic in R_q = Z_q[X]/(X^n+1)
  - CDT-based discrete Gaussian sampling
  - Vector/matrix operations for Module-LWE schemes
  - Compress/decompress, CBD sampling, matrix transpose
  - SHA-256 deterministic hashing to ring elements
  - Full serialization/deserialization

- Python wrapper ``charm.toolbox.latticegroup.LatticeGroup``, with an API consistent with
  ``PairingGroup`` / ``ECGroup`` / ``IntegerGroup``:

  - Named parameter sets: ``RLWE-256-7681``, ``RLWE-512-12289``, ``KYBER-512``,
    ``KYBER-768``, ``KYBER-1024``, ``DILITHIUM-2``, ``DILITHIUM-3``, ``DILITHIUM-5``
  - Custom parameters via ``LatticeGroup(n=512, q=12289)``

- ``LatticeKEM`` and ``LatticeSig`` abstract base classes.
- NTL library detection in the build system (pkg-config, Homebrew, standard paths).
- ``--enable-lattice`` flag in ``configure.sh``.

New Lattice Schemes
^^^^^^^^^^^^^^^^^^^

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Module
     - Description
   * - ``rlwe_pke.py``
     - Ring-LWE public key encryption (LPR)
   * - ``kyber_kem.py``
     - Simplified ML-KEM (FIPS 203) key encapsulation
   * - ``dilithium_sig.py``
     - Simplified ML-DSA (FIPS 204) digital signatures
   * - ``lattice_ibe_abb10.py``
     - Simplified ABB10 identity-based encryption

Fixed
^^^^^

- Python 3.13+: fixed enum name-mangling crash (``EnumValue.__value`` -> ``_EnumValue__value``).
- Python 3.13+: fixed ``param_info`` being ``None`` when ``config.py`` is unconfigured.
- Python 3.12: fixed segfault during interpreter shutdown in C extensions.
- Benchmark timing units (#309): renamed ``cpu_time_ms``/``real_time_ms`` to
  ``cpu_time_secs``/``real_time_secs``; fixed the ``Benchmark_print`` CPU label from ``ms`` to ``s``.
- Kyber-512: fixed the noise parameter; ``sqrt(eta/2)`` is now used as the Gaussian sigma to
  match the CBD variance.

Security
^^^^^^^^

- Fixed 13 vulnerabilities identified in a security audit.
- Disabled unsafe pickle deserialization by default in the ``protocol`` module.

Since v0.63 (development branch)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

These changes are on the ``dev`` branch and are not part of the v0.63 tag.

- **Dilithium signature forgery fix.** ``DilithiumSig.verify()`` built the Fiat-Shamir
  challenge from signature-supplied data and never used ``z``, so anyone holding only the
  public key could forge signatures. ``verify()`` now recomputes ``HighBits(A*z - c*t)`` and
  enforces ``||z||_inf < gamma1 - beta``; ``sign()`` applies the matching rejection sampling.
  Signatures are now ``{z, c}``; signatures from earlier versions no longer verify.
  Reported by `@kta1kri <https://github.com/kta1kri>`_.
- **Authenticated ABE payloads.** BSW07 (both implementations), LSW08, Waters09, Waters11,
  AW11, RW15, YJ14 MAABE, YAHK14, AC17 and CGW15 now encapsulate a fresh session key;
  HKDF-SHA256 and AES-256-GCM protect the message and the ciphertext policy/context.
  Missing or invalid authentication raises ``InvalidCiphertext`` (``ValueError``). Legacy
  ciphertexts require migration. YAHK14 returns ``False`` for an unsatisfied policy instead
  of GT 1.
- **Python 3.8, 3.9 and 3.10 dropped** (end of life). Python 3.11 is the minimum supported
  version; CI, wheels, tox, ``python_requires`` and the install/configure scripts target
  Python 3.11-3.15.

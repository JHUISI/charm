.. _schemes:

Implemented Schemes
-----------------------------------------

.. sectionauthor:: J. Ayo Akinyele

This section contains documentation for all cryptographic schemes implemented in Charm.
Schemes are organized by type: attribute-based encryption (ABE), public-key encryption,
public-key signatures, identity-based encryption, threshold signatures, and more.
Each scheme includes implementation details, security assumptions, and usage examples.

Threshold Signatures
^^^^^^^^^^^^^^^^^^^^

Charm provides three production-ready threshold ECDSA implementations for MPC-based
distributed signing. These enable *t-of-n* signing where any *t* parties can
collaboratively produce a valid signature without reconstructing the private key.

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - Scheme
     - Description
     - Reference
   * - **GG18**
     - Classic Paillier-based threshold ECDSA (4-round interactive signing)
     - `Gennaro & Goldfeder 2018 <https://eprint.iacr.org/2019/114.pdf>`_
   * - **CGGMP21**
     - UC-secure with identifiable aborts and presigning
     - `Canetti et al. 2021 <https://eprint.iacr.org/2021/060>`_
   * - **DKLS23**
     - OT-based MtA with non-interactive presigning
     - `Doerner et al. 2023 <https://eprint.iacr.org/2023/765>`_

All schemes support **secp256k1** (Bitcoin, XRPL) and other elliptic curves.
See :doc:`threshold` for detailed documentation, API reference, and usage examples.

**Quick Example (GG18):**

.. code-block:: python

    from charm.toolbox.ecgroup import ECGroup
    from charm.toolbox.eccurve import secp256k1
    from charm.schemes.threshold import GG18

    group = ECGroup(secp256k1)
    gg18 = GG18(group, threshold=2, num_parties=3)
    key_shares, public_key = gg18.keygen()
    signature = gg18.sign(key_shares[:2], b"message")
    assert gg18.verify(public_key, b"message", signature)

Lattice-Based (Post-Quantum) Schemes
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Charm includes four lattice-based schemes built on the ``charm.core.math.lattice`` C++
extension and the ``LatticeGroup`` wrapper. The module is opt-in: build it with
``LAT_MOD=yes`` or ``./configure.sh --enable-lattice`` (requires NTL).

.. warning::

   These are simplified prototypes. They are not interoperable with FIPS 203 / FIPS 204
   and are not constant-time. Do not use them in production.

.. list-table::
   :header-rows: 1
   :widths: 25 40 35

   * - Scheme
     - Description
     - Parameter sets
   * - :doc:`RLWE-PKE <charm/schemes/latenc/rlwe_pke>`
     - Ring-LWE public key encryption (LPR)
     - any ``LatticeGroup`` (e.g. ``RLWE-256-7681``)
   * - :doc:`Kyber KEM <charm/schemes/latenc/kyber_kem>`
     - Simplified ML-KEM (FIPS 203) key encapsulation
     - ``KYBER-512``, ``KYBER-768``, ``KYBER-1024``
   * - :doc:`Dilithium <charm/schemes/latenc/dilithium_sig>`
     - Simplified ML-DSA (FIPS 204) digital signatures
     - ``DILITHIUM-2``, ``DILITHIUM-3``, ``DILITHIUM-5``
   * - :doc:`Lattice IBE <charm/schemes/latenc/lattice_ibe_abb10>`
     - Simplified ABB10 identity-based encryption
     - any ``LatticeGroup`` (e.g. ``RLWE-256-7681``)

**Quick Example (Dilithium):**

.. code-block:: python

    from charm.toolbox.latticegroup import LatticeGroup
    from charm.schemes.latenc.dilithium_sig import DilithiumSig

    group = LatticeGroup('DILITHIUM-2')
    dsa = DilithiumSig(group, 'DILITHIUM-2')
    pk, sk = dsa.keygen()
    sig = dsa.sign(sk, b"message")
    assert dsa.verify(pk, b"message", sig)

Other Schemes
^^^^^^^^^^^^^

.. begin_auto_scheme_list
.. toctree::
   :maxdepth: 1

   charm/schemes/aggrsign_bls
   charm/schemes/aggrsign_MuSig
   charm/schemes/blindsig_ps16
   charm/schemes/chamhash_adm05
   charm/schemes/chamhash_rsa_hw09
   charm/schemes/encap_bchk05
   charm/schemes/joye_scheme
   charm/schemes/lem_scheme
   charm/schemes/pk_vrf
   charm/schemes/pre_mg07
   charm/schemes/protocol_a01
   charm/schemes/protocol_ao00
   charm/schemes/protocol_cns07
   charm/schemes/protocol_schnorr91
   charm/schemes/sigma1
   charm/schemes/sigma2
   charm/schemes/sigma3
   charm/schemes/abenc/abenc_accountability_jyjxgd20
   charm/schemes/abenc/abenc_bsw07
   charm/schemes/abenc/abenc_ca_cpabe_ar17
   charm/schemes/abenc/abenc_dacmacs_yj14
   charm/schemes/abenc/abenc_lsw08
   charm/schemes/abenc/abenc_maabe_rw15
   charm/schemes/abenc/abenc_maabe_yj14
   charm/schemes/abenc/abenc_tbpre_lww14
   charm/schemes/abenc/abenc_unmcpabe_yahk14
   charm/schemes/abenc/abenc_waters09
   charm/schemes/abenc/abenc_yct14
   charm/schemes/abenc/abenc_yllc15
   charm/schemes/abenc/ac17
   charm/schemes/abenc/bsw07
   charm/schemes/abenc/cgw15
   charm/schemes/abenc/dabe_aw11
   charm/schemes/abenc/dfa_fe12
   charm/schemes/abenc/pk_hve08
   charm/schemes/abenc/waters11
   charm/schemes/pkenc/pkenc_cs98
   charm/schemes/pkenc/pkenc_elgamal85
   charm/schemes/pkenc/pkenc_gm82
   charm/schemes/pkenc/pkenc_paillier99
   charm/schemes/pkenc/pkenc_rabin
   charm/schemes/pkenc/pkenc_rsa
   charm/schemes/pksig/pksig_bls04
   charm/schemes/pksig/pksig_boyen
   charm/schemes/pksig/pksig_chch
   charm/schemes/pksig/pksig_chp
   charm/schemes/pksig/pksig_cl03
   charm/schemes/pksig/pksig_cl04
   charm/schemes/pksig/pksig_cllww12_z
   charm/schemes/pksig/pksig_CW13_z
   charm/schemes/pksig/pksig_cyh
   charm/schemes/pksig/pksig_dsa
   charm/schemes/pksig/pksig_ecdsa
   charm/schemes/pksig/pksig_hess
   charm/schemes/pksig/pksig_hw
   charm/schemes/pksig/pksig_lamport
   charm/schemes/pksig/pksig_ps01
   charm/schemes/pksig/pksig_ps02
   charm/schemes/pksig/pksig_ps03
   charm/schemes/pksig/pksig_rsa_hw09
   charm/schemes/pksig/pksig_schnorr91
   charm/schemes/pksig/pksig_waters
   charm/schemes/pksig/pksig_waters05
   charm/schemes/pksig/pksig_waters09
   charm/schemes/ibenc/clpkc_rp03
   charm/schemes/ibenc/ibenc_bb03
   charm/schemes/ibenc/ibenc_bf01
   charm/schemes/ibenc/ibenc_ckrs09
   charm/schemes/ibenc/ibenc_cllww12_z
   charm/schemes/ibenc/ibenc_CW13_z
   charm/schemes/ibenc/ibenc_lsw08
   charm/schemes/ibenc/ibenc_sw05
   charm/schemes/ibenc/ibenc_waters05
   charm/schemes/ibenc/ibenc_waters05_z
   charm/schemes/ibenc/ibenc_waters09
   charm/schemes/ibenc/ibenc_waters09_z
   charm/schemes/prenc/pre_afgh06
   charm/schemes/prenc/pre_bbs98
   charm/schemes/prenc/pre_nal16
   charm/schemes/hibenc/hibenc_bb04
   charm/schemes/hibenc/hibenc_lew11
   charm/schemes/commit/commit_gs08
   charm/schemes/commit/commit_pedersen92
   charm/schemes/grpsig/groupsig_bgls04
   charm/schemes/grpsig/groupsig_bgls04_var
   charm/schemes/latenc/dilithium_sig
   charm/schemes/latenc/kyber_kem
   charm/schemes/latenc/lattice_ibe_abb10
   charm/schemes/latenc/rlwe_pke

.. end_auto_scheme_list


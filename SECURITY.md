# Security Policy

## Reporting a Vulnerability

Please report security issues privately. Do not open a public issue or pull request.

Use GitHub's private vulnerability reporting: go to the
[Security tab](https://github.com/JHUISI/charm/security) of this repository and choose
**Report a vulnerability**.

Please include the affected module, the Charm version or commit, and a proof of concept
if you have one.

## Supported Versions

Security fixes are made on the `dev` branch and released in the next version. Charm
supports Python 3.11 and later.

## Disclosure and Credit

We credit reporters in the `CHANGELOG` and in the published GitHub Security Advisory
unless you ask to stay anonymous.

## Scope

The lattice schemes (`charm.schemes.latenc`) are simplified prototypes. They are not
interoperable with FIPS 203/204 and are not constant-time. Do not use them in production.

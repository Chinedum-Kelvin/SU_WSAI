"""wsai.data: where training data comes from and how it is let in.

- crawler: the search stage; a polite crawler that obeys robots.txt
- chain:   the data chain; audit, compile, process, approve, sign, register, verify

Pure Python plus the `cryptography` package for Ed25519 signatures. No PyTorch.
"""

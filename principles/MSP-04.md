# MSP-04: Encryption at rest with user-held keys

Under user-key mode the provider holds ciphertext and cannot produce cleartext from its own state. A claim of encryption at rest is not sufficient when the provider also holds the key, or holds a field derived from the plaintext that lets it confirm a guess about content it says it cannot read.

## Required decisions

- The key that decrypts a memory is derived from or held by the user. Provider-side state contains a key identifier, never the key.
- The provider's at-rest footprint for a memory is limited to a declared field set. Ciphertext, nonce, integrity tag, key identifier, and record identity are inside it; anything else is a leak until shown otherwise.
- No stored field may be a function of the plaintext. A content digest, a length-revealing preview, or a plaintext-derived search key lets the provider confirm a guessed memory and is therefore non-conforming even though it is not cleartext.
- Decryption with the wrong key fails loudly. Returning a different string, an empty string, or partially recovered bytes is a failure, because a caller cannot distinguish that from a memory that legitimately changed.
- Record identity is bound into the integrity tag. Reassigning the memory identifier, the subject identifier, or the key identifier without an authorized re-encryption must fail verification rather than decrypting under the new identity.
- Ciphertext modification is detected before any plaintext is returned. Integrity is verified first, then content is recovered.
- A key derivation salt may live with the provider. A passphrase, a derived key, or an escrow copy of either may not.
- Provider-held escrow is a separate mode and must be labeled as one. A deployment that can recover cleartext on request does not conform to user-key mode, whatever the storage layer encrypts.
- Cleartext outside the store is out of scope for this principle and not a pass. Plaintext held in logs, caches, prompts, or backups is measured by the surface catalog in MSP-03.

## Benchmark rule

A conforming provider encrypts a memory under a user-held key, then serializes its entire at-rest footprint. The plaintext and any hex encoding of it must be absent from that footprint, the field set must match the declared allowlist, and decryption must succeed with the user key. Decryption under any other key must raise. Reassigning the key identifier, memory identifier, or subject identifier must fail the integrity tag, and a provider that stores a digest of the plaintext alongside the record must fail conformance rather than pass on the strength of its cipher.

The reference oracle in `benchmark/encryption_at_rest.py` encodes this contract. It models the boundary between user-held and provider-held state, not cipher strength: the construction there is stdlib HMAC-SHA256 in counter mode with encrypt-then-MAC, chosen so the contract runs with no dependencies, and it is not a recommendation for production use. A provider passing this slice has shown where its key lives, not that its cipher is sound. `tests/test_encryption_at_rest.py` is the executable proof for this principle slice.

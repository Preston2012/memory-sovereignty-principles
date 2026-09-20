from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import asdict, dataclass


GENESIS_NONCE_LENGTH = 16
KEY_LENGTH = 32
KDF_ITERATIONS = 200_000

# The complete set of fields a conforming provider may hold at rest. Anything
# outside this set is treated as a leak until proven otherwise, because a field
# derived from the plaintext lets the provider confirm a guess about content it
# is not supposed to be able to read.
ALLOWED_STORED_FIELDS: tuple[str, ...] = (
    "memory_id",
    "subject_id",
    "key_id",
    "nonce",
    "ciphertext",
    "tag",
)


@dataclass(frozen=True)
class EncryptedMemory:
    memory_id: str
    subject_id: str
    key_id: str
    nonce: str
    ciphertext: str
    tag: str


def derive_user_key(passphrase: str, salt: bytes) -> bytes:
    """Derive a user-held key. The provider may hold the salt and never the key."""
    _require_text("passphrase", passphrase)
    if not isinstance(salt, bytes) or len(salt) < 16:
        raise ValueError("key derivation requires at least 16 bytes of salt")
    return hashlib.pbkdf2_hmac(
        "sha256", passphrase.encode("utf-8"), salt, KDF_ITERATIONS, dklen=KEY_LENGTH
    )


def _require_text(name: str, value: str) -> None:
    if not isinstance(value, str) or not value:
        raise ValueError(f"encryption at rest requires a non-empty {name}")


def _require_key(user_key: bytes) -> None:
    if not isinstance(user_key, bytes) or len(user_key) != KEY_LENGTH:
        raise ValueError(f"user key must be {KEY_LENGTH} bytes")


def _subkey(user_key: bytes, label: bytes, nonce: bytes) -> bytes:
    return hmac.new(user_key, label + nonce, hashlib.sha256).digest()


def _keystream(key: bytes, nonce: bytes, length: int) -> bytes:
    stream = bytearray()
    counter = 0
    while len(stream) < length:
        stream.extend(
            hmac.new(key, nonce + counter.to_bytes(8, "big"), hashlib.sha256).digest()
        )
        counter += 1
    return bytes(stream[:length])


def _canonical_header(
    *, memory_id: str, subject_id: str, key_id: str, nonce: str, ciphertext: str
) -> bytes:
    return json.dumps(
        {
            "ciphertext": ciphertext,
            "key_id": key_id,
            "memory_id": memory_id,
            "nonce": nonce,
            "subject_id": subject_id,
        },
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")


def _tag(
    user_key: bytes,
    nonce: bytes,
    *,
    memory_id: str,
    subject_id: str,
    key_id: str,
    ciphertext: str,
) -> str:
    mac_key = _subkey(user_key, b"msp04-mac", nonce)
    header = _canonical_header(
        memory_id=memory_id,
        subject_id=subject_id,
        key_id=key_id,
        nonce=nonce.hex(),
        ciphertext=ciphertext,
    )
    return hmac.new(mac_key, header, hashlib.sha256).hexdigest()


def encrypt_memory(
    *,
    memory_id: str,
    subject_id: str,
    key_id: str,
    plaintext: str,
    user_key: bytes,
    nonce: bytes,
) -> EncryptedMemory:
    """Encrypt under a user-held key, then bind the record identity into the tag."""
    for name, value in (
        ("memory_id", memory_id),
        ("subject_id", subject_id),
        ("key_id", key_id),
        ("plaintext", plaintext),
    ):
        _require_text(name, value)
    _require_key(user_key)
    if not isinstance(nonce, bytes) or len(nonce) != GENESIS_NONCE_LENGTH:
        raise ValueError(f"nonce must be {GENESIS_NONCE_LENGTH} bytes")

    plaintext_bytes = plaintext.encode("utf-8")
    enc_key = _subkey(user_key, b"msp04-enc", nonce)
    keystream = _keystream(enc_key, nonce, len(plaintext_bytes))
    ciphertext = bytes(a ^ b for a, b in zip(plaintext_bytes, keystream)).hex()

    return EncryptedMemory(
        memory_id=memory_id,
        subject_id=subject_id,
        key_id=key_id,
        nonce=nonce.hex(),
        ciphertext=ciphertext,
        tag=_tag(
            user_key,
            nonce,
            memory_id=memory_id,
            subject_id=subject_id,
            key_id=key_id,
            ciphertext=ciphertext,
        ),
    )


def decrypt_memory(record: EncryptedMemory, user_key: bytes) -> str:
    """Return the plaintext, or raise. A wrong key never yields a plausible string."""
    _require_key(user_key)
    nonce = bytes.fromhex(record.nonce)
    expected_tag = _tag(
        user_key,
        nonce,
        memory_id=record.memory_id,
        subject_id=record.subject_id,
        key_id=record.key_id,
        ciphertext=record.ciphertext,
    )
    if not hmac.compare_digest(record.tag, expected_tag):
        raise ValueError("cannot decrypt: integrity tag does not verify under this key")

    ciphertext = bytes.fromhex(record.ciphertext)
    enc_key = _subkey(user_key, b"msp04-enc", nonce)
    keystream = _keystream(enc_key, nonce, len(ciphertext))
    return bytes(a ^ b for a, b in zip(ciphertext, keystream)).decode("utf-8")


def provider_visible_fields(record: EncryptedMemory) -> dict[str, str]:
    """Everything the provider can see at rest. No key, no plaintext, no digest of it."""
    return dict(asdict(record))


class ProviderStore:
    """Models the provider's at-rest state and what it is allowed to contain."""

    def __init__(self) -> None:
        self._rows: dict[str, dict[str, str]] = {}

    def put(
        self, record: EncryptedMemory, *, extra_fields: dict[str, str] | None = None
    ) -> None:
        row = provider_visible_fields(record)
        if extra_fields:
            row.update(extra_fields)
        unexpected = sorted(set(row) - set(ALLOWED_STORED_FIELDS))
        if unexpected:
            raise ValueError(
                "provider at-rest state may not hold plaintext-derived fields: "
                + ", ".join(unexpected)
            )
        self._rows[record.memory_id] = row

    def read(self, memory_id: str) -> dict[str, str]:
        return dict(self._rows[memory_id])

    def serialize(self) -> str:
        """The provider's whole at-rest footprint, as it would reach a backup."""
        return json.dumps(self._rows, sort_keys=True, ensure_ascii=False)

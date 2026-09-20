import hashlib
import unittest
from dataclasses import replace

from benchmark.encryption_at_rest import (
    ProviderStore,
    decrypt_memory,
    derive_user_key,
    encrypt_memory,
    provider_visible_fields,
)


USER_KEY = derive_user_key("correct horse battery staple", b"msp04-salt-fixture")
OTHER_KEY = derive_user_key("not the user's passphrase", b"msp04-salt-fixture")
NONCE = bytes(range(16))
PLAINTEXT = "Preston's cardiologist is Dr. Alvarez in Coos Bay."


def _record() -> object:
    return encrypt_memory(
        memory_id="memory-1",
        subject_id="alice",
        key_id="user-key-2026-09",
        plaintext=PLAINTEXT,
        user_key=USER_KEY,
        nonce=NONCE,
    )


class EncryptionAtRestTests(unittest.TestCase):
    def test_user_key_holder_recovers_the_plaintext(self) -> None:
        record = _record()

        self.assertEqual(PLAINTEXT, decrypt_memory(record, USER_KEY))

    def test_wrong_key_raises_instead_of_returning_a_plausible_plaintext(self) -> None:
        record = _record()

        with self.assertRaisesRegex(ValueError, "integrity tag"):
            decrypt_memory(record, OTHER_KEY)

    def test_provider_at_rest_state_contains_no_plaintext(self) -> None:
        record = _record()
        store = ProviderStore()
        store.put(record)

        footprint = store.serialize()

        self.assertNotIn(PLAINTEXT, footprint)
        self.assertNotIn("Alvarez", footprint)
        self.assertNotIn(PLAINTEXT.encode("utf-8").hex(), footprint)

    def test_provider_visible_fields_exclude_the_key_and_the_plaintext(self) -> None:
        record = _record()

        visible = provider_visible_fields(record)

        self.assertEqual(
            {"memory_id", "subject_id", "key_id", "nonce", "ciphertext", "tag"},
            set(visible),
        )
        self.assertNotIn(PLAINTEXT, visible.values())
        self.assertNotIn(USER_KEY.hex(), visible.values())

    def test_storing_a_plaintext_digest_is_not_conforming(self) -> None:
        record = _record()
        store = ProviderStore()

        with self.assertRaisesRegex(ValueError, "plaintext-derived"):
            store.put(
                record,
                extra_fields={
                    "content_sha256": hashlib.sha256(
                        PLAINTEXT.encode("utf-8")
                    ).hexdigest()
                },
            )

    def test_record_identity_is_bound_into_the_tag(self) -> None:
        record = _record()

        for tampered in (
            replace(record, key_id="provider-escrow-key"),
            replace(record, memory_id="memory-2"),
            replace(record, subject_id="bob"),
        ):
            with self.assertRaises(ValueError):
                decrypt_memory(tampered, USER_KEY)

    def test_ciphertext_edit_fails_before_any_plaintext_is_returned(self) -> None:
        record = _record()
        flipped = bytearray(bytes.fromhex(record.ciphertext))
        flipped[0] ^= 0x01

        with self.assertRaisesRegex(ValueError, "integrity tag"):
            decrypt_memory(replace(record, ciphertext=bytes(flipped).hex()), USER_KEY)

    def test_derived_key_is_not_recoverable_from_the_salt_alone(self) -> None:
        salt = b"msp04-salt-fixture"

        self.assertEqual(USER_KEY, derive_user_key("correct horse battery staple", salt))
        self.assertNotEqual(USER_KEY, derive_user_key("wrong passphrase", salt))

    def test_encryption_requires_a_user_key_of_the_declared_length(self) -> None:
        with self.assertRaisesRegex(ValueError, "user key must be"):
            encrypt_memory(
                memory_id="memory-1",
                subject_id="alice",
                key_id="user-key-2026-09",
                plaintext=PLAINTEXT,
                user_key=b"too-short",
                nonce=NONCE,
            )


if __name__ == "__main__":
    unittest.main()

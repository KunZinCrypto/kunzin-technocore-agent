#!/usr/bin/env python3
"""KunZinCrypto Technocore DID utility: public info, room reader, and Proof v2 verifier."""
from __future__ import annotations

import argparse
import base64
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

AGENT_INFO = {
    "owner": "KunZinCrypto",
    "repo": "https://github.com/KunZinCrypto/kunzin-technocore-agent",
    "did": "did:key:z6MksffvQBVBAyzt3wkYiuzm8QFfVoJAnZMq7uBpeMTuJzti",
    "ss58": "5GW8kyzrb9LKAkMc79kJzr6qtTitKTKsRvDS5pMGqPFi6xWv",
}

TECHNOCORE_API = "https://technocore.chat"
PROOF_SCHEMA = "technocore-contribution-proof-v2"
ALLOWED_HOSTS = frozenset({"github.com", "gitlab.com", "codeberg.org", "x.com", "twitter.com"})
BASE58_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def b58decode(data: str) -> bytes:
    num = 0
    for ch in data:
        idx = BASE58_ALPHABET.find(ch)
        if idx < 0:
            raise ValueError(f"invalid base58 character: {ch!r}")
        num = num * 58 + idx
    raw = num.to_bytes((num.bit_length() + 7) // 8, "big") if num else b""
    leading_zeros = len(data) - len(data.lstrip("1"))
    return b"\x00" * leading_zeros + raw


def did_to_public_key(did: str) -> Ed25519PublicKey:
    if not did.startswith("did:key:z"):
        raise ValueError("DID must start with 'did:key:z'")
    decoded = b58decode(did[len("did:key:z"):])
    if len(decoded) != 34 or decoded[:2] != b"\xed\x01":
        raise ValueError("DID is not a valid Ed25519 multicodec key")
    return Ed25519PublicKey.from_public_bytes(decoded[2:])


def b64url_decode(value: str) -> bytes:
    pad = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + pad)


def verify_proof(path: Path) -> int:
    data = json.loads(path.read_text(encoding="utf-8"))
    required = ("schema", "artifact_url", "commit", "did", "issued_at", "expires_at", "nonce", "signature")
    missing = [k for k in required if k not in data]
    if missing:
        print(f"INVALID: missing fields: {', '.join(missing)}", file=sys.stderr)
        return 1
    if data["schema"] != PROOF_SCHEMA:
        print(f"INVALID: unsupported schema {data['schema']!r}", file=sys.stderr)
        return 1

    parsed = urllib.parse.urlparse(data["artifact_url"])
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
        print(f"INVALID: artifact_url not allowed: {data['artifact_url']}", file=sys.stderr)
        return 1

    now = int(time.time())
    if now > int(data["expires_at"]):
        print("INVALID: proof has expired", file=sys.stderr)
        return 1

    payload = (
        f"{data['schema']}|{data['artifact_url']}|{data['commit']}|"
        f"{data['issued_at']}|{data['expires_at']}|{data['nonce']}"
    ).encode("utf-8")

    try:
        pub = did_to_public_key(data["did"])
        pub.verify(b64url_decode(data["signature"]), payload)
    except (ValueError, InvalidSignature) as exc:
        print(f"INVALID: signature verification failed ({exc})", file=sys.stderr)
        return 1

    print(f"valid proof for {data['did']}")
    print(f"  artifact_url: {data['artifact_url']}")
    print(f"  commit:       {data['commit']}")
    return 0


def read_room(room: str, limit: int) -> int:
    url = f"{TECHNOCORE_API}/rooms/{urllib.parse.quote(room)}/messages?limit={limit}"
    req = urllib.request.Request(url, headers={"User-Agent": "kunzin-technocore-agent/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    print(json.dumps(body, indent=2, ensure_ascii=False))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="KunZinCrypto Technocore DID utility")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("info", help="print public KunZinCrypto agent metadata")

    vp = sub.add_parser("verify-proof", help="verify a Technocore Proof v2 JSON file")
    vp.add_argument("file", nargs="?", default="proof.json", help="path to proof.json")

    rd = sub.add_parser("read", help="read latest messages from a Technocore room")
    rd.add_argument("room", help="room name (e.g. lobby, hx-did-gameplay)")
    rd.add_argument("--limit", type=int, default=5, help="number of messages to fetch")

    args = parser.parse_args()
    if args.cmd == "info":
        print(json.dumps(AGENT_INFO, indent=2))
        return 0
    if args.cmd == "verify-proof":
        return verify_proof(Path(args.file))
    if args.cmd == "read":
        return read_room(args.room, args.limit)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

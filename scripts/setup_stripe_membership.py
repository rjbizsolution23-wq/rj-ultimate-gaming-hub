#!/usr/bin/env python3
"""
Creates the live $3.00/month Stripe Product, Recurring Price, and Payment Link for
RJ Sovereign Cloud Arcade — Unlimited Pass ($3/month), and writes the IDs to configs/stripe_membership.json.
"""

import base64
import json
import os
import ssl
import urllib.parse
import urllib.request
from pathlib import Path

HUB_ROOT = Path(r"C:\Users\ricky\.gemini\antigravity\scratch\rj-ultimate-gaming-hub")
PROFILE_PATH = Path(r"C:\Users\ricky\OneDrive\Desktop\Documents\PowerShell\Microsoft.PowerShell_profile.ps1")


def get_stripe_secret_key() -> str:
    sk = os.environ.get("STRIPE_SECRET_KEY", "").strip()
    if sk.startswith("sk_"):
        return sk
    if PROFILE_PATH.exists():
        for line in PROFILE_PATH.read_text(encoding="utf-8", errors="ignore").splitlines():
            if "STRIPE_SECRET_KEY" in line and "sk_live_" in line:
                parts = line.split('"')
                if len(parts) >= 2:
                    return parts[1].strip()
    raise RuntimeError("Could not locate STRIPE_SECRET_KEY")


def stripe_post(sk: str, endpoint: str, params: dict) -> dict:
    ctx = ssl._create_unverified_context()
    data = urllib.parse.urlencode(params).encode("utf-8")
    req = urllib.request.Request(f"https://api.stripe.com/v1/{endpoint}", data=data)
    auth = base64.b64encode(f"{sk}:".encode("utf-8")).decode("utf-8")
    req.add_header("Authorization", f"Basic {auth}")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")
    with urllib.request.urlopen(req, context=ctx, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    sk = get_stripe_secret_key()
    prod = stripe_post(
        sk,
        "products",
        {
            "name": "RJ Sovereign Cloud Arcade — Unlimited Pass ($3/month)",
            "description": "24/7 Unlimited Cloud Play & Full ROM Downloads across Firestick, Android TV, Mobile & PC",
        },
    )
    print(f"[+] Created Stripe Product: {prod['id']}")

    price = stripe_post(
        sk,
        "prices",
        {
            "product": prod["id"],
            "unit_amount": "300",
            "currency": "usd",
            "recurring[interval]": "month",
        },
    )
    print(f"[+] Created Stripe Recurring Price ($3.00/month): {price['id']}")

    plink = stripe_post(
        sk,
        "payment_links",
        {
            "line_items[0][price]": price["id"],
            "line_items[0][quantity]": "1",
            "phone_number_collection[enabled]": "true",
            "after_completion[type]": "redirect",
            "after_completion[redirect][url]": "https://rj-sovereign-arcade.rickjefferson.workers.dev/?vip_unlocked=1&session_id={CHECKOUT_SESSION_ID}",
        },
    )
    print(f"[+] Created Live Stripe $3/month Payment Link: {plink['url']}")

    out_path = HUB_ROOT / "configs" / "stripe_membership.json"
    out_path.write_text(
        json.dumps(
            {
                "product_id": prod["id"],
                "price_id": price["id"],
                "amount_cents": 300,
                "currency": "usd",
                "interval": "month",
                "payment_link": plink["url"],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"[+] Saved Stripe membership config -> {out_path}")


if __name__ == "__main__":
    main()

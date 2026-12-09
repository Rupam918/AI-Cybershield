"""
Rule-based *linguistic indicator* detector.

IMPORTANT (honesty note): this module is NOT the classifier. The phishing probability
comes from the trained scikit-learn model. These regex rules are an explainability aid:
they name the social-engineering tactics present in a message (urgency, credential
requests, OTP requests, …) and supply phrase highlights for the UI.
"""
from __future__ import annotations

import re

CATEGORIES: dict[str, dict] = {
    "urgency": {
        "label": "Urgency / pressure", "severity": "medium",
        "why": "Scammers rush victims so they act before thinking or verifying.",
        "patterns": [
            r"\burgent(?:ly)?\b", r"\bimmediately\b", r"\bwithin\s+\d+\s*(?:hours?|hrs?|minutes?|mins?)\b",
            r"\bact now\b", r"\blast (?:chance|warning|notice)\b", r"\bexpires?\s+(?:today|soon|tonight)\b",
            r"\bfinal (?:notice|warning|reminder)\b", r"\bas soon as possible\b", r"\bbefore it'?s too late\b",
            r"\btoday only\b", r"\b24\s*hours?\b", r"\bwill be (?:blocked|suspended|disabled|deactivated|closed|disconnected|terminated)\b",
        ],
    },
    "credential_request": {
        "label": "Credential / account-verification request", "severity": "high",
        "why": "Legitimate organisations do not ask you to verify passwords or identity through links in messages.",
        "patterns": [
            r"\bverify (?:your )?(?:account|identity|details|password|information|email)\b",
            r"\bconfirm (?:your )?(?:password|login|credentials|identity|account|details)\b",
            r"\bupdate (?:your )?(?:password|kyc|bank|card|payment|billing|details|information)\b",
            r"\blog ?in (?:here )?to (?:verify|confirm|restore|unlock|secure)\b",
            r"\benter your (?:password|pin|card|cvv|credentials|details)\b",
            r"\bre-?activate (?:your )?account\b", r"\bkyc\b", r"\bpassword (?:has )?expire[sd]?\b",
            r"\bsign ?in to (?:view|verify|confirm|restore)\b",
        ],
    },
    "otp_request": {
        "label": "OTP / PIN / CVV request", "severity": "high",
        "why": "Anyone asking you to share an OTP, PIN or CVV is trying to take over your account or money.",
        "patterns": [
            r"(?<!not\s)(?<!never\s)\b(?:share|send|forward|tell|give|reply with|provide|read out)\b[^.\n]{0,30}\b(?:otp|pin|cvv|password|verification code|one[- ]time password)\b",
            r"\b(?:otp|pin|cvv)\b[^.\n]{0,25}\b(?:to us|to our agent|to the agent|back to me|by mistake)\b",
        ],
    },
    "financial_request": {
        "label": "Money / payment request", "severity": "high",
        "why": "Unexpected requests for fees, transfers or gift cards are typical of advance-fee and payment fraud.",
        "patterns": [
            r"\b(?:send|transfer|pay|deposit|remit)\b[^.\n]{0,25}\b(?:money|rs\.?|inr|usd|fee|fees|charges|amount|payment)\b",
            r"\b(?:processing|customs|registration|clearance|delivery|advance) (?:fee|charges?)\b",
            r"\bgift cards?\b", r"\bwire transfer\b", r"\b(?:bitcoin|crypto(?:currency)?|usdt)\b",
            r"\bupi (?:pin|collect|request)\b", r"\baccept (?:the )?(?:collect|payment) request\b",
            r"\bscan (?:this|the) qr\b", r"\bbank (?:details|account number|account details)\b",
            r"\bpayment (?:failed|overdue|declined|pending)\b", r"\bpre-?approved loan\b",
        ],
    },
    "reward_lure": {
        "label": "Fake reward / prize lure", "severity": "medium",
        "why": "'Too good to be true' offers are used to hook victims into clicking or paying.",
        "patterns": [
            r"\byou(?:'ve| have)? (?:won|been selected|been chosen)\b", r"\bcongratulations\b", r"\blucky draw\b",
            r"\bfree (?:gift|iphone|recharge|data|laptop|trip|voucher)\b", r"\bclaim (?:your )?(?:prize|reward|gift|cashback|bonus|refund)\b",
            r"\blottery\b", r"\binheritance\b", r"\bcashback\b", r"\bguaranteed (?:income|returns?|profit)\b",
            r"\bearn\b[^.\n]{0,20}\b(?:daily|per day|weekly)\b", r"\bwork from home\b", r"\b(?:tax )?refund\b[^.\n]{0,30}\b(?:approved|pending|ready)\b",
        ],
    },
    "impersonation": {
        "label": "Impersonation / generic greeting", "severity": "medium",
        "why": "Attackers pose as banks, officials or executives and use generic greetings because they mass-send messages.",
        "patterns": [
            r"\bdear (?:valued )?(?:customer|user|member|account holder|client|sir/?madam|friend)\b",
            r"\b(?:bank|security|support|customer care|helpdesk|it|income tax|customs|account services)\s+(?:team|department|officer|alert|notice)\b",
            r"\bthis is (?:your )?(?:ceo|manager|boss|director|principal)\b", r"\bofficial (?:notice|communication|notification)\b",
            r"\b(?:rbi|cbi|police|court|income tax department|it department)\b", r"\bhi (?:mom|mum|dad)\b[^.\n]{0,30}\bnew number\b",
            r"\bsent from my iphone\b",
        ],
    },
    "threat": {
        "label": "Threats / consequences", "severity": "high",
        "why": "Fear is used to override judgement – real institutions give formal notice through official channels.",
        "patterns": [
            r"\blegal action\b", r"\baccount (?:will be |has been )?(?:blocked|suspended|closed|locked|frozen|limited)\b",
            r"\barrest(?:ed)?\b", r"\bpenalty\b", r"\bcase (?:has been )?(?:filed|registered)\b",
            r"\bpermanently (?:deleted|blocked|closed|disabled)\b", r"\bdisconnect(?:ed|ion)\b", r"\bfail(?:ure)? to (?:act|respond|comply)\b",
        ],
    },
    "attachment_lure": {
        "label": "Attachment / document lure", "severity": "medium",
        "why": "Unexpected attachments and 'shared document' links commonly deliver malware or credential-harvesting pages.",
        "patterns": [
            r"\bsee (?:the )?attached\b", r"\bopen the attachment\b", r"\bdownload (?:the )?(?:secure )?(?:invoice|document|file|statement)\b",
            r"\benable (?:macros|content|editing)\b", r"\bview (?:the )?(?:shared )?(?:document|invoice|file)\b", r"\bshared (?:a )?(?:document|file) with you\b",
        ],
    },
    "secrecy": {
        "label": "Secrecy request", "severity": "medium",
        "why": "Asking you to keep things secret prevents you from getting a second opinion.",
        "patterns": [r"\bkeep (?:this )?(?:confidential|secret|private)\b", r"\bdo not (?:tell|inform|share this with) (?:anyone|anybody)\b", r"\bdon'?t tell anyone\b"],
    },
}
_COMPILED = {k: [re.compile(p, re.I) for p in v["patterns"]] for k, v in CATEGORIES.items()}


def find_rule_flags(text: str) -> tuple[list[dict], list[dict]]:
    """Return (flags, spans). flags: one entry per category present; spans: individual matches."""
    flags, spans = [], []
    for cat, regs in _COMPILED.items():
        matches = []
        for rg in regs:
            for m in rg.finditer(text):
                matches.append({"start": m.start(), "end": m.end(), "text": text[m.start():m.end()], "category": cat})
        if matches:
            uniq = sorted({m["text"].lower() for m in matches})[:6]
            flags.append({
                "category": cat, "label": CATEGORIES[cat]["label"], "severity": CATEGORIES[cat]["severity"],
                "why": CATEGORIES[cat]["why"], "matches": uniq, "count": len(matches),
            })
            spans.extend(matches)
    order = {"high": 0, "medium": 1, "low": 2}
    flags.sort(key=lambda f: (order[f["severity"]], -f["count"]))
    return flags, spans


def merge_spans(spans: list[dict]) -> list[dict]:
    """Remove overlaps (keep earlier / longer span) so the UI can render marks safely."""
    spans = sorted(spans, key=lambda s: (s["start"], s.get("source") != "rules", -(s["end"] - s["start"])))
    out: list[dict] = []
    for s in spans:
        if out and s["start"] < out[-1]["end"]:
            continue
        out.append(s)
    return out

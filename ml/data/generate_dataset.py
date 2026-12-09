"""
SYNTHETIC DEMO DATASET GENERATOR  (not real-world data!)

Real phishing corpora (PhishTank, OpenPhish, UCI SMS Spam, Nazario / Enron e-mail sets …)
cannot be redistributed with this repo, so this script builds a *clearly labelled synthetic*
dataset from templates. Models trained on it are DEMO models: they demonstrate the full
ML pipeline and explainability but are NOT production-grade.  To train on real data, see
`python -m ml.train --help`.

Usage:  python -m ml.data.generate_dataset
Output: ml/data/urls.csv, ml/data/sms.csv, ml/data/emails.csv   (columns: text,label,source)
        label: 1 = phishing/scam, 0 = legitimate
"""
from __future__ import annotations

import csv
import random
import string
from pathlib import Path

from ml.url_features import BRANDS, SUSPICIOUS_TLDS

HERE = Path(__file__).parent
SYL = ["ka", "lo", "mi", "ra", "ten", "bo", "sun", "vi", "dex", "nor", "cal", "pri", "zen", "ora", "tek",
       "net", "fin", "gro", "lum", "max", "opt", "pla", "sol", "tri", "uni", "vec", "wel", "yar", "bri", "cor",
       "han", "jor", "kel", "mon", "pan", "qui", "rev", "sal", "tor", "val"]
WORDS = ["garden", "report", "summer", "coffee", "python", "travel", "music", "design", "market", "health",
         "school", "river", "mountain", "science", "recipe", "budget", "fitness", "camera", "laptop", "history",
         "project", "energy", "weather", "finance", "startup", "library", "career", "festival", "cricket", "movie"]
NAMES = ["Rahul", "Priya", "Amit", "Sneha", "Karan", "Anjali", "Vikram", "Neha", "John", "Maria", "David", "Sara", "Arjun", "Meera"]
GOOD_TLDS = ["com", "com", "com", "org", "net", "in", "co.in", "edu", "io", "co", "info", "ac.in", "gov.in", "co.uk", "dev", "app"]
LEGIT_DOMAINS = [
    "google.com", "wikipedia.org", "github.com", "stackoverflow.com", "amazon.in", "amazon.com", "flipkart.com",
    "irctc.co.in", "sbi.co.in", "hdfcbank.com", "icicibank.com", "paytm.com", "microsoft.com", "apple.com",
    "python.org", "mozilla.org", "bbc.co.uk", "nytimes.com", "linkedin.com", "youtube.com", "reddit.com",
    "medium.com", "coursera.org", "nptel.ac.in", "iitb.ac.in", "mit.edu", "stanford.edu", "nasa.gov",
    "india.gov.in", "incometax.gov.in", "uidai.gov.in", "paypal.com", "netflix.com", "dropbox.com", "zoom.us",
    "slack.com", "cloudflare.com", "npmjs.com", "kaggle.com", "ibm.com", "facebook.com", "instagram.com",
    "whatsapp.com", "twitter.com", "spotify.com", "adobe.com", "oracle.com", "intel.com", "bing.com",
    "ebay.com", "fedex.com", "dhl.com", "axisbank.com", "phonepe.com", "w3schools.com", "geeksforgeeks.org",
    "hackerrank.com", "leetcode.com", "owasp.org", "cert-in.org.in", "cybercrime.gov.in", "who.int", "un.org",
]
FREE_HOSTS = [".github.io", ".netlify.app", ".vercel.app", ".web.app", ".blogspot.com", ".wordpress.com", ".herokuapp.com", ".pages.dev"]
BAD_TLDS = sorted(SUSPICIOUS_TLDS)
PHISH_KW = ["login", "signin", "verify", "secure", "update", "account", "confirm", "webscr", "auth", "banking",
            "kyc", "wallet", "password-reset", "validate", "recovery", "billing", "support", "unlock", "alert"]
BRAND_LIST = list(BRANDS.keys())


def rword():
    return random.choice(WORDS)


def rname():
    return "".join(random.choices(SYL, k=random.randint(2, 3)))


def rtoken(n):
    return "".join(random.choices(string.ascii_letters + string.digits, k=n))


def rhex(n):
    return "".join(random.choices("0123456789abcdef", k=n))


def rip():
    return ".".join(str(random.randint(1, 254)) for _ in range(4))


# ----------------------------------------------------------------------------- URLs
def legit_url() -> str:
    r = random.random()
    if r < 0.42:
        dom = random.choice(LEGIT_DOMAINS)
        free = False
    elif r < 0.84:
        dom = rname() + random.choice(["", "", "-" + rword(), str(random.randint(1, 99))]) + "." + random.choice(GOOD_TLDS)
        free = False
    else:
        dom = random.choice(["my-" + rword(), rword() + "-" + rword(), rname()]) + random.choice(FREE_HOSTS)
        free = True
    sub = "" if free else random.choice(["", "www.", "www.", "www.", "mail.", "docs.", "support.", "accounts.",
                                          "login.", "secure.", "m.", "blog.", "help.", "shop.", "news."])
    brand = random.choice(BRAND_LIST)
    paths = [
        "", "/", "/", "/login", "/signin", "/account/security", "/about", f"/products/{rword()}-{random.randint(1, 999)}",
        f"/wiki/{rword().title()}", f"/wiki/{brand.title()}", f"/news/{brand}-announces-{rword()}", f"/search?q={rword()}",
        f"/search?q={rword()}+{rword()}&page={random.randint(1, 9)}", f"/docs/{rword()}/{rword()}",
        f"/blog/{random.randint(2018, 2026)}/{random.randint(1, 12):02d}/{rword()}-{rword()}",
        f"/watch?v={rtoken(11)}", f"/courses/{rword()}", f"/p/{rtoken(8)}", f"/verify-email?token={rhex(16)}",
        f"/downloads/{rword()}-guide.pdf", f"/downloads/{rword()}-setup.zip", f"/category/{rword()}/{rword()}/{rword()}",
        f"/en/help/articles/{random.randint(100000, 999999)}", "/index.html", f"/user/{random.choice(NAMES).lower()}",
        f"/questions/{random.randint(1000000, 99999999)}/" + "-".join(random.choices(WORDS, k=random.randint(4, 9))),
        f"/articles/{random.randint(2015, 2026)}/" + "-".join(random.choices(WORDS, k=random.randint(3, 8))) + f"-{random.randint(1000, 99999)}",
        f"/redirect?url=https%3A%2F%2F{random.choice(LEGIT_DOMAINS)}%2F",
    ]
    scheme = "https" if random.random() < 0.9 else "http"
    port = random.choice(["", "", "", "", "", ":8080"]) if scheme == "http" and random.random() < 0.3 else ""
    return f"{scheme}://{sub}{dom}{port}{random.choice(paths)}"


def typo(brand: str) -> str:
    leet = {"o": "0", "l": "1", "i": "1", "e": "3", "a": "4", "s": "5"}
    choice = random.random()
    chars = list(brand)
    if choice < 0.5:
        idx = [i for i, c in enumerate(chars) if c in leet]
        if idx:
            i = random.choice(idx)
            chars[i] = leet[chars[i]]
    elif choice < 0.7:
        i = random.randrange(len(chars))
        chars.insert(i, chars[i])
    elif choice < 0.85 and len(chars) > 4:
        del chars[random.randrange(1, len(chars) - 1)]
    else:
        s = "".join(chars).replace("m", "rn", 1)
        return s
    return "".join(chars)


def evil_tld() -> str:
    return random.choice(BAD_TLDS) if random.random() < 0.55 else random.choice(["com", "net", "info", "online", "site", "live", "co", "in", "org"])


def phish_path(brand=None) -> str:
    kw = random.choice(PHISH_KW)
    ext = random.choice(["", ".php", ".html", ".aspx", "/"])
    opts = [
        f"/{kw}{ext}", f"/{kw}/{random.choice(PHISH_KW)}{ext}", f"/{brand or rword()}/{kw}{ext}",
        f"/wp-includes/{kw}/index.php", f"/{kw}.php?id={rhex(12)}&session={rtoken(20)}",
        f"/secure/{kw}?cmd=_{kw}&dispatch={rhex(24)}", f"/{kw}?email=user%40mail.com&token={rtoken(32)}&redirect=http%3A%2F%2F{rname()}.{evil_tld()}",
        "", f"/{rtoken(random.randint(6, 12))}",
    ]
    return random.choice(opts)


def phish_url() -> str:
    kind = random.choices(
        ["brand_sub", "typo", "kw_domain", "ip", "at", "long", "puny", "short", "compromised", "freehost", "plain_brand_kw"],
        [14, 14, 14, 8, 5, 8, 3, 6, 12, 8, 8])[0]
    brand = random.choice(BRAND_LIST)
    scheme = "https" if random.random() < 0.55 else "http"
    kw = random.choice(PHISH_KW)
    if kind == "brand_sub":
        b = typo(brand) if random.random() < 0.3 else brand
        host = f"{b}.{random.choice(['com-', 'com.', '', 'secure.', 'login.'])}{kw}-{random.choice(PHISH_KW)}.{rname()}.{evil_tld()}"
        return f"{scheme}://{host}{phish_path(brand)}"
    if kind == "typo":
        host = typo(brand) + random.choice(["", "", f"-{kw}", f"-{rword()}"]) + "." + evil_tld()
        host = random.choice(["", "www.", "secure."]) + host
        return f"{scheme}://{host}{phish_path(brand)}"
    if kind == "kw_domain":
        parts = [random.choice(PHISH_KW) for _ in range(random.randint(2, 3))] + ([brand] if random.random() < 0.5 else [])
        random.shuffle(parts)
        return f"{scheme}://{'-'.join(parts)}.{evil_tld()}{phish_path(brand)}"
    if kind == "ip":
        port = random.choice(["", "", ":8080", ":8443", ":4433"])
        return f"http://{rip()}{port}{phish_path(brand)}"
    if kind == "at":
        return f"{scheme}://{random.choice(LEGIT_DOMAINS)}@{rname()}-{kw}.{evil_tld()}{phish_path(brand)}"
    if kind == "long":
        pad = "".join(f"/{rword()}{random.randint(1, 99)}" for _ in range(random.randint(3, 6)))
        return f"{scheme}://{rname()}{random.randint(10, 999)}.{evil_tld()}{pad}{phish_path(brand)}?ref={rhex(32)}&u={rtoken(24)}"
    if kind == "puny":
        return f"{scheme}://xn--{brand[:-1]}-{rtoken(3).lower()}.{random.choice(['com', 'net', 'xyz'])}{phish_path(brand)}"
    if kind == "short":
        return f"{random.choice(['https', 'http'])}://{random.choice(['bit.ly', 'tinyurl.com', 'cutt.ly', 'rb.gy', 't.ly', 'is.gd'])}/{rtoken(random.randint(5, 8))}"
    if kind == "compromised":
        dom = rname() + random.choice(["", "-" + rword()]) + "." + random.choice(GOOD_TLDS)
        return f"{scheme}://{dom}/wp-content/{random.choice(['uploads', 'plugins', 'themes'])}/{brand}/{kw}.php"
    if kind == "freehost":
        host = f"{brand}-{kw}" + random.choice([".weebly.com", ".000webhostapp.com", ".web.app", ".blogspot.com", ".glitch.me", ".netlify.app", ".pages.dev"])
        return f"https://{host}{random.choice(['', '/', '/' + kw])}"
    host = f"{brand}{random.choice(['-', ''])}{kw}.{evil_tld()}"
    return f"{scheme}://{host}{random.choice(['', '/', '/' + kw + '.html'])}"


# ----------------------------------------------------------------------------- SMS
BANKS = ["SBI", "HDFC Bank", "ICICI Bank", "Axis Bank", "Paytm", "PhonePe", "Kotak Bank", "PNB"]
BRAND_NAMES = ["Amazon", "Flipkart", "Jio", "Airtel", "Google Pay", "Netflix", "BigBasket", "Swiggy"]


def amt(lo=500, hi=99999):
    return f"{random.randint(lo, hi):,}"


def link_bad():
    return phish_url() if random.random() < 0.9 else f"bit.ly/{rtoken(6)}"


def link_good():
    return random.choice(["https://www.amazon.in/gp/css/order-history", "https://www.flipkart.com/account/orders",
                          "https://www.irctc.co.in/nget/train-search", "https://www.sbi.co.in", "https://myaccount.google.com",
                          "https://www.jio.com/selfcare", "https://www.airtel.in/myplan", "https://www.swiggy.com/orders"])


def fill(t: str) -> str:
    return (t.replace("{bank}", random.choice(BANKS)).replace("{brand}", random.choice(BRAND_NAMES))
            .replace("{amt}", amt()).replace("{small}", amt(20, 150)).replace("{big}", amt(100000, 9999999))
            .replace("{name}", random.choice(NAMES)).replace("{n4}", f"{random.randint(0, 9999):04d}")
            .replace("{n6}", f"{random.randint(100000, 999999)}").replace("{n10}", f"9{random.randint(100000000, 999999999)}")
            .replace("{n}", str(random.randint(10000, 99999))).replace("{day}", random.choice(["Monday", "Tuesday", "Friday", "tomorrow", "today"]))
            .replace("{time}", random.choice(["9:30 PM", "6 PM", "tonight", "11:59 PM"])))


SMS_SCAM = [
    "Dear customer, your {bank} account will be blocked today. Update your KYC immediately: {L}",
    "URGENT: {bank} KYC expired. Your account will be suspended within 24 hours. Click {L} to verify",
    "Congratulations! You have won Rs {big} in the {brand} lucky draw. Claim your prize now: {L}",
    "You've been selected for a FREE iPhone 15 from {brand}. Claim here {L} before it expires!!!",
    "Your {bank} reward points worth Rs {amt} expire today. Redeem now at {L}",
    "Dear user, a login attempt on your {bank} account was detected. Share the OTP sent to you with our agent to cancel it.",
    "I sent an OTP to your number by mistake. Please send it back to me, it is urgent.",
    "Income Tax refund of Rs {amt} approved. Submit your bank details to receive it: {L}",
    "Your parcel is held at customs. Pay Rs {small} clearance fee to release: {L}",
    "India Post: delivery failed, address incomplete. Update your address and pay Rs {small} fee {L}",
    "Earn Rs {amt} daily from home! Just like and share videos. WhatsApp {n10} to join now",
    "Part time job offer: earn Rs {amt} per day, no experience needed. Message {n10} on WhatsApp",
    "Accept the collect request on your UPI app to receive Rs {amt} refund. Enter your UPI PIN to confirm.",
    "Your electricity will be disconnected tonight at {time}. Call officer on {n10} immediately and pay pending bill",
    "Hi mom this is my new number, my phone broke. Please send money urgently to this account, I will explain later",
    "Pre-approved loan of Rs {big} for you! No documents needed. Apply now {L}",
    "{bank}: Your debit card is blocked. To reactivate enter card number, CVV and OTP at {L}",
    "Dear customer your SIM will be deactivated in 2 hours. Complete re-verification at {L}",
    "Your Netflix payment failed. Update billing information to avoid cancellation {L}",
    "Final notice: unpaid traffic challan Rs {small}. Pay immediately to avoid legal action {L}",
    "Congrats! Your number won the Rs {big} KBC lottery. Contact Mr Sharma {n10} and pay registration fee to claim.",
    "We noticed unusual activity. Confirm your identity and password here {L} or your account will be closed",
    "Hello, I'm calling from {bank} security team, please tell me the 6 digit code you just received to stop fraud",
    "Get guaranteed 300% returns on crypto investment. Limited slots. Join our group {L}",
    "Aadhaar update required today else your mobile number will be blocked. Click {L}",
    "Hey, is this you in this video?? {L}",
]
SMS_SCAM_SOFT = [  # calm-toned scams, harder to catch
    "Your {brand} order could not be delivered. Reschedule here: {L}",
    "Hi, we tried to reach you about your account. Please check {L}",
    "Your {bank} statement is ready. View it at {L}",
    "Document shared with you. Open: {L}",
    "Voucher of Rs {amt} added to your account. Activate: {L}",
]
SMS_LEGIT = [
    "Rs {amt} debited from A/c XX{n4} on 12-Nov via UPI. If not you, call 1800-1234 or visit your branch. -{bank}",
    "Rs {amt} credited to your A/c XX{n4}. Available balance Rs {amt}. -{bank}",
    "{n6} is your OTP for {brand} login. Valid for 10 minutes. Do not share this code with anyone.",
    "Your OTP for transaction of Rs {small} at {brand} is {n6}. Never share your OTP, {bank} will never ask for it.",
    "Your order #{n} has been shipped and will arrive {day}. Track here: {G}",
    "Your {brand} order #{n} is out for delivery today. Delivery partner: {name}.",
    "Hey, are we meeting at 6 today?",
    "Running late, will call you in 10 mins",
    "Happy birthday {name}! Have a great year ahead!",
    "Mom, I'll reach home by 8. Don't wait for dinner.",
    "Reminder: appointment with Dr {name} on {day} at 5 PM. Reply 1 to confirm.",
    "Your recharge of Rs {small} was successful. Validity 28 days. Thank you for choosing {brand}.",
    "Exam timetable has been released on the college portal. Check the notice board.",
    "Can you send me the notes from yesterday's lecture?",
    "Your cab is arriving in 3 minutes. Driver {name}, vehicle KA01 AB {n4}.",
    "Your monthly statement is available in the app. Log in to the official {bank} app to view it.",
    "Lunch at 1? The new place near office looks good.",
    "Your electricity bill of Rs {amt} is due on 15th. Pay via the official app or at the nearest centre.",
    "Thanks for shopping with us! Your invoice for order #{n} is attached to your account page {G}",
    "Your train ticket PNR {n10} is confirmed. Wish you a happy journey. -IRCTC",
    "Final reminder: library books due {day}. Please return to avoid late fee of Rs {small}.",
    "Meeting moved to {time}. Please confirm availability.",
    "Your {brand} subscription renews on 5th. Manage it anytime in your account settings: {G}",
    "Don't forget to bring your ID card tomorrow.",
    "Congratulations on your promotion {name}!! Treat us this weekend :)",
]


def sms_scam() -> str:
    pool = SMS_SCAM_SOFT if random.random() < 0.15 else SMS_SCAM
    return fill(random.choice(pool).replace("{L}", link_bad()))


def sms_legit() -> str:
    return fill(random.choice(SMS_LEGIT).replace("{G}", link_good()))


# ----------------------------------------------------------------------------- E-mails
ORGS = ["PayPal", "Amazon", "Microsoft", "Apple", "Google", "Netflix", "State Bank of India", "HDFC Bank",
        "ICICI Bank", "Paytm", "LinkedIn", "Dropbox", "DHL", "FedEx", "Income Tax Department", "Office 365", "Facebook", "Flipkart"]
PH_SUBJ = [
    "Action required: your {org} account has been suspended", "Urgent: verify your {org} account within 24 hours",
    "Your {org} password expires today", "Security alert: unusual sign-in attempt on your {org} account",
    "Invoice #{n} attached - payment overdue", "You have a new shared document", "Final notice: confirm your identity",
    "Payment failed - update your billing information", "Congratulations! You have been selected for a {org} reward",
    "Request", "Your package could not be delivered", "Tax refund notification", "Important: mailbox storage is full",
    "Verify your KYC to avoid account freeze", "{org} Support: unusual activity", "Re: payment confirmation",
]
PH_OPEN = ["Dear Customer,", "Dear valued user,", "Dear {org} member,", "Hello,", "Dear account holder,", "Attention,", "Dear {name},", "Hi {name},"]
PH_BODY = [
    "We detected unusual activity on your {org} account and have temporarily limited access.",
    "Your {org} account has been flagged for suspicious sign-ins from a new device in another country.",
    "Our records show that your password is about to expire.",
    "We were unable to process your last payment and your service may be interrupted.",
    "Your mailbox has exceeded its storage quota and incoming messages are being rejected.",
    "A payment of Rs {amt} is pending on your account and requires your confirmation.",
    "You are eligible for a refund of Rs {amt} from the tax department.",
    "As part of our new security policy you must re-verify your identity and banking details.",
    "I need you to handle a confidential task for me right now. I am in a meeting and cannot take calls.",
    "Please find the attached invoice for the services rendered. Kindly process the payment.",
    "I have shared a document with you that contains the updated salary structure for this year.",
    "We attempted to deliver your parcel but the address was incomplete. A small redelivery fee is required.",
    "You have been selected as the winner of our annual customer loyalty draw worth Rs {big}.",
]
PH_CTA = [
    "Click the link below to verify your account: {L}", "Log in here to restore access: {L}",
    "To avoid suspension, confirm your password at {L}", "Open the attachment and enable content to view the invoice.",
    "Download the secure document here: {L}", "Reply with your bank account details and the OTP you receive to claim the funds.",
    "Kindly purchase gift cards worth Rs {amt} and send me the codes. Keep this confidential.",
    "Update your payment method now: {L}", "Review the document: {L}", "Sign in to view the message: {L}",
]
PH_THREAT = [
    "Failure to act within 24 hours will result in permanent account closure.",
    "Your account will be blocked immediately if you ignore this message.", "This is your final warning.",
    "Legal action may be taken if payment is not made today.", "", "", "",
]
PH_SIGN = ["Regards,\n{org} Security Team", "Thank you,\nCustomer Support Team", "Sincerely,\n{org} Account Services",
           "{name}\nSent from my iPhone", "{org} Team", "Best,\nIT Helpdesk"]

LG_SUBJ = [
    "Meeting notes from Monday's project sync", "Your order #{n} has shipped", "Weekly newsletter: top {w} stories",
    "Receipt for your payment to {org}", "Assignment {n2} submission reminder", "Welcome to the {w} club",
    "Password reset requested", "[GitHub] Pull request #{n2} merged", "Interview schedule for next week",
    "Circular: end-semester examination schedule", "Re: lecture slides", "Your {org} statement is ready",
    "Invitation: {w} workshop on Friday", "Lunch plans?", "Travel itinerary for your trip", "Sale ends tonight: 20% off {w}",
    "Your verification code was used successfully", "Security notice: new sign-in to your account from Chrome on Windows",
]
LG_OPEN = ["Hi {name},", "Hello team,", "Dear students,", "Hi all,", "Hello {name},", "Dear {name},", "Good morning,"]
LG_BODY = [
    "Thanks for joining the call today. I've summarised the action items and next steps below.",
    "Your order has been packed and handed over to the courier. You can track it from your account page.",
    "Here are this week's top stories curated by our editors.",
    "This is a receipt for the payment you made on 12 November. No further action is needed.",
    "A reminder that the assignment is due on Friday at 5 PM. Submit it on the course portal.",
    "We received a request to reset your password. If you made this request, use the button below. If you didn't, you can safely ignore this email.",
    "The pull request you opened was merged into main after two approvals.",
    "We would like to invite you for an interview on Thursday at 11 AM. Please let us know if the time works for you.",
    "The end-semester examination timetable has been uploaded to the college website. Please check your hall ticket details.",
    "Slides from today's lecture are attached. Let me know if you have any questions.",
    "We noticed a sign-in to your account from a new browser. If this was you, no action is needed. If not, change your password from the official app settings.",
    "Our annual sale ends tonight, with up to 20% off selected items.",
    "Please find the itinerary for your upcoming trip attached. Have a safe journey.",
    "Just checking in to see if you are free for lunch tomorrow. There's a new place near campus.",
    "The deadline for submitting your project report has been extended by two days.",
    "Your monthly account statement is available in your online banking dashboard. For security we never include links asking for your password.",
]
LG_CTA = ["Track your order: {G}", "Read more at {G}", "View the schedule: {G}", "Let me know what you think.",
          "See you there!", "", "Details: {G}", "Reply to this email if you have any questions.", "Manage preferences: {G}"]
LG_SIGN = ["Best regards,\n{name}", "Thanks,\n{name}", "Cheers,\n{name}", "Regards,\nAdmin Office", "Warm wishes,\n{name}", "The {org} Team"]


def mfill(t: str, link: str = "") -> str:
    t = t.replace("{L}", link).replace("{G}", link)
    t = (t.replace("{org}", random.choice(ORGS)).replace("{name}", random.choice(NAMES)).replace("{w}", rword())
         .replace("{n2}", str(random.randint(1, 12))))
    return fill(t)


def email_phish() -> str:
    org = random.choice(ORGS)
    link = link_bad()
    soft = random.random() < 0.2
    subj = random.choice(PH_SUBJ) if not soft else random.choice(["You have a new shared document", "Request", "Re: payment confirmation", "Invoice #{n} attached"])
    parts = [random.choice(PH_OPEN)]
    parts.append(" ".join(random.sample(PH_BODY, random.randint(1, 2))) if not soft else random.choice(PH_BODY[8:11]))
    parts.append(random.choice(PH_CTA))
    th = random.choice(PH_THREAT) if not soft else ""
    if th:
        parts.append(th)
    parts.append(random.choice(PH_SIGN))
    txt = f"Subject: {subj}\n\n" + "\n\n".join(parts)
    return mfill(txt.replace("{org}", org), link)


def email_legit() -> str:
    link = link_good()
    parts = [random.choice(LG_OPEN), " ".join(random.sample(LG_BODY, random.randint(1, 2))), random.choice(LG_CTA), random.choice(LG_SIGN)]
    txt = f"Subject: {random.choice(LG_SUBJ)}\n\n" + "\n\n".join(p for p in parts if p)
    return mfill(txt, link)


# ----------------------------------------------------------------------------- driver
def _dedupe(gen, n):
    seen, out = set(), []
    guard = 0
    while len(out) < n and guard < n * 40:
        guard += 1
        s = gen()
        if s not in seen:
            seen.add(s)
            out.append(s)
    return out


def _write(name: str, pos: list[str], neg: list[str]):
    rows = [(t, 1, "synthetic") for t in pos] + [(t, 0, "synthetic") for t in neg]
    random.shuffle(rows)
    with open(HERE / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["text", "label", "source"])
        w.writerows(rows)
    print(f"wrote {name}: {len(rows)} rows ({len(pos)} malicious / {len(neg)} legitimate)")


def generate_all(seed: int = 7):
    random.seed(seed)
    _write("urls.csv", _dedupe(phish_url, 3000), _dedupe(legit_url, 3000))
    _write("sms.csv", _dedupe(sms_scam, 1200), _dedupe(sms_legit, 1200))
    _write("emails.csv", _dedupe(email_phish, 1200), _dedupe(email_legit, 1200))


if __name__ == "__main__":
    generate_all()

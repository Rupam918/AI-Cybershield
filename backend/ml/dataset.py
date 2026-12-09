"""Synthetic demo dataset generator.

IMPORTANT - HONESTY NOTE
------------------------
No real phishing corpus (PhishTank, UCI Phishing Websites, Enron, SMS Spam
Collection ...) is bundled because redistribution licences differ and the
project must be reproducible offline.  Instead this module programmatically
*simulates* phishing / legitimate samples from scenario grammars.

Consequences (also repeated in the UI + README):
  * every model trained on this data is a **DEMO-MODE** model, not production grade;
  * reported accuracy is optimistic because the generator's vocabulary is limited;
  * each row carries a `group` (scenario / attack pattern) so train.py can also
    report a stricter *held-out-scenario* evaluation;
  * to use real data run:  python -m ml.train --urls-csv my.csv --emails-csv ... --sms-csv ...

All brand names are used only as *targets of impersonation* in simulated text.
All generated domains are random strings and not intended to be real hosts.
"""
from __future__ import annotations

import random
import string
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent / "data"

# --------------------------------------------------------------------------- URLs
LEGIT_DOMAINS = [
    "google.com", "youtube.com", "wikipedia.org", "github.com", "stackoverflow.com", "amazon.in", "amazon.com",
    "flipkart.com", "microsoft.com", "apple.com", "linkedin.com", "twitter.com", "reddit.com", "bbc.com", "nytimes.com",
    "thehindu.com", "ndtv.com", "irctc.co.in", "sbi.co.in", "hdfcbank.com", "icicibank.com", "paytm.com", "npmjs.com",
    "python.org", "mozilla.org", "cloudflare.com", "medium.com", "zoom.us", "slack.com", "dropbox.com", "paypal.com",
    "netflix.com", "spotify.com", "coursera.org", "udemy.com", "nptel.ac.in", "iitb.ac.in", "mit.edu", "stanford.edu",
    "uidai.gov.in", "incometax.gov.in", "india.gov.in", "nic.in", "hotstar.com", "swiggy.com", "zomato.com",
    "makemytrip.com", "airtel.in", "jio.com", "bookmyshow.com", "quora.com", "imdb.com", "adobe.com", "oracle.com",
    "ibm.com", "intel.com", "nvidia.com", "kaggle.com", "w3schools.com", "geeksforgeeks.org", "owasp.org", "kali.org",
    "ycombinator.com", "office.com", "live.com", "outlook.com", "icloud.com", "whatsapp.com", "facebook.com",
    "instagram.com", "telegram.org", "discord.com", "axisbank.com", "phonepe.com", "dhl.com", "fedex.com", "coinbase.com",
    "tutorialspoint.com", "freecodecamp.org", "docker.com", "gov.uk", "usa.gov", "who.int", "nasa.gov", "ieee.org",
]
LEGIT_SUBS = ["www", "www", "www", "mail", "docs", "support", "blog", "shop", "accounts", "help", "app", "learn", "news", "m", ""]
SYLL = ["ka", "ro", "mi", "sa", "tu", "ve", "lo", "ni", "pra", "dha", "bha", "ra", "shi", "an", "el", "or", "ta", "ge", "li", "no",
        "green", "blue", "sun", "river", "tech", "smart", "home", "food", "book", "art", "craft", "fit", "med", "edu", "agro", "travel"]
SMALL_TLDS = ["com", "in", "co.in", "org", "net", "io", "info", "shop", "online", "edu.in", "app", "co", "dev", "me"]
WORDS = ["python", "security", "report", "holiday", "recipe", "news", "design", "tutorial", "guide", "project", "review", "weather",
         "cricket", "movie", "budget", "career", "garden", "health", "travel", "science", "music", "football", "laptop", "camera"]
SLUGS = ["how-to-learn-python-fast", "top-10-travel-tips", "annual-report-2025", "privacy-policy", "contact-us", "about-us",
         "getting-started", "release-notes-v2", "faq", "careers", "pricing", "terms-of-service", "winter-sale", "campus-life"]
EVIL_TLDS = ["xyz", "top", "club", "online", "site", "click", "link", "live", "icu", "buzz", "work", "support", "cyou", "vip",
             "tk", "ml", "ga", "cf", "gq", "info", "shop", "net", "com", "in", "co", "co.in", "page", "app"]
PHISH_BRANDS = ["paypal", "google", "microsoft", "apple", "amazon", "facebook", "instagram", "whatsapp", "netflix", "linkedin",
                "dropbox", "sbi", "hdfc", "icici", "axis", "paytm", "phonepe", "flipkart", "irctc", "fedex", "dhl", "coinbase",
                "binance", "incometax", "chase", "wellsfargo"]
KEYWORDS = ["login", "signin", "secure", "verify", "account", "update", "confirm", "banking", "wallet", "billing", "support",
            "kyc", "otp", "unlock", "recover", "validate", "refund", "claim", "reward", "netbanking", "auth", "service"]
PHISH_FILES = ["index.php", "login.php", "verify.html", "signin.aspx", "secure.php", "update.html", "confirm.php", "auth.php"]
SHORTENERS_LIST = ["bit.ly", "tinyurl.com", "t.co", "cutt.ly", "rb.gy", "tiny.cc", "is.gd", "shorturl.at", "t.ly", "rebrand.ly"]


def _rs(rng, n, alphabet=string.ascii_lowercase + string.digits):
    return "".join(rng.choice(alphabet) for _ in range(n))


def _small_domain(rng):
    name = "".join(rng.choice(SYLL) for _ in range(rng.randint(2, 3)))
    r = rng.random()
    if r < 0.28:
        name += "-" + rng.choice(WORDS)
    if r < 0.10:
        name += "-" + rng.choice(WORDS)
    if rng.random() < 0.08:
        name = "my-" + name
    if rng.random() < 0.07:
        name += str(rng.randint(1, 2026))
    return f"{name}.{rng.choice(SMALL_TLDS)}"


def _legit_path(rng):
    kind = rng.choice(["root", "root", "search", "product", "blog", "docs", "watch", "wiki", "login", "account", "oauth", "slug", "article", "query", "events"])
    y, m = rng.randint(2018, 2026), rng.randint(1, 12)
    if kind == "root":
        return rng.choice(["", "/", "/index.html", "/home"])
    if kind == "search":
        return f"/search?q={rng.choice(WORDS)}+{rng.choice(WORDS)}&hl=en"
    if kind == "product":
        return f"/products/{rng.choice(WORDS)}/{rng.randint(100, 999999)}?ref=nav_{rng.choice(WORDS)}&utm_source=home"
    if kind == "blog":
        return f"/blog/{y}/{m:02d}/{rng.choice(SLUGS)}"
    if kind == "docs":
        return f"/docs/{rng.choice(WORDS)}/{rng.choice(SLUGS)}.html"
    if kind == "watch":
        return f"/watch?v={_rs(rng, 11, string.ascii_letters + string.digits)}"
    if kind == "wiki":
        return f"/wiki/{rng.choice(WORDS).title()}_{rng.choice(WORDS).title()}"
    if kind == "login":
        return rng.choice(["/login", "/signin", "/account/security", "/accounts/login", "/users/sign_in", "/auth/login", "/signup"])
    if kind == "account":
        return rng.choice(["/account/settings", "/my-account/orders", "/billing/invoices", "/support/contact", "/verify-email/confirmed"])
    if kind == "oauth":
        return f"/oauth2/authorize?client_id={_rs(rng, 20)}&redirect_uri=https%3A%2F%2Fapp.{rng.choice(WORDS)}.com%2Fcallback&response_type=code&scope=openid%20email"
    if kind == "article":
        return f"/news/{y}/{m:02d}/{rng.randint(1, 28):02d}/{rng.choice(SLUGS)}-{rng.randint(10000, 99999)}.html"
    if kind == "events":
        return rng.choice([f"/events/{y}", f"/results/{y}/{m:02d}", f"/admissions-{y}", f"/gallery/{rng.randint(100, 99999)}"])
    if kind == "query":
        return f"/results?category={rng.choice(WORDS)}&page={rng.randint(1, 30)}&sort=popular&lang=en"
    return "/" + rng.choice(SLUGS)


def gen_legit_url(rng):
    if rng.random() < 0.035:  # legitimate shortened links exist too - a shortener alone is ambiguous
        return f"https://{rng.choice(SHORTENERS_LIST)}/{_rs(rng, rng.randint(5, 8), string.ascii_letters + string.digits)}", "legit_shortener"
    if rng.random() < 0.62:
        dom = rng.choice(LEGIT_DOMAINS)
        sub = rng.choice(LEGIT_SUBS)
        host = f"{sub}.{dom}" if sub else dom
        group = "legit_popular"
    else:
        host = (("www." if rng.random() < 0.5 else "") + _small_domain(rng))
        group = "legit_small_site"
    scheme = "https" if rng.random() < 0.88 else "http"
    return f"{scheme}://{host}{_legit_path(rng)}", group


def _typo(rng, brand):
    b = brand
    op = rng.choice(["leet", "swap", "dup", "drop", "rn", "hyphen"])
    if op == "leet":
        mp = {"o": "0", "l": "1", "i": "1", "a": "4", "e": "3", "s": "5"}
        idx = [i for i, c in enumerate(b) if c in mp]
        if idx:
            i = rng.choice(idx)
            return b[:i] + mp[b[i]] + b[i + 1:]
    if op == "swap" and len(b) > 3:
        i = rng.randint(0, len(b) - 2)
        return b[:i] + b[i + 1] + b[i] + b[i + 2:]
    if op == "dup":
        i = rng.randint(0, len(b) - 1)
        return b[:i] + b[i] + b[i:]
    if op == "drop" and len(b) > 4:
        i = rng.randint(1, len(b) - 1)
        return b[:i] + b[i + 1:]
    if op == "rn" and "m" in b:
        return b.replace("m", "rn", 1)
    return b + "s"


def gen_phish_url(rng):
    pattern = rng.choice([
        "brand_hyphen_kw", "brand_hyphen_kw", "brand_subdomain", "ip_host", "at_trick", "typosquat", "typosquat",
        "subdomain_stack", "punycode", "shortener", "random_host", "compromised_path", "india_scam", "redirect_param", "file_lure",
    ])
    brand = rng.choice(PHISH_BRANDS)
    kw, kw2 = rng.choice(KEYWORDS), rng.choice(KEYWORDS)
    tld = rng.choice(EVIL_TLDS)
    scheme = "http" if rng.random() < 0.45 else "https"
    evil = rng.choice(["secure-" + _rs(rng, rng.randint(3, 6)), _rs(rng, rng.randint(5, 9)), rng.choice(WORDS) + "-" + _rs(rng, 4)])
    if pattern == "brand_hyphen_kw":
        sep = rng.choice(["-", "-", ""])
        url = f"{scheme}://{brand}{sep}{kw}{rng.choice(['-', ''])}{kw2}.{tld}/{rng.choice(PHISH_FILES)}"
    elif pattern == "brand_subdomain":
        url = rng.choice([
            f"{scheme}://{brand}.com.{evil}.{tld}/{kw}",
            f"{scheme}://{kw}.{brand}.{evil}.{tld}/{rng.choice(PHISH_FILES)}?session={_rs(rng, 16)}",
            f"{scheme}://www.{brand}.{kw}-{kw2}.{tld}/",
        ])
    elif pattern == "ip_host":
        ip = ".".join(str(rng.randint(1, 254)) for _ in range(4))
        port = rng.choice(["", "", ":8080", ":8443", ":8000"])
        url = f"http://{ip}{port}/{rng.choice([kw, brand, 'wp-admin', 'images'])}/{rng.choice(PHISH_FILES)}"
    elif pattern == "at_trick":
        legit = rng.choice(LEGIT_DOMAINS)
        url = f"{scheme}://www.{legit}@{evil}.{tld}/{kw}/{rng.choice(PHISH_FILES)}"
    elif pattern == "typosquat":
        d = _typo(rng, brand)
        suffix = rng.choice(["", "", f"-{kw}", f"{kw}"])
        url = f"{scheme}://{rng.choice(['', 'www.', 'my.'])}{d}{suffix}.{rng.choice(['com', 'net', 'in', 'co', tld])}/{rng.choice(['', kw, f'{kw}/{kw2}'])}"
    elif pattern == "subdomain_stack":
        subs = ".".join(rng.sample(KEYWORDS, rng.randint(3, 5)))
        url = f"{scheme}://{subs}.{brand}.{evil}.{tld}/{_rs(rng, 8)}"
    elif pattern == "punycode":
        url = f"{scheme}://xn--{_rs(rng, rng.randint(5, 9))}-{_rs(rng, 3)}.{rng.choice(['com', 'net', tld])}/{kw}"
    elif pattern == "shortener":
        url = f"{rng.choice(['http', 'https'])}://{rng.choice(SHORTENERS_LIST)}/{_rs(rng, rng.randint(5, 8), string.ascii_letters + string.digits)}"
    elif pattern == "random_host":
        url = f"{scheme}://{_rs(rng, rng.randint(9, 16))}.{tld}/{rng.choice(['wp-includes', 'wp-content', 'cgi-bin', 'tmp'])}/{rng.choice(PHISH_FILES)}?id={rng.randint(10**6, 10**9)}"
    elif pattern == "compromised_path":
        dom = _small_domain(rng)
        url = f"http://{dom}/wp-content/uploads/{rng.choice(['signin', 'secure', 'verify', 'login'])}/{brand}/{rng.choice(PHISH_FILES)}"
    elif pattern == "india_scam":
        name = rng.choice(["sbi-kyc-update", "hdfc-netbanking-verify", "paytm-reward-claim", "upi-refund-claim", "incometax-refund-portal",
                           "irctc-ticket-refund", "icici-credit-limit-increase", "electricity-bill-pay-now", "aadhaar-pan-link-update"])
        url = f"{scheme}://{name}.{rng.choice(['in.net', 'xyz', 'top', 'online', 'site', 'co.in', 'icu', 'club'])}/{rng.choice(['', 'login', 'form.php'])}"
    elif pattern == "redirect_param":
        url = f"{scheme}://{_rs(rng, rng.randint(6, 10))}.{tld}/redirect.php?url=https://{brand}.com/{kw}&token={_rs(rng, 24)}"
    else:  # file_lure
        url = f"http://{rng.choice(['free-', 'get-', ''])}{brand}{rng.choice(['-crack', '-installer', '-update', '-invoice'])}.{tld}/download/{rng.choice(['setup', 'invoice_' + str(rng.randint(100, 999)), 'update', 'document'])}{rng.choice(['.exe', '.zip', '.apk', '.scr'])}"
    return url, "phish_" + pattern


def generate_url_dataset(n: int = 6000, seed: int = 42) -> pd.DataFrame:
    rng = random.Random(seed)
    rows = []
    for i in range(n):
        if i % 2 == 0:
            u, g = gen_legit_url(rng); y = 0
        else:
            u, g = gen_phish_url(rng); y = 1
        rows.append({"url": u, "label": y, "group": g, "source": "synthetic"})
    return pd.DataFrame(rows).sample(frac=1, random_state=seed).reset_index(drop=True)


# --------------------------------------------------------------------------- text helpers
NAMES = ["Rahul", "Priya", "Amit", "Sneha", "John", "Maria", "Arjun", "Kavya", "David", "Anita", "Vikram", "Neha", "Karan", "Meera"]
ORGS = ["PayPal", "Microsoft", "Amazon", "Apple", "Netflix", "Google", "HDFC Bank", "State Bank of India", "ICICI Bank", "Paytm",
        "Facebook", "LinkedIn", "DHL", "FedEx", "Income Tax Department", "Dropbox", "Axis Bank", "Flipkart"]
BANKS = ["SBI", "HDFC", "ICICI", "Axis Bank", "Paytm Payments Bank", "PNB", "Kotak", "Bank of Baroda"]
RS = ["Rs.", "Rs", "INR", "₹"]


def _amt(rng):
    return f"{rng.choice(RS)}{rng.choice(['499', '1,250', '5,000', '24,999', '50,000', '2,50,000', '5,00,000', '25,00,000'])}"


def _phone(rng):
    return rng.choice(["+91", "", "0"]) + str(rng.randint(70000, 99999)) + str(rng.randint(10000, 99999))


def _fill(rng, s, link=None, brand=None):
    brand = brand or rng.choice(ORGS)
    return s.format(brand=brand, link=link or "", name=rng.choice(NAMES), amt=_amt(rng), phone=_phone(rng), bank=rng.choice(BANKS),
                    num=rng.randint(10000, 99999), otp=rng.randint(100000, 999999), acct=rng.randint(1000, 9999),
                    n=rng.choice([2, 6, 12, 24, 48]), day=rng.choice(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]),
                    time=rng.choice(["10 AM", "11:30 AM", "2 PM", "3:30 PM", "5 PM"]), word=rng.choice(WORDS))


def _compose(rng, spec, link_fn, subject=True):
    brand = rng.choice(ORGS)
    link = link_fn(rng) if (spec.get("link", True) and rng.random() < spec.get("link_p", 0.85)) else None
    parts = []
    if subject and spec.get("subjects"):
        parts.append("Subject: " + _fill(rng, rng.choice(spec["subjects"]), link, brand))
        parts.append("")
    if spec.get("greetings"):
        parts.append(_fill(rng, rng.choice(spec["greetings"]), link, brand))
    body = rng.sample(spec["body"], k=min(len(spec["body"]), rng.randint(2, 4)))
    parts.append(" ".join(_fill(rng, b, link, brand) for b in body))
    if link and spec.get("cta"):
        parts.append(_fill(rng, rng.choice(spec["cta"]), link, brand))
    if spec.get("closers"):
        parts.append(_fill(rng, rng.choice(spec["closers"]), link, brand))
    return "\n".join(parts) if subject else " ".join(p for p in parts if p)


def _legit_link(rng):
    u, _ = gen_legit_url(rng)
    return u


def _phish_link(rng):
    u, _ = gen_phish_url(rng)
    return u


# --------------------------------------------------------------------------- email scenarios
PHISH_EMAIL = {
    "acct_suspend": dict(
        subjects=["Action required: your {brand} account has been suspended", "Your {brand} account will be closed in {n} hours", "Security alert: unusual sign-in blocked - verify now"],
        greetings=["Dear customer,", "Dear user,", "Dear valued member,", "Hello,"],
        body=["We detected unusual activity on your account.", "Your account has been temporarily limited due to suspicious sign-in attempts.",
              "Failure to verify your information within {n} hours will result in permanent suspension.", "To restore access you must confirm your identity immediately.",
              "Your login credentials need to be validated to avoid closure."],
        cta=["Click here to verify your account: {link}", "Log in now to restore access: {link}", "Confirm your password and card details at {link}"],
        closers=["Thank you,\n{brand} Security Team", "{brand} Account Services", "Do not ignore this message."]),
    "pwd_expire": dict(
        subjects=["Your password expires today", "Mailbox quota exceeded - action needed", "IT Helpdesk: password reset required"],
        greetings=["Dear employee,", "Dear user,", "Hi {name},"],
        body=["Your email password will expire in {n} hours.", "Your mailbox is full and incoming messages will be rejected.", "You must re-enter your username and password to keep the same password.",
              "This is an automated notice from the IT department.", "Verify your mailbox to avoid losing access to your emails."],
        cta=["Keep current password: {link}", "Click to upgrade your mailbox: {link}", "Sign in to validate your account: {link}"],
        closers=["IT Helpdesk", "System Administrator", "Mail Admin Team"]),
    "invoice_lure": dict(
        subjects=["Invoice #{num} overdue", "Payment receipt attached", "Unpaid invoice - final notice"],
        greetings=["Dear customer,", "Hello,", "Dear sir/madam,"],
        body=["Please find the attached invoice for your recent order.", "Open the attached document and enable macros / enable editing to view the payment details.",
              "Your payment of {amt} is overdue and must be settled immediately.", "Click the secure link to download your statement.", "Failure to pay will result in legal action."],
        cta=["View invoice: {link}", "Download document: {link}", "Pay now: {link}"],
        closers=["Accounts Receivable", "Billing Department", "Regards, Finance Team"], link_p=0.7),
    "prize": dict(
        subjects=["Congratulations! You have been selected", "You won a {amt} gift card", "Claim your free reward now"],
        greetings=["Dear winner,", "Congratulations {name}!", "Dear lucky user,"],
        body=["You have been randomly selected to receive a {amt} {brand} gift card.", "Complete the short survey to claim your free prize.", "This exclusive offer expires in {n} hours.",
              "You are today's lucky winner of our loyalty lottery.", "To receive the reward you only need to confirm your delivery and card details."],
        cta=["Claim your prize here: {link}", "Click to claim: {link}", "Confirm your details at {link}"],
        closers=["{brand} Rewards Team", "Hurry, limited time only!"]),
    "ceo_fraud": dict(
        subjects=["Quick request", "Are you available?", "Urgent - confidential", "Task for today"],
        greetings=["Hi {name},", "{name},", "Hello,"],
        body=["Are you at your desk? I need you to handle something urgently and discreetly.", "I am in a meeting and cannot take calls. Please purchase {n} gift cards of {amt} each and send me the codes.",
              "Please process a wire transfer to a new vendor account today. I will send the details once you confirm.", "Keep this confidential until I explain later.",
              "Reply as soon as you get this message with your personal phone number."],
        cta=[], closers=["Sent from my iPhone", "Regards, {name}, CEO", "Thanks, {name}"], link=False),
    "tax_refund": dict(
        subjects=["Tax refund notification", "You are eligible for a refund of {amt}", "Income Tax Department: refund pending"],
        greetings=["Dear taxpayer,", "Dear customer,"],
        body=["After the last annual calculation we determined you are eligible for a tax refund of {amt}.", "To receive the refund submit your bank account number and PAN details.",
              "Your refund request will expire in {n} hours.", "Please verify your Aadhaar and bank information using the secure form."],
        cta=["Submit your refund request: {link}", "Claim refund: {link}"], closers=["Income Tax Department", "Refund Processing Unit"]),
    "delivery_fee": dict(
        subjects=["Your package could not be delivered", "Delivery failed - action required", "Customs fee pending for your parcel"],
        greetings=["Dear customer,", "Hello,"],
        body=["We attempted to deliver your parcel but the address was incomplete.", "A small redelivery fee of {amt} is required before we can dispatch the package.",
              "Your parcel will be returned to sender if payment is not received today.", "Update your address and pay the fee with your card."],
        cta=["Reschedule delivery and pay here: {link}", "Pay the fee: {link}"], closers=["{brand} Delivery Service", "Customer Care"]),
    "job_offer": dict(
        subjects=["Work from home - earn {amt} weekly", "Job offer: immediate joining", "We reviewed your resume"],
        greetings=["Hi {name},", "Dear candidate,"],
        body=["We reviewed your resume and you are selected for a work from home data entry position paying {amt} per week.", "No interview or experience is required.",
              "To proceed, pay a refundable registration fee and share your bank account, Aadhaar and passport copy.", "Contact our HR manager on WhatsApp {phone} immediately, limited vacancies."],
        cta=["Apply here: {link}"], closers=["HR Department", "Recruitment Team"], link_p=0.6),
    "bank_kyc": dict(
        subjects=["Your {brand} KYC is pending", "Account will be blocked - update KYC", "Important: verify your bank account"],
        greetings=["Dear customer,", "Dear account holder,"],
        body=["Your KYC details are incomplete and your account will be blocked today.", "Update your PAN, Aadhaar and net banking password immediately.",
              "Enter the OTP sent to your registered mobile number on the verification page.", "Failure to comply will lead to account freeze as per RBI guidelines."],
        cta=["Update KYC now: {link}", "Verify here: {link}"], closers=["{brand} Customer Support", "Regards, Compliance Team"]),
}

LEGIT_EMAIL = {
    "meeting": dict(
        subjects=["Meeting notes - {day}", "Reminder: project review on {day} at {time}", "Agenda for tomorrow"],
        greetings=["Hi team,", "Hi {name},", "Hello all,"],
        body=["Sharing the notes from today's meeting.", "The project review is scheduled for {day} at {time} in conference room B.", "Please add your updates to the shared document before then.",
              "Let me know if the time doesn't work for you.", "We agreed to finish the {word} module by next week."],
        cta=["The agenda is here: {link}", "Calendar invite: {link}"], closers=["Thanks,\n{name}", "Best regards,\n{name}", "Cheers, {name}"], link_p=0.4),
    "newsletter": dict(
        subjects=["Weekly digest: top articles", "This week at {brand}", "Your monthly newsletter"],
        greetings=["Hi {name},", "Hello,"],
        body=["Here are the most-read stories of the week.", "We published a new guide on {word} and a tutorial on {word}.", "Thanks for being a subscriber and reading our updates.",
              "Check out the latest release notes and community highlights."],
        cta=["Read more: {link}", "You can unsubscribe at any time: {link}"], closers=["The {brand} team", "Happy reading!"], link_p=0.8),
    "order_confirm": dict(
        subjects=["Your order #{num} has shipped", "Order confirmation #{num}", "Thanks for your purchase"],
        greetings=["Hi {name},", "Hello {name},"],
        body=["Thank you for your order. Your package has shipped and should arrive on {day}.", "You can track it at any time from your orders page.", "No action is needed from you.",
              "If you have questions about this order please reply to this email or visit our help centre."],
        cta=["Track your package: {link}", "View order: {link}"], closers=["Thanks for shopping with {brand}.", "{brand} Customer Service"], link_p=0.85),
    "course": dict(
        subjects=["Assignment deadline extended", "Lab schedule for next week", "Class notes uploaded"],
        greetings=["Dear students,", "Hi everyone,"],
        body=["The deadline for assignment {n} has been extended to {day}.", "Lab sessions will be held at {time} as usual. Please bring your record book.",
              "I have uploaded the lecture slides to the course page.", "Please reach out during office hours if you have doubts about the {word} chapter."],
        cta=["Course page: {link}"], closers=["Regards,\nProf. {name}", "Thanks, {name}"], link_p=0.4),
    "receipt": dict(
        subjects=["Receipt for your payment of {amt}", "Thank you for your purchase", "Your subscription receipt"],
        greetings=["Hi {name},", "Hello,"],
        body=["Thanks for your payment of {amt}. This email is your receipt.", "Your subscription renews automatically on the 1st of next month.", "You can manage or cancel your subscription from the billing page of your account.",
              "No further action is required."],
        cta=["Download your receipt: {link}"], closers=["{brand} Billing", "Thank you!"], link_p=0.7),
    "hr": dict(
        subjects=["Welcome to the team", "Leave policy update", "Holiday calendar {n}"],
        greetings=["Hi {name},", "Dear colleagues,"],
        body=["We are happy to welcome you to the company. Your first-day schedule is attached.", "Please review the updated leave policy at your convenience.",
              "The office will be closed on the upcoming public holiday.", "Reach out to HR if you have any questions about benefits or onboarding."],
        cta=["Employee handbook: {link}"], closers=["Best,\nHR Team", "Regards, People Operations"], link_p=0.4),
    "legit_security": dict(
        subjects=["New sign-in to your account", "Your password was changed", "Security notice for your {brand} account"],
        greetings=["Hi {name},", "Hello,"],
        body=["We noticed a new sign-in to your account from Chrome on Windows.", "If this was you, no action is needed.", "Your password was changed successfully today.",
              "If you did not make this change, you can review your recent activity and secure your account from the official settings page.", "We will never ask you for your password by email."],
        cta=["Review activity: {link}"], closers=["The {brand} Accounts team", "{brand} Support"], link_p=0.6),
    "invoice_legit": dict(
        subjects=["Invoice #{num} for October services", "Invoice attached", "Payment reminder - invoice {num}"],
        greetings=["Hi {name},", "Dear {name},"],
        body=["Please find attached the invoice for services rendered in October.", "Payment is due within 30 days via bank transfer to the account on file.", "Let me know if you have any questions.",
              "Thank you for your business, it was a pleasure working with you."],
        cta=["Invoice portal: {link}"], closers=["Kind regards,\n{name}", "Thanks, {name}"], link_p=0.3),
    "personal": dict(
        subjects=["Dinner on {day}?", "Photos from the trip", "Happy birthday!", "Catching up"],
        greetings=["Hey {name},", "Hi {name}!", "Hello!"],
        body=["Are we still on for dinner on {day}?", "I uploaded the photos from our trip, they turned out great.", "Hope you have a wonderful birthday, let's catch up soon.",
              "Mom says hi and asks when you are visiting next.", "I'll be a bit late, the traffic is terrible today."],
        cta=["Album: {link}"], closers=["Take care,\n{name}", "Love, {name}", "Talk soon!"], link_p=0.2),
}

# --------------------------------------------------------------------------- SMS scenarios
SCAM_SMS = {
    "otp_request": dict(body=["Dear customer, your {bank} account is blocked. Share the OTP received on your mobile to reactivate.", "I sent a code to your phone by mistake, please read it back to me urgently.",
                              "Your {bank} debit card is deactivated. Reply with the OTP and card PIN to unblock now.", "To cancel the unauthorised transaction of {amt} share the 6 digit code you just received."],
                     cta=["Call {phone} now.", "Verify: {link}"]),
    "kyc_update": dict(body=["Dear {bank} customer your KYC has expired. Update now or your account will be blocked today.", "Your {bank} account will be suspended in {n} hours. Update PAN card details immediately.",
                             "URGENT: KYC verification pending for your {bank} net banking."],
                       cta=["Update here: {link}", "Click {link}", "Login {link}"]),
    "lottery": dict(body=["Congratulations! You have won {amt} in the KBC lucky draw. Contact {phone} to claim your prize.", "You are the lucky winner of {amt} lottery. Send your bank details to receive the money.",
                          "WINNER! Your number was selected for a free iPhone. Claim within {n} hours."],
                    cta=["Claim: {link}", "WhatsApp {phone}", "Call {phone}"]),
    "upi_refund": dict(body=["Your refund of {amt} is pending. Click the link and enter your UPI PIN to receive the amount.", "{bank} cashback of {amt} credited. Scan the QR code and enter your PIN to accept.",
                             "Dear user, you have received a payment request of {amt}. Approve it to get the reward."],
                       cta=["Link: {link}", "Accept: {link}"]),
    "parcel": dict(body=["Your parcel is held at the depot. Pay a customs fee of {amt} to release it.", "Package delivery failed due to incorrect address. Update your address and pay {amt} to reschedule.",
                         "{brand}: your parcel is waiting. Confirm the delivery fee today or it will be returned."],
                   cta=["Pay: {link}", "Track & pay: {link}"]),
    "loan": dict(body=["Pre-approved loan of {amt} for you. No documents required. Pay a small processing fee to get instant disbursal.", "Urgent loan approved! Share Aadhaar and PAN to receive money in 5 minutes.",
                       "Your credit limit has been increased by {amt}. Activate now."],
                 cta=["Apply: {link}", "Call {phone}"]),
    "electricity": dict(body=["Dear consumer, your electricity will be disconnected tonight at 9:30 PM because the previous bill was not updated. Call the officer immediately.",
                              "Your power connection will be cut today. Contact electricity officer {phone} and pay the pending amount.", "Gas subsidy blocked. Update your Aadhaar and bank details today."],
                        cta=["Call {phone}", "Pay now {link}"]),
    "job_task": dict(body=["Earn {amt} daily from home by liking videos. No experience needed. Join our WhatsApp group.", "Part time job offer: complete simple tasks and get paid instantly. Registration fee refundable.",
                           "Hi, I am HR from {brand}. We selected your profile for online work, salary {amt}/week. Message us."],
                     cta=["Join: {link}", "WhatsApp {phone}"]),
    "family_imperson": dict(body=["Hi Mum, this is my new number, I lost my phone. Can you send money urgently? I will explain later.", "Hello Dad, my phone is broken so I am texting from a friend's phone. Please transfer {amt} to this account today.",
                                  "Hi, it's {name}. I'm in trouble and need money immediately, please don't tell anyone."],
                            cta=["Account: {num}{num}", "Pay on UPI {phone}@upi"], link=False),
    "crypto": dict(body=["Double your bitcoin in {n} hours! Guaranteed returns, invest {amt} now.", "Exclusive crypto airdrop: connect your wallet and enter your seed phrase to claim free tokens.",
                         "Trading expert group: 300% profit daily. Limited slots."],
                   cta=["Invest: {link}", "Join: {link}"]),
}

LEGIT_SMS = {
    "otp_legit": dict(body=["{otp} is your OTP for login to {bank}. Do not share it with anyone. Valid for 10 minutes.", "Your verification code is {otp}. It expires in 10 minutes. Never share this code.",
                            "Use {otp} as your {brand} security code. Don't share it with anyone, our staff will never ask for it.", "OTP for transaction of {amt} at {brand} is {otp}. Do not share with anyone. If not initiated by you call the number on your card."],
                      cta=[], link=False),
    "txn_alert": dict(body=["{amt} debited from A/c XX{acct} on 12-Nov at Swiggy. Available balance {amt}.", "Your A/c XX{acct} is credited with {amt} on 14-Nov. Thank you for banking with {bank}.",
                            "Dear customer, your {bank} credit card statement of {amt} is generated. Due date 20-Nov. Pay via the official mobile app."],
                      cta=["If not you, call the number on the back of your card."], link=False),
    "delivery_legit": dict(body=["Your {brand} order #{num} has been shipped and will arrive on {day}.", "Your package is out for delivery today. Delivery partner will call you.", "Order {num} delivered. Rate your experience."],
                           cta=["Track at {link}", "Details: {link}"], link_p=0.5),
    "friends": dict(body=["Running late, be there in 10 minutes.", "Did you finish the {word} assignment?", "Lunch at {time}? Let me know.", "Happy birthday {name}! Have a great day!", "Can you send me the notes from class?",
                          "Movie tonight? I'll book the tickets.", "Call me when you are free."], cta=[], link=False),
    "appointment": dict(body=["Reminder: your appointment with Dr. {name} is on {day} at {time}.", "Your dental check-up is confirmed for {day} {time}. Reply C to confirm or R to reschedule.",
                              "Reminder: library book due {day}. Please return or renew."], cta=[], link=False),
    "promo_legit": dict(body=["Flat 20% off on your next order. Use code SAVE20. T&C apply.", "{brand}: new arrivals are here. Shop the sale this weekend.", "Your plan renews on {day}. Manage preferences in the app."],
                        cta=["Reply STOP to unsubscribe.", "Shop: {link}"], link_p=0.4),
    "work": dict(body=["Standup moved to {time}.", "Please share the report before {time}.", "The server maintenance is complete, all systems are normal.", "Meeting room changed to 3rd floor."], cta=[], link=False),
    "bill_legit": dict(body=["Your electricity bill of {amt} is due on 20 Nov. Pay via the official app or website.", "Your mobile recharge of {amt} is successful. Validity 28 days.",
                             "Your broadband bill is generated. Pay through the {brand} app before the due date."], cta=[], link=False),
}


def generate_email_dataset(n: int = 2400, seed: int = 7) -> pd.DataFrame:
    rng = random.Random(seed)
    rows = []
    for i in range(n):
        if i % 2 == 0:
            g = rng.choice(list(PHISH_EMAIL)); text = _compose(rng, PHISH_EMAIL[g], _phish_link, True); y = 1
        else:
            g = rng.choice(list(LEGIT_EMAIL)); text = _compose(rng, LEGIT_EMAIL[g], _legit_link, True); y = 0
        rows.append({"text": text, "label": y, "group": g, "source": "synthetic"})
    return pd.DataFrame(rows).sample(frac=1, random_state=seed).reset_index(drop=True)


def generate_sms_dataset(n: int = 3000, seed: int = 11) -> pd.DataFrame:
    rng = random.Random(seed)
    rows = []
    for i in range(n):
        if i % 2 == 0:
            g = rng.choice(list(SCAM_SMS)); spec = SCAM_SMS[g]; link_fn = _phish_link; y = 1
        else:
            g = rng.choice(list(LEGIT_SMS)); spec = LEGIT_SMS[g]; link_fn = _legit_link; y = 0
        spec = {**spec, "link_p": spec.get("link_p", 0.75)}
        body = _fill(rng, rng.choice(spec["body"]), None)
        link = link_fn(rng) if spec.get("link", True) and rng.random() < spec["link_p"] else None
        text = body
        if spec.get("cta"):
            cta = rng.choice(spec["cta"])
            if "{link}" in cta and not link:
                cta = ""
            text += " " + _fill(rng, cta, link) if cta else ""
        rows.append({"text": text.strip(), "label": y, "group": g, "source": "synthetic"})
    return pd.DataFrame(rows).sample(frac=1, random_state=seed).reset_index(drop=True)


def write_all(directory: Path = DATA_DIR) -> dict[str, Path]:
    directory.mkdir(parents=True, exist_ok=True)
    paths = {}
    for name, df in {
        "sample_urls.csv": generate_url_dataset(),
        "sample_emails.csv": generate_email_dataset(),
        "sample_sms.csv": generate_sms_dataset(),
    }.items():
        p = directory / name
        df.to_csv(p, index=False)
        paths[name] = p
    return paths


if __name__ == "__main__":
    for k, v in write_all().items():
        print("wrote", v)

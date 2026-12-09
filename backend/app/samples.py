"""Built-in sample test cases (used by the demo mode, the UI sample picker and the pytest suite).

All samples are fictional.  Domains are made up / non-routable examples and are never fetched.
`expected` is "unsafe" (should score Suspicious or High Risk) or "safe" (should score Safe).
"""

SAMPLES = {
    "url": [
        {"id": "u1", "title": "Official Wikipedia article", "text": "https://en.wikipedia.org/wiki/Phishing", "expected": "safe"},
        {"id": "u2", "title": "GitHub repository", "text": "https://github.com/torvalds/linux", "expected": "safe"},
        {"id": "u3", "title": "Bank home page (official domain)", "text": "https://www.hdfcbank.com/personal/pay", "expected": "safe"},
        {"id": "u4", "title": "University course page", "text": "https://nptel.ac.in/courses/106", "expected": "safe"},
        {"id": "u5", "title": "Typosquatted PayPal login", "text": "http://paypa1-secure-login.xyz/verify.php", "expected": "unsafe"},
        {"id": "u6", "title": "IP-address login page", "text": "http://192.168.4.5:8080/login/paypal/index.php", "expected": "unsafe"},
        {"id": "u7", "title": "'@' trick hiding the real host", "text": "https://www.google.com@evil-host.top/login", "expected": "unsafe"},
        {"id": "u8", "title": "Brand as sub-domain of unrelated domain", "text": "https://paypal.com.account-verify.xyz/signin", "expected": "unsafe"},
        {"id": "u9", "title": "Fake bank KYC page", "text": "http://sbi-kyc-update.in.net/login", "expected": "unsafe"},
        {"id": "u10", "title": "Punycode look-alike", "text": "https://xn--pypal-4ve.com/login", "expected": "unsafe"},
        {"id": "u11", "title": "Shortened link (destination hidden)", "text": "http://bit.ly/3xYz9Q", "expected": "unsafe"},
    ],
    "email": [
        {"id": "e1", "title": "Account suspension phishing", "expected": "unsafe",
         "text": "Subject: Action required: your PayPal account has been suspended\n\nDear customer, we detected unusual activity on your account. Failure to verify your information within 24 hours will result in permanent suspension.\nClick here to verify your account: http://paypa1-secure-login.xyz/verify.php\n\nPayPal Security Team"},
        {"id": "e2", "title": "CEO gift-card fraud (no link)", "expected": "unsafe",
         "text": "Subject: Quick request\n\nHi, are you at your desk? I am in a meeting and cannot take calls. I need you to purchase 5 gift cards of Rs 5,000 each urgently and send me the codes. Keep this confidential.\nSent from my iPhone"},
        {"id": "e3", "title": "Fake prize notification", "expected": "unsafe",
         "text": "Subject: Congratulations! You have been selected\n\nDear winner, you have been randomly selected to receive a Rs 50,000 Amazon gift card. Complete the short survey to claim your free prize. This exclusive offer expires in 24 hours.\nClaim your prize here: http://amaz0n-rewards.top/claim.php"},
        {"id": "e4", "title": "Normal meeting notes", "expected": "safe",
         "text": "Subject: Meeting notes - Thursday\n\nHi team, sharing the notes from today's meeting. The project review is scheduled for Thursday at 3 PM in conference room B. Please add your updates to the shared document before then.\nThanks,\nPriya"},
        {"id": "e5", "title": "Legitimate password-changed notice", "expected": "safe",
         "text": "Subject: Your password was changed\n\nHi Rahul, your password was changed successfully today. If you did not make this change, you can review your recent activity from the official settings page. We will never ask you for your password by email.\nThe Accounts team"},
    ],
    "sms": [
        {"id": "s1", "title": "OTP-sharing bank scam", "expected": "unsafe", "text": "Dear customer, your SBI account is blocked. Share the OTP received on your mobile to reactivate. Call +919876543210 now."},
        {"id": "s2", "title": "Fake KYC update link", "expected": "unsafe", "text": "URGENT: KYC verification pending for your SBI net banking. Update now: http://sbi-kyc-update.in.net/login"},
        {"id": "s3", "title": "Lottery prize scam", "expected": "unsafe", "text": "Congratulations! You have won Rs 25,00,000 in the KBC lucky draw. Contact 9876543210 to claim your prize."},
        {"id": "s4", "title": "UPI refund scam", "expected": "unsafe", "text": "Your refund of Rs 4,999 is pending. Click the link and enter your UPI PIN to receive the amount. http://upi-refund-claim.xyz/form.php"},
        {"id": "s5", "title": "Legitimate bank OTP (never share)", "expected": "safe", "text": "482913 is your OTP for login to HDFC. Do not share it with anyone. Valid for 10 minutes."},
        {"id": "s6", "title": "Legitimate transaction alert", "expected": "safe", "text": "Rs 1,250.00 debited from A/c XX1234 on 12-Nov at Swiggy. Available balance Rs 10,432."},
        {"id": "s7", "title": "Message from a friend", "expected": "safe", "text": "Running late, be there in 10 minutes. Lunch at 2 PM?"},
    ],
}

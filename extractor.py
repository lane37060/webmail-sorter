#!/usr/bin/env python3
# extractor.py - improved detection for cPanel, Plesk, Roundcube, Horde, Webmail
import re
from typing import Set, Tuple, List
import os

# Email regex (byte-based)
EMAIL_RE = re.compile(rb'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', re.I)

# Keyword groups for classification (lowercase strings)
KEYWORDS = {
    'cPanel': [
        'cpanel', 'cpsess', '2082', '2083', 'public_html', 'cpanel_login', 'cpanel:', 'whm', 'cpuser'
    ],
    'Plesk': [
        'plesk', 'psa', ':8443', 'plesk-login', 'panel_id', 'plesk_admin'
    ],
    'Roundcube': [
        'roundcube', 'rcmail', '/_task=/mail', 'roundcube-'
    ],
    'Horde': [
        'horde', 'imp', 'ingo', 'kronolith', 'horde_login'
    ],
    'Webmail': [
        'webmail', 'mail.', 'autodiscover', 'webmail_login', 'webmail.cpanel'
    ]
}

def _read_bytes(path: str) -> bytes:
    with open(path, 'rb') as f:
        return f.read()

def _make_text(data: bytes) -> str:
    # Try UTF-8, fallback to printable ASCII mapping for context search
    try:
        return data.decode('utf-8', errors='ignore')
    except Exception:
        return ''.join(chr(b) if 32 <= b < 127 else ' ' for b in data)

def extract_emails_from_file(path: str) -> Tuple[str, Set[str]]:
    data = _read_bytes(path)
    text = _make_text(data)
    found = set(m.group(0).decode('utf-8', errors='ignore') for m in EMAIL_RE.finditer(data))
    return text, found

def find_email_password_pairs(text: str) -> Set[str]:
    pairs = set()
    # Check lines for patterns like email:pass, email|pass, email pass
    for line in text.splitlines():
        line = line.strip()
        # Skip very short lines
        if len(line) < 6:
            continue
        # Look for separators
        for sep in [':','|',';','\t',',',' ']:
            if sep in line:
                parts = [p.strip() for p in line.split(sep) if p.strip()]
                if len(parts) >= 2:
                    # if first is an email, consider it a pair
                    if re.match(r'^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$', parts[0]):
                        pairs.add(parts[0])
                        break
    return pairs

def classify_email(context_text: str, email: str) -> (str, str):
    """Return (classification, evidence_string) for given email based on keywords found in context or nearby the email."""
    lower = context_text.lower()
    email_lower = email.lower()
    evidence = []

    # If any global keyword present, collect counts
    counts = {k: 0 for k in KEYWORDS.keys()}
    for label, kws in KEYWORDS.items():
        for kw in kws:
            if kw in lower:
                counts[label] += 1

    # Look in a window around the first occurrence of the email for stronger evidence
    idx = lower.find(email_lower)
    if idx != -1:
        window = lower[max(0, idx-300): idx+300]
        for label, kws in KEYWORDS.items():
            for kw in kws:
                if kw in window:
                    counts[label] += 2
                    evidence.append(f'{label}:{kw}')

    # Choose highest scoring label
    best = max(counts.items(), key=lambda x: x[1])
    if best[1] == 0:
        return 'Unknown / Generic', ''
    # prefer specific services over generic Webmail
    ordered = ['cPanel','Plesk','Roundcube','Horde','Webmail']
    for label in ordered:
        if counts.get(label,0) == best[1] and counts.get(label,0) > 0:
            return label, ';'.join(evidence)

    return 'Unknown / Generic', ''

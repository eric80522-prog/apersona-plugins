"""Local secret masking synced to full parity with the Apersona server mask.

Recognised credentials (key blocks, passwords in URLs, Authorization headers, `api_key=...`,
known token prefixes, Luhn-validated credit card numbers, and checksum-validated Taiwan National IDs)
become `[秘密已遮]` before anything leaves the machine. Nothing restores them.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Final, cast

SECRET: Final = "[秘密已遮]"
_VALUE: Final = r"(?:\"[^\"\n]*\"|'[^'\n]*'|「[^」\n]*」|“[^”\n]*”|[^\s,;，；。、]+)"
_SK_BODY: Final = r"(?u:[\w-]{12,})"
_BEARER_BODY: Final = r"(?u:[\w./+=-]+)"
_BEFORE_HAN_PROSE: Final = r"(?<![㐀-鿿豈-﫿])"
_NAMED: Final = r"api[_-]?key|token|passw(?:or)?d|secret|credential|private[_-]?key|密碼|密码|口令|金鑰|密鑰|私鑰"
_BANK_NAMED: Final = (
    r"銀行帳號|银行账号|匯款帳號|汇款账号|轉帳帳號|转账账号|收款帳號|收款账号|帳戶號碼|账户号码|銀行帳戶|银行账户|公司帳戶|公司账户|匯款帳戶|汇款账户"
    r"|bank[\s_-]?account(?:[\s_-]?(?:no|num|number))?|account[\s_-]?(?:no|num|number)|iban"
)
_BANK_VALUE: Final = r"(?:[A-Z]{2}[0-9]{2}(?:[ -]?[A-Z0-9]){11,30}|[0-9](?:[ -]?[0-9]){7,21})"

_SECRETS: Final = (
    (re.compile(r"(?s)-----BEGIN [^-\n]*PRIVATE KEY[^-\n]*-----.*?-----END [^-\n]*PRIVATE KEY[^-\n]*-----"), SECRET),
    (re.compile(r"(?i)((?a:\b)[a-z][a-z0-9+.-]*://[^\s:/@]+:)[^\s@/]+(@)"), r"\1" + SECRET + r"\2"),
    (
        re.compile(r"(?im)(authorization[\"']?\s*[:=：]\s*)(?:(?:basic|bearer|token|digest)\s+)?" + _VALUE),
        r"\1" + SECRET,
    ),
    (
        re.compile(
            rf"(?im)((?:{_NAMED})[\w.-]{{0,40}}[\"']?\s*(?!://[^\s:/@]+:{re.escape(SECRET)}@)[:=：]\s*)" + _VALUE
        ),
        r"\1" + SECRET,
    ),
    (
        re.compile(
            rf"(?im)((?:{_BANK_NAMED})[\"']?[ \t]*(?:[（(][^()（）\r\n]{{1,64}}[）)][ \t]*)?[:=：]?\s*){_BANK_VALUE}"
        ),
        r"\1" + SECRET,
    ),
    (
        re.compile(
            rf"(?:\bsk-(?:{_SK_BODY}{_BEFORE_HAN_PROSE}|{_SK_BODY})"
            r"|\b(?:xai-|gsk_|hf_|glpat-|GOCSPX-|xapp-|ntn_|secret_|lin_api_)[A-Za-z0-9_-]{16,}"
            r"|\b(?:ya29\.|1//)[A-Za-z0-9_~/-][A-Za-z0-9_~./-]{15,}"
            r"|apersona_(?:token|at|rt|cs)_[A-Za-z0-9_-]+"
            rf"|(?i:\bBearer)(?u:\s+)(?:{_BEARER_BODY}{_BEFORE_HAN_PROSE}|{_BEARER_BODY})"
            r"|\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"
            r"|\bgh[pousr]_[A-Za-z0-9]{20,}|\bgithub_pat_[A-Za-z0-9_]{20,}"
            r"|\bxox[abpr]-[A-Za-z0-9-]{10,}"
            r"|\b(?:sk|rk)_(?:live|test)_[A-Za-z0-9]{10,}"
            r"|\bAIza[0-9A-Za-z_-]{35}"
            r"|\beyJ[A-Za-z0-9_-]{5,}\.[A-Za-z0-9_-]{5,}\.[A-Za-z0-9_-]{5,})",
            re.ASCII,
        ),
        SECRET,
    ),
)

SECRET_KEY: Final = re.compile(
    r"(?i)passw(?:or)?d|secret|token|api[_-]?key|credential|private[_-]?key|auth(?!or(?!i[sz]))"
)

_CARD: Final = re.compile(r"(?<![A-Za-z0-9])[0-9](?:[ -]?[0-9]){12,18}(?![A-Za-z0-9])")
_TW_ID: Final = re.compile(r"\b[A-Za-z][12][0-9]{8}\b", re.ASCII)
_IBAN: Final = re.compile(r"\b[A-Z]{2}[0-9]{2}(?:[ -]?[A-Z0-9]){11,30}\b", re.ASCII)


def _iban(match: re.Match[str]) -> str:
    raw = re.sub(r"[ -]", "", match[0])
    if not (15 <= len(raw) <= 34):
        return match[0]
    rearranged = raw[4:] + raw[:4]
    expanded = "".join(str(ord(ch) - 55) if ch.isalpha() else ch for ch in rearranged)
    return SECRET if int(expanded) % 97 == 1 else match[0]


def _card(match: re.Match[str]) -> str:
    digits = [int(c) for c in match[0] if c.isdigit()]
    if digits[0] == 0 or len(set(digits)) == 1:
        return match[0]
    total = sum((2 * d if d < 5 else 2 * d - 9) if i % 2 else d for i, d in enumerate(reversed(digits)))
    return SECRET if total % 10 == 0 else match[0]


def _tw_id(match: re.Match[str]) -> str:
    raw = match[0]
    region = 10 + "ABCDEFGHJKLMNPQRSTUVXYWZIO".index(raw[0].upper())
    total = region // 10 + 9 * (region % 10) + sum(int(c) * (8 - i) for i, c in enumerate(raw[1:9])) + int(raw[9])
    return SECRET if total % 10 == 0 else raw


def redact_secrets(text: str) -> str:
    """Recognised credential shapes, credit cards, bank accounts, IBANs, and Taiwan IDs become SECRET."""
    for pattern, replacement in _SECRETS:
        text = pattern.sub(replacement, text)
    return _IBAN.sub(_iban, _TW_ID.sub(_tw_id, _CARD.sub(_card, text)))


def redact_json(value: object, mask: Callable[[str], str] = redact_secrets) -> object:
    """A JSON value with every string masked and every secret-named key replaced by SECRET."""
    if isinstance(value, str):
        return mask(value)
    if isinstance(value, list):
        return [redact_json(v, mask) for v in cast("list[object]", value)]
    if isinstance(value, dict):
        return {
            k: SECRET if SECRET_KEY.search(k) else redact_json(v, mask)
            for k, v in cast("dict[str, object]", value).items()
        }
    return value

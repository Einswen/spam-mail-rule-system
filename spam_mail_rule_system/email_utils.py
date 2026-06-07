from __future__ import annotations

from dataclasses import dataclass
from email import policy
from email.header import decode_header, make_header
from email.parser import Parser


@dataclass
class ParsedEmail:
    subject: str
    sender: str
    body: str


def parse_raw_email(raw_text: str) -> ParsedEmail:
    raw_text = raw_text.strip()
    if not raw_text:
        return ParsedEmail(subject="", sender="", body="")

    message = Parser(policy=policy.default).parsestr(raw_text)
    subject = _decode_header_value(message.get("Subject", ""))
    sender = _decode_header_value(message.get("From", ""))
    body = _extract_body(message)

    if subject or sender or body:
        return ParsedEmail(subject=subject.strip(), sender=sender.strip(), body=body.strip())

    # Fallback for partially formatted raw text.
    lines = raw_text.splitlines()
    extracted_subject = ""
    extracted_sender = ""
    body_lines: list[str] = []
    in_body = False
    for line in lines:
        stripped = line.strip()
        lower = stripped.lower()
        if lower.startswith("subject:"):
            extracted_subject = stripped.split(":", maxsplit=1)[1].strip()
            continue
        if lower.startswith("from:"):
            extracted_sender = stripped.split(":", maxsplit=1)[1].strip()
            continue
        if stripped == "":
            in_body = True
            continue
        if in_body:
            body_lines.append(line)
    return ParsedEmail(
        subject=extracted_subject,
        sender=extracted_sender,
        body="\n".join(body_lines).strip(),
    )


def _decode_header_value(value: str) -> str:
    if not value:
        return ""
    try:
        return str(make_header(decode_header(value)))
    except Exception:
        return value


def _extract_body(message) -> str:
    if message.is_multipart():
        parts: list[str] = []
        for part in message.walk():
            content_type = part.get_content_type()
            content_disposition = str(part.get("Content-Disposition", ""))
            if content_type == "text/plain" and "attachment" not in content_disposition:
                try:
                    parts.append(_normalize_text_content(part.get_content()))
                except Exception:
                    continue
        return "\n".join(part for part in parts if part).strip()

    try:
        content = message.get_content()
        return _normalize_text_content(content) if isinstance(content, str) else ""
    except Exception:
        return ""


def _normalize_text_content(content: str) -> str:
    if "\\u" in content:
        try:
            return content.encode("utf-8").decode("unicode_escape")
        except Exception:
            return content
    return content

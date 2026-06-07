from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import urlparse


PROMO_WORDS = (
    "免费",
    "优惠",
    "折扣",
    "中奖",
    "返现",
    "限时",
    "点击领取",
    "礼包",
    "大礼",
    "神秘大礼",
    "预约",
    "献礼",
    "赚大钱",
    "free",
    "winner",
    "discount",
    "offer",
    "bonus",
)
SHOPPING_PROMO_WORDS = (
    "领券",
    "优惠券",
    "满减",
    "折上折",
    "会员日",
    "上新",
    "新品",
    "秒杀",
    "预售",
    "包邮",
    "直播间",
    "种草",
    "爆款",
    "下单",
    "抢购",
    "到手价",
    "立减",
    "加购",
    "shop now",
    "new arrivals",
    "coupon",
)
MARKETING_CTA_WORDS = (
    "立即选购",
    "查看详情",
    "去下单",
    "立即购买",
    "点击购买",
    "点击查看",
    "立即抢购",
    "前往购买",
    "去看看",
    "了解更多",
    "shop now",
    "buy now",
    "learn more",
    "view more",
)
UNSUBSCRIBE_WORDS = (
    "退订",
    "取消订阅",
    "不再接收",
    "邮件偏好",
    "订阅设置",
    "unsubscribe",
    "opt out",
    "email preferences",
)
URGENT_WORDS = (
    "立即",
    "马上",
    "紧急",
    "最后机会",
    "今天截止",
    "账户冻结",
    "异常登录",
    "urgent",
    "immediately",
    "suspended",
    "verify now",
)
SENSITIVE_WORDS = (
    "密码",
    "验证码",
    "银行卡",
    "身份证",
    "登录验证",
    "验证账户",
    "verify your account",
    "reset password",
)
LOTTERY_WORDS = (
    "中奖",
    "彩票",
    "遗产",
    "继承",
    "海外汇款",
    "lottery",
    "inheritance",
)
PAYMENT_WORDS = (
    "立即付款",
    "立刻转账",
    "支付",
    "充值",
    "付款",
    "汇款",
    "transfer",
    "payment",
)
BUSINESS_WORDS = (
    "项目",
    "会议",
    "课程",
    "老师",
    "作业",
    "实验",
    "报告",
    "答辩",
    "schedule",
    "meeting",
    "assignment",
    "project",
)
GENERIC_RECIPIENT_PATTERNS = (
    "尊敬的用户",
    "尊敬的客户",
    "亲爱的用户",
    "dear user",
    "dear customer",
    "dear member",
)
SHORT_URL_MARKERS = ("bit.ly", "tinyurl", "t.cn", "goo.gl", "ow.ly")
RISKY_TLDS = (".top", ".xyz", ".ru", ".click", ".loan", ".work", ".shop")
OFFICIAL_BRANDS = (
    "bank",
    "paypal",
    "apple",
    "microsoft",
    "amazon",
    "alipay",
    "taobao",
    "steam",
    "pubg",
)
BRAND_IMPERSONATION_MARKERS = ("steam", "pubg", "paypal", "apple", "microsoft", "alipay", "taobao")

URL_RE = re.compile(r"https?://[^\s)>\"]+|www\.[^\s)>\"]+", re.IGNORECASE)
ATTACHMENT_RE = re.compile(r"\.(exe|scr|bat|cmd|js|vbs|zip|rar)\b", re.IGNORECASE)
EMAIL_RE = re.compile(r"([A-Za-z0-9._%+-]+)@([A-Za-z0-9.-]+\.[A-Za-z]{2,})")
EXPLICIT_AD_RE = re.compile(
    r"(^|\s|[\[(【（])(?:广告|推广|促销|ad|ads)([\])】）]|\b|$)",
    re.IGNORECASE,
)


@dataclass
class ExtractedEvidence:
    facts: set[str]
    notes: list[str]


def extract_evidence(subject: str, body: str, sender: str) -> ExtractedEvidence:
    subject_text = subject.strip()
    body_text = body.strip()
    sender_text = sender.strip()
    combined = f"{subject_text}\n{body_text}".lower()
    facts: set[str] = set()
    notes: list[str] = []

    if _contains_any(combined, PROMO_WORDS):
        facts.add("promotional_words")
        notes.append("检测到促销、中奖或诱导点击词汇。")

    if EXPLICIT_AD_RE.search(subject_text):
        facts.add("explicit_ad_label")
        notes.append("主题中检测到明确广告标识。")

    if _contains_any(combined, SHOPPING_PROMO_WORDS):
        facts.add("shopping_promo_words")
        notes.append("检测到现代电商促销词。")

    if _contains_any(combined, MARKETING_CTA_WORDS):
        facts.add("marketing_cta")
        notes.append("检测到明显的营销行动引导语。")

    if _contains_any(combined, UNSUBSCRIBE_WORDS):
        facts.add("unsubscribe_hint")
        notes.append("检测到退订或邮件偏好提示，疑似群发营销邮件。")

    if _contains_any(combined, URGENT_WORDS):
        facts.add("urgent_words")
        notes.append("检测到紧急催促语句。")

    if _contains_any(combined, SENSITIVE_WORDS):
        facts.add("asks_personal_info")
        notes.append("检测到索要密码、验证码或账户验证相关表达。")

    if _contains_any(combined, LOTTERY_WORDS):
        facts.add("lottery_words")
        notes.append("检测到中奖、遗产等典型诈骗词。")

    if _contains_any(combined, PAYMENT_WORDS):
        facts.add("payment_request")
        notes.append("检测到付款、转账或充值请求。")

    urls = URL_RE.findall(body_text)
    if len(urls) >= 2:
        facts.add("many_links")
        notes.append(f"正文中识别到 {len(urls)} 个链接。")
    elif len(urls) == 1 and len(body_text.split()) < 30:
        facts.add("html_only_message")
        notes.append("正文很短且包含链接，结构较为可疑。")

    suspicious_url_domains = []
    for url in urls:
        domain = _extract_url_domain(url)
        if not domain:
            continue
        if _looks_like_brand_impersonation_domain(domain):
            facts.add("suspicious_link_domain")
            facts.add("brand_impersonation")
            suspicious_url_domains.append(domain)
        if EMAIL_RE.search(url):
            facts.add("link_contains_email_address")

    if suspicious_url_domains:
        unique_domains = "、".join(sorted(set(suspicious_url_domains)))
        notes.append(f"链接域名 {unique_domains} 疑似伪装常见品牌或游戏平台。")

    if "link_contains_email_address" in facts:
        notes.append("链接中包含邮箱地址参数，可能用于追踪或定向诱导。")

    if any(marker in combined for marker in SHORT_URL_MARKERS):
        facts.add("shortened_url")
        notes.append("检测到短链接服务。")

    if ATTACHMENT_RE.search(combined):
        facts.add("suspicious_attachment")
        notes.append("检测到高风险附件扩展名提示。")

    exclamation_count = subject_text.count("!") + subject_text.count("！")
    exclamation_count += body_text.count("!") + body_text.count("！")
    if exclamation_count >= 3:
        facts.add("too_many_exclamations")
        notes.append("感叹号数量较多，语气偏夸张。")

    if _is_uppercase_subject(subject_text):
        facts.add("uppercase_subject")
        notes.append("主题存在大量英文大写。")

    if _contains_any(combined, GENERIC_RECIPIENT_PATTERNS):
        facts.add("unknown_recipient")
        notes.append("称呼较泛化，没有明确收件人身份。")

    sender_match = EMAIL_RE.search(sender_text)
    if sender_match:
        domain = sender_match.group(2).lower()
        if (
            any(domain.endswith(tld) for tld in RISKY_TLDS)
            or domain.count("-") >= 2
            or _looks_like_brand_impersonation_domain(domain)
        ):
            facts.add("suspicious_sender_domain")
            notes.append(f"发件域名 {domain} 呈现高风险特征。")

        if _looks_like_brand_impersonation_domain(domain):
            facts.add("brand_impersonation")
            notes.append(f"发件域名 {domain} 疑似仿冒常见品牌或游戏平台。")

        display_name = sender_text.split("<", maxsplit=1)[0].strip().lower()
        if display_name and _looks_like_official_name(display_name) and not _brand_matches_domain(
            display_name, domain
        ):
            facts.add("mismatch_display_name")
            facts.add("suspicious_sender_domain")
            notes.append("显示名像官方机构，但域名不匹配。")
    elif sender_text:
        facts.add("suspicious_sender_domain")
        notes.append("发件人地址格式异常。")

    if _contains_any(combined, BUSINESS_WORDS):
        facts.add("clear_business_context")
        notes.append("检测到课程、项目或会议等真实业务语境。")

    if sender_match and _is_trusted_domain(sender_match.group(2).lower()):
        facts.add("trusted_sender")
        notes.append("发件域名属于常见可信教育或企业域名。")

    if not facts.intersection(
        {
            "promotional_words",
            "explicit_ad_label",
            "shopping_promo_words",
            "marketing_cta",
            "unsubscribe_hint",
            "urgent_words",
            "asks_personal_info",
            "lottery_words",
            "payment_request",
            "many_links",
            "suspicious_link_domain",
            "link_contains_email_address",
            "brand_impersonation",
            "shortened_url",
            "suspicious_attachment",
        }
    ):
        facts.add("no_risk_words")
        notes.append("未检测到显著高风险关键词。")

    return ExtractedEvidence(facts=facts, notes=notes)


def _contains_any(text: str, patterns: tuple[str, ...]) -> bool:
    return any(pattern.lower() in text for pattern in patterns)


def _extract_url_domain(url: str) -> str:
    candidate = url if "://" in url else f"http://{url}"
    parsed = urlparse(candidate)
    return parsed.netloc.lower().split("@")[-1].split(":")[0]


def _looks_like_brand_impersonation_domain(domain: str) -> bool:
    domain = domain.lower().strip(".")
    host_parts = domain.split(".")
    if len(host_parts) < 2:
        return False
    name = host_parts[-2]
    tld = f".{host_parts[-1]}"
    compact_name = re.sub(r"[^a-z0-9]", "", name)
    has_brand = any(marker in compact_name for marker in BRAND_IMPERSONATION_MARKERS)
    if not has_brand and "stea" in compact_name and "pubg" in compact_name:
        has_brand = True
    if not has_brand:
        return False
    return (
        tld in RISKY_TLDS
        or "-" in name
        or any(compact_name.count(marker) >= 2 for marker in BRAND_IMPERSONATION_MARKERS)
        or bool(re.search(r"\d", name))
    )


def _is_uppercase_subject(subject: str) -> bool:
    letters = [char for char in subject if char.isalpha()]
    if len(letters) < 6:
        return False
    uppercase_letters = [char for char in letters if char.isupper()]
    return len(uppercase_letters) / len(letters) >= 0.7


def _looks_like_official_name(display_name: str) -> bool:
    return any(brand in display_name for brand in OFFICIAL_BRANDS)


def _brand_matches_domain(display_name: str, domain: str) -> bool:
    return any(brand in display_name and brand in domain for brand in OFFICIAL_BRANDS)


def _is_trusted_domain(domain: str) -> bool:
    return domain.endswith(".edu.cn") or domain.endswith(".edu") or domain.endswith(".org")

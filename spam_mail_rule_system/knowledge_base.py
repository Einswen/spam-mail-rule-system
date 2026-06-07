from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Fact:
    key: str
    label: str
    predicate: str
    description: str
    category: str


@dataclass(frozen=True)
class Rule:
    rule_id: str
    premises: tuple[str, ...]
    conclusion: str
    predicate_form: str
    description: str


EVIDENCE_FACTS: dict[str, Fact] = {
    "promotional_words": Fact(
        key="promotional_words",
        label="包含促销/赠送/中奖等营销词",
        predicate="has_promo_words(email)",
        description="邮件出现免费、优惠、中奖、返现、限时等促销或诱导词汇。",
        category="内容特征",
    ),
    "explicit_ad_label": Fact(
        key="explicit_ad_label",
        label="主题含有广告标识",
        predicate="explicit_ad_label(email)",
        description="邮件主题明确标记为（广告）、[广告]、AD、推广等营销标签。",
        category="内容特征",
    ),
    "shopping_promo_words": Fact(
        key="shopping_promo_words",
        label="包含现代电商促销词",
        predicate="shopping_promo_words(email)",
        description="邮件出现领券、满减、上新、会员日、秒杀、下单等现代营销表达。",
        category="内容特征",
    ),
    "marketing_cta": Fact(
        key="marketing_cta",
        label="包含明显营销行动引导",
        predicate="marketing_cta(email)",
        description="邮件出现立即选购、查看详情、去下单、点击购买等营销行动号召。",
        category="内容特征",
    ),
    "unsubscribe_hint": Fact(
        key="unsubscribe_hint",
        label="包含退订/邮件偏好提示",
        predicate="unsubscribe_hint(email)",
        description="邮件包含退订、取消订阅、邮件偏好设置等群发营销常见尾注。",
        category="内容特征",
    ),
    "urgent_words": Fact(
        key="urgent_words",
        label="包含紧急催促词",
        predicate="has_urgent_words(email)",
        description="邮件出现立即处理、账户冻结、马上点击、最后机会等催促性表达。",
        category="内容特征",
    ),
    "asks_personal_info": Fact(
        key="asks_personal_info",
        label="索要密码/验证码/银行卡等敏感信息",
        predicate="asks_sensitive_info(email)",
        description="邮件诱导提供密码、验证码、银行卡、身份证号等敏感数据。",
        category="安全特征",
    ),
    "suspicious_sender_domain": Fact(
        key="suspicious_sender_domain",
        label="发件域名可疑",
        predicate="suspicious_sender_domain(email)",
        description="发件域名异常、乱码、伪装官方机构或来自高风险后缀。",
        category="发件人特征",
    ),
    "many_links": Fact(
        key="many_links",
        label="邮件中链接较多",
        predicate="has_many_links(email)",
        description="正文中出现多个网址，可能引导用户跳转到外部页面。",
        category="链接特征",
    ),
    "shortened_url": Fact(
        key="shortened_url",
        label="包含短链接",
        predicate="has_shortened_url(email)",
        description="使用 bit.ly、t.cn、tinyurl 等短链接掩盖真实地址。",
        category="链接特征",
    ),
    "suspicious_link_domain": Fact(
        key="suspicious_link_domain",
        label="链接域名可疑",
        predicate="suspicious_link_domain(email)",
        description="正文链接使用高风险后缀、仿冒品牌域名或异常组合域名。",
        category="链接特征",
    ),
    "brand_impersonation": Fact(
        key="brand_impersonation",
        label="疑似仿冒品牌/游戏平台",
        predicate="brand_impersonation(email)",
        description="发件域名或链接域名疑似仿冒 Steam、PUBG、支付平台等常见品牌。",
        category="安全特征",
    ),
    "link_contains_email_address": Fact(
        key="link_contains_email_address",
        label="链接中携带邮箱地址",
        predicate="link_contains_email_address(email)",
        description="URL 中包含收件人邮箱等个人标识，可能用于追踪或定向欺骗。",
        category="链接特征",
    ),
    "suspicious_attachment": Fact(
        key="suspicious_attachment",
        label="含高风险附件提示",
        predicate="has_suspicious_attachment(email)",
        description="邮件提示下载可执行文件、脚本压缩包或未知附件。",
        category="安全特征",
    ),
    "too_many_exclamations": Fact(
        key="too_many_exclamations",
        label="语气夸张/感叹号过多",
        predicate="exaggerated_tone(email)",
        description="出现大量感叹号或明显夸张的煽动性表达。",
        category="格式特征",
    ),
    "uppercase_subject": Fact(
        key="uppercase_subject",
        label="主题大量大写",
        predicate="uppercase_subject(email)",
        description="邮件主题以连续英文大写构成，常见于广告和欺诈邮件。",
        category="格式特征",
    ),
    "unknown_recipient": Fact(
        key="unknown_recipient",
        label="称呼笼统",
        predicate="generic_recipient(email)",
        description="邮件使用“尊敬的用户”“Dear customer”等泛化称呼。",
        category="内容特征",
    ),
    "lottery_words": Fact(
        key="lottery_words",
        label="包含中奖/彩票/继承等诈骗词",
        predicate="lottery_or_inheritance_words(email)",
        description="邮件提到中奖、彩票、遗产继承、海外汇款等典型诈骗内容。",
        category="安全特征",
    ),
    "trusted_sender": Fact(
        key="trusted_sender",
        label="发件人可信",
        predicate="trusted_sender(email)",
        description="发件人来自已知联系人或可靠机构，且地址格式正常。",
        category="发件人特征",
    ),
    "clear_business_context": Fact(
        key="clear_business_context",
        label="内容与工作/学习场景高度相关",
        predicate="clear_business_context(email)",
        description="邮件主题与课程、项目、会议、作业等真实业务场景一致。",
        category="内容特征",
    ),
    "no_risk_words": Fact(
        key="no_risk_words",
        label="未出现明显风险词",
        predicate="no_risk_words(email)",
        description="正文中没有高频诱导、诈骗或钓鱼关键词。",
        category="内容特征",
    ),
    "mismatch_display_name": Fact(
        key="mismatch_display_name",
        label="显示名与真实域名不一致",
        predicate="display_name_mismatch(email)",
        description="显示为银行、学校等正规名称，但真实域名与其不匹配。",
        category="发件人特征",
    ),
    "payment_request": Fact(
        key="payment_request",
        label="要求立即付款/转账",
        predicate="requests_payment(email)",
        description="邮件要求立即支付、转账、充值或提供收款信息。",
        category="安全特征",
    ),
    "html_only_message": Fact(
        key="html_only_message",
        label="正文异常简陋或只有链接",
        predicate="html_only_message(email)",
        description="邮件缺少完整正文，常以单个按钮、图片或短句配链接出现。",
        category="格式特征",
    ),
}


INFERRED_FACTS: dict[str, Fact] = {
    "promotional_intent": Fact(
        key="promotional_intent",
        label="具有营销诱导倾向",
        predicate="promotional_intent(email)",
        description="邮件存在明显的促销、拉新或点击诱导意图。",
        category="中间结论",
    ),
    "format_risk": Fact(
        key="format_risk",
        label="格式风险较高",
        predicate="format_risk(email)",
        description="邮件在主题、标点或版式上具有典型垃圾邮件特征。",
        category="中间结论",
    ),
    "link_risk": Fact(
        key="link_risk",
        label="链接风险较高",
        predicate="link_risk(email)",
        description="邮件通过多个链接或短链接隐藏真实跳转目的地。",
        category="中间结论",
    ),
    "sender_risk": Fact(
        key="sender_risk",
        label="发件人身份可疑",
        predicate="sender_risk(email)",
        description="发件人域名、显示名或来源可信度较低。",
        category="中间结论",
    ),
    "phishing_intent": Fact(
        key="phishing_intent",
        label="存在钓鱼意图",
        predicate="phishing_intent(email)",
        description="邮件试图骗取敏感信息或诱导用户访问伪造页面。",
        category="中间结论",
    ),
    "financial_fraud_risk": Fact(
        key="financial_fraud_risk",
        label="存在资金诈骗风险",
        predicate="financial_fraud_risk(email)",
        description="邮件带有转账、付款、充值等可疑资金请求。",
        category="中间结论",
    ),
    "bulk_marketing_pattern": Fact(
        key="bulk_marketing_pattern",
        label="具有批量营销投递模式",
        predicate="bulk_marketing_pattern(email)",
        description="邮件具有广告标签、退订提示或明显群发式营销结构。",
        category="中间结论",
    ),
    "marketing_spam": Fact(
        key="marketing_spam",
        label="营销型垃圾邮件",
        predicate="marketing_spam(email)",
        description="邮件以广告、促销、抽奖等形式批量投递。",
        category="最终结论",
    ),
    "phishing_spam": Fact(
        key="phishing_spam",
        label="高风险钓鱼邮件",
        predicate="phishing_spam(email)",
        description="邮件同时具备钓鱼特征和较强的欺骗风险。",
        category="最终结论",
    ),
    "suspicious_email": Fact(
        key="suspicious_email",
        label="可疑邮件",
        predicate="suspicious_email(email)",
        description="邮件存在部分垃圾或攻击特征，但证据尚未达到高危级别。",
        category="最终结论",
    ),
    "spam": Fact(
        key="spam",
        label="垃圾邮件",
        predicate="spam(email)",
        description="邮件整体上符合垃圾邮件判定标准。",
        category="最终结论",
    ),
    "normal_mail": Fact(
        key="normal_mail",
        label="普通邮件",
        predicate="normal_mail(email)",
        description="邮件内容可信，未匹配到明显垃圾或钓鱼规则。",
        category="最终结论",
    ),
}


ALL_FACTS: dict[str, Fact] = {**EVIDENCE_FACTS, **INFERRED_FACTS}


RULES: tuple[Rule, ...] = (
    Rule(
        rule_id="R1",
        premises=("promotional_words",),
        conclusion="promotional_intent",
        predicate_form="has_promo_words(email) -> promotional_intent(email)",
        description="包含促销或中奖词，说明邮件具有营销诱导倾向。",
    ),
    Rule(
        rule_id="R1A",
        premises=("explicit_ad_label",),
        conclusion="promotional_intent",
        predicate_form="explicit_ad_label(email) -> promotional_intent(email)",
        description="主题直接标明广告，说明邮件具备明确营销属性。",
    ),
    Rule(
        rule_id="R1B",
        premises=("shopping_promo_words",),
        conclusion="promotional_intent",
        predicate_form="shopping_promo_words(email) -> promotional_intent(email)",
        description="出现现代电商促销词，可认定为营销导向邮件。",
    ),
    Rule(
        rule_id="R2",
        premises=("urgent_words", "too_many_exclamations"),
        conclusion="format_risk",
        predicate_form="has_urgent_words(email) ^ exaggerated_tone(email) -> format_risk(email)",
        description="紧迫催促加夸张语气，属于垃圾邮件常见格式模式。",
    ),
    Rule(
        rule_id="R3",
        premises=("many_links", "shortened_url"),
        conclusion="link_risk",
        predicate_form="has_many_links(email) ^ has_shortened_url(email) -> link_risk(email)",
        description="多个链接配合短链接，说明目标地址存在掩盖行为。",
    ),
    Rule(
        rule_id="R3A",
        premises=("suspicious_link_domain",),
        conclusion="link_risk",
        predicate_form="suspicious_link_domain(email) -> link_risk(email)",
        description="链接域名可疑时，即使只有一个链接也应判定存在跳转风险。",
    ),
    Rule(
        rule_id="R3B",
        premises=("link_contains_email_address", "suspicious_link_domain"),
        conclusion="link_risk",
        predicate_form="link_contains_email_address(email) ^ suspicious_link_domain(email) -> link_risk(email)",
        description="可疑链接携带邮箱等个人标识，说明链接具有追踪或定向欺骗风险。",
    ),
    Rule(
        rule_id="R4",
        premises=("suspicious_sender_domain",),
        conclusion="sender_risk",
        predicate_form="suspicious_sender_domain(email) -> sender_risk(email)",
        description="发件域名可疑时，发件人身份可信度下降。",
    ),
    Rule(
        rule_id="R5",
        premises=("mismatch_display_name", "suspicious_sender_domain"),
        conclusion="sender_risk",
        predicate_form="display_name_mismatch(email) ^ suspicious_sender_domain(email) -> sender_risk(email)",
        description="显示名与域名不一致且域名可疑，进一步增强身份伪装风险。",
    ),
    Rule(
        rule_id="R6",
        premises=("asks_personal_info", "sender_risk"),
        conclusion="phishing_intent",
        predicate_form="asks_sensitive_info(email) ^ sender_risk(email) -> phishing_intent(email)",
        description="可疑发件人索要敏感信息，可判定存在钓鱼意图。",
    ),
    Rule(
        rule_id="R6A",
        premises=("brand_impersonation", "link_risk"),
        conclusion="phishing_intent",
        predicate_form="brand_impersonation(email) ^ link_risk(email) -> phishing_intent(email)",
        description="仿冒品牌或游戏平台并引导访问高风险链接，可判定存在钓鱼意图。",
    ),
    Rule(
        rule_id="R6B",
        premises=("sender_risk", "link_risk", "promotional_intent"),
        conclusion="phishing_intent",
        predicate_form="sender_risk(email) ^ link_risk(email) ^ promotional_intent(email) -> phishing_intent(email)",
        description="可疑发件人配合高风险链接和奖励诱导，符合钓鱼邮件常见模式。",
    ),
    Rule(
        rule_id="R7",
        premises=("payment_request", "sender_risk"),
        conclusion="financial_fraud_risk",
        predicate_form="requests_payment(email) ^ sender_risk(email) -> financial_fraud_risk(email)",
        description="可疑发件人要求付款或转账，说明存在资金诈骗风险。",
    ),
    Rule(
        rule_id="R7A",
        premises=("unsubscribe_hint",),
        conclusion="bulk_marketing_pattern",
        predicate_form="unsubscribe_hint(email) -> bulk_marketing_pattern(email)",
        description="退订或邮件偏好提示通常说明邮件具有群发营销属性。",
    ),
    Rule(
        rule_id="R7B",
        premises=("explicit_ad_label", "many_links"),
        conclusion="bulk_marketing_pattern",
        predicate_form="explicit_ad_label(email) ^ has_many_links(email) -> bulk_marketing_pattern(email)",
        description="广告标识配合多个链接，符合批量营销邮件的常见结构。",
    ),
    Rule(
        rule_id="R8",
        premises=("promotional_intent", "link_risk"),
        conclusion="marketing_spam",
        predicate_form="promotional_intent(email) ^ link_risk(email) -> marketing_spam(email)",
        description="营销诱导叠加高风险链接，可识别为营销型垃圾邮件。",
    ),
    Rule(
        rule_id="R8A",
        premises=("promotional_intent", "many_links"),
        conclusion="marketing_spam",
        predicate_form="promotional_intent(email) ^ has_many_links(email) -> marketing_spam(email)",
        description="现代广告邮件常不使用短链接，但会通过多个跳转链接推广商品或活动。",
    ),
    Rule(
        rule_id="R8B",
        premises=("promotional_intent", "marketing_cta"),
        conclusion="marketing_spam",
        predicate_form="promotional_intent(email) ^ marketing_cta(email) -> marketing_spam(email)",
        description="营销意图叠加明显行动引导，可判定为广告型垃圾邮件。",
    ),
    Rule(
        rule_id="R8C",
        premises=("promotional_intent", "bulk_marketing_pattern"),
        conclusion="marketing_spam",
        predicate_form="promotional_intent(email) ^ bulk_marketing_pattern(email) -> marketing_spam(email)",
        description="如果邮件既有营销意图又有群发广告结构，可直接判定为营销垃圾邮件。",
    ),
    Rule(
        rule_id="R9",
        premises=("lottery_words", "unknown_recipient"),
        conclusion="marketing_spam",
        predicate_form="lottery_or_inheritance_words(email) ^ generic_recipient(email) -> marketing_spam(email)",
        description="中奖继承类诈骗常以泛化称呼群发，可视为垃圾营销/诈骗邮件。",
    ),
    Rule(
        rule_id="R10",
        premises=("phishing_intent", "link_risk"),
        conclusion="phishing_spam",
        predicate_form="phishing_intent(email) ^ link_risk(email) -> phishing_spam(email)",
        description="钓鱼意图结合高风险链接，说明邮件危险等级很高。",
    ),
    Rule(
        rule_id="R11",
        premises=("financial_fraud_risk", "urgent_words"),
        conclusion="phishing_spam",
        predicate_form="financial_fraud_risk(email) ^ has_urgent_words(email) -> phishing_spam(email)",
        description="资金诈骗配合紧急催促，多为高危钓鱼邮件。",
    ),
    Rule(
        rule_id="R12",
        premises=("suspicious_attachment", "sender_risk"),
        conclusion="suspicious_email",
        predicate_form="has_suspicious_attachment(email) ^ sender_risk(email) -> suspicious_email(email)",
        description="可疑发件人附带高风险附件，邮件应被标记为可疑。",
    ),
    Rule(
        rule_id="R13",
        premises=("marketing_spam",),
        conclusion="spam",
        predicate_form="marketing_spam(email) -> spam(email)",
        description="营销型垃圾邮件属于垃圾邮件的一种。",
    ),
    Rule(
        rule_id="R14",
        premises=("phishing_spam",),
        conclusion="spam",
        predicate_form="phishing_spam(email) -> spam(email)",
        description="高风险钓鱼邮件必然属于垃圾邮件。",
    ),
    Rule(
        rule_id="R15",
        premises=("format_risk", "promotional_intent"),
        conclusion="suspicious_email",
        predicate_form="format_risk(email) ^ promotional_intent(email) -> suspicious_email(email)",
        description="如果版式和内容都可疑，但证据不足以认定钓鱼，可先判为可疑邮件。",
    ),
    Rule(
        rule_id="R16",
        premises=("trusted_sender", "clear_business_context", "no_risk_words"),
        conclusion="normal_mail",
        predicate_form="trusted_sender(email) ^ clear_business_context(email) ^ no_risk_words(email) -> normal_mail(email)",
        description="可信发件人且内容符合真实业务场景，可判断为普通邮件。",
    ),
    Rule(
        rule_id="R17",
        premises=("suspicious_email", "asks_personal_info"),
        conclusion="spam",
        predicate_form="suspicious_email(email) ^ asks_sensitive_info(email) -> spam(email)",
        description="可疑邮件一旦继续索要敏感信息，基本可确认为垃圾邮件。",
    ),
    Rule(
        rule_id="R18",
        premises=("html_only_message", "link_risk"),
        conclusion="suspicious_email",
        predicate_form="html_only_message(email) ^ link_risk(email) -> suspicious_email(email)",
        description="正文异常简陋且伴随链接掩盖时，邮件风险明显上升。",
    ),
    Rule(
        rule_id="R19",
        premises=("uppercase_subject", "promotional_intent"),
        conclusion="format_risk",
        predicate_form="uppercase_subject(email) ^ promotional_intent(email) -> format_risk(email)",
        description="主题大写且带有营销诱导，是垃圾邮件常见的标题特征。",
    ),
)


FINAL_FACT_PRIORITY: tuple[str, ...] = (
    "phishing_spam",
    "spam",
    "marketing_spam",
    "suspicious_email",
    "normal_mail",
)

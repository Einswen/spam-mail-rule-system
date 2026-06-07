from __future__ import annotations

from dataclasses import dataclass

from .knowledge_base import ALL_FACTS, FINAL_FACT_PRIORITY, RULES, Rule


@dataclass
class InferenceResult:
    initial_facts: set[str]
    all_facts: set[str]
    fired_rules: list[Rule]
    derived_from: dict[str, Rule]
    final_conclusion: str
    partial_matches: list[tuple[Rule, tuple[str, ...]]]
    risk_score: int
    risk_level: str
    summary: str

    @property
    def final_label(self) -> str:
        return ALL_FACTS[self.final_conclusion].label


class ForwardChainingEngine:
    def __init__(self, rules: tuple[Rule, ...] = RULES) -> None:
        self.rules = rules

    def infer(self, facts: set[str]) -> InferenceResult:
        known_facts = set(facts)
        fired_rules: list[Rule] = []
        derived_from: dict[str, Rule] = {}

        changed = True
        while changed:
            changed = False
            for rule in self.rules:
                if rule.conclusion in known_facts:
                    continue
                if set(rule.premises).issubset(known_facts):
                    known_facts.add(rule.conclusion)
                    fired_rules.append(rule)
                    derived_from[rule.conclusion] = rule
                    changed = True

        final_conclusion = self._pick_final_conclusion(known_facts)
        partial_matches = self._closest_rules(known_facts, limit=5)
        risk_score = self._calculate_risk_score(
            initial_facts=facts,
            all_facts=known_facts,
            fired_rules=fired_rules,
            final_conclusion=final_conclusion,
        )
        risk_level = self._risk_level_from_score(risk_score, final_conclusion)
        return InferenceResult(
            initial_facts=set(facts),
            all_facts=known_facts,
            fired_rules=fired_rules,
            derived_from=derived_from,
            final_conclusion=final_conclusion,
            partial_matches=partial_matches,
            risk_score=risk_score,
            risk_level=risk_level,
            summary=self._build_summary(final_conclusion, risk_score, risk_level),
        )

    def _pick_final_conclusion(self, facts: set[str]) -> str:
        for fact_key in FINAL_FACT_PRIORITY:
            if fact_key in facts:
                return fact_key
        if facts & {
            "promotional_words",
            "explicit_ad_label",
            "shopping_promo_words",
            "marketing_cta",
            "unsubscribe_hint",
            "urgent_words",
            "asks_personal_info",
            "suspicious_sender_domain",
            "many_links",
            "shortened_url",
            "suspicious_attachment",
            "payment_request",
            "lottery_words",
        }:
            return "suspicious_email"
        return "normal_mail"

    def _closest_rules(
        self, facts: set[str], limit: int = 5
    ) -> list[tuple[Rule, tuple[str, ...]]]:
        candidates: list[tuple[int, Rule, tuple[str, ...]]] = []
        for rule in self.rules:
            if rule.conclusion in facts:
                continue
            missing = tuple(premise for premise in rule.premises if premise not in facts)
            matched = len(rule.premises) - len(missing)
            if matched == 0:
                continue
            candidates.append((matched, rule, missing))
        candidates.sort(key=lambda item: (-item[0], len(item[2]), item[1].rule_id))
        return [(rule, missing) for _, rule, missing in candidates[:limit]]

    def _calculate_risk_score(
        self,
        initial_facts: set[str],
        all_facts: set[str],
        fired_rules: list[Rule],
        final_conclusion: str,
    ) -> int:
        evidence_weights = {
            "explicit_ad_label": 16,
            "shopping_promo_words": 14,
            "marketing_cta": 10,
            "unsubscribe_hint": 14,
            "promotional_words": 12,
            "urgent_words": 10,
            "asks_personal_info": 22,
            "suspicious_sender_domain": 18,
            "many_links": 10,
            "shortened_url": 14,
            "suspicious_attachment": 20,
            "payment_request": 18,
            "lottery_words": 18,
            "mismatch_display_name": 20,
            "html_only_message": 8,
            "suspicious_link_domain": 22,
            "brand_impersonation": 24,
            "link_contains_email_address": 10,
        }
        conclusion_bonus = {
            "marketing_spam": 15,
            "phishing_spam": 32,
            "spam": 20,
            "suspicious_email": 10,
            "normal_mail": -20,
        }
        score = sum(evidence_weights.get(fact, 0) for fact in initial_facts)
        score += min(len(fired_rules) * 4, 20)
        score += conclusion_bonus.get(final_conclusion, 0)
        if "trusted_sender" in all_facts:
            score -= 10
        if "clear_business_context" in all_facts:
            score -= 6
        if "no_risk_words" in all_facts:
            score -= 8
        return max(0, min(100, score))

    def _risk_level_from_score(self, score: int, final_conclusion: str) -> str:
        if final_conclusion == "normal_mail" and score <= 20:
            return "低风险"
        if score >= 75:
            return "高风险"
        if score >= 40:
            return "中风险"
        return "低风险"

    def _build_summary(self, final_conclusion: str, score: int, risk_level: str) -> str:
        label = ALL_FACTS[final_conclusion].label
        return f"{label}，风险评分 {score}/100，当前为{risk_level}。"

    def build_explanation(self, result: InferenceResult) -> list[str]:
        lines: list[str] = []
        lines.append(f"风险等级：{result.risk_level}")
        lines.append(f"风险评分：{result.risk_score}/100")
        if result.initial_facts:
            initial_fact_labels = "、".join(
                ALL_FACTS[fact].label for fact in sorted(result.initial_facts)
            )
            lines.append(f"初始证据：{initial_fact_labels}")
        else:
            lines.append("初始证据为空，系统只能给出保守判断。")

        if result.fired_rules:
            lines.append("推理过程：")
            for rule in result.fired_rules:
                premise_labels = "、".join(ALL_FACTS[p].label for p in rule.premises)
                conclusion_label = ALL_FACTS[rule.conclusion].label
                lines.append(
                    f"{rule.rule_id}: 由 [{premise_labels}] 推出 [{conclusion_label}]。"
                )
        else:
            lines.append("没有规则被触发。")

        lines.append(f"最终结论：{ALL_FACTS[result.final_conclusion].label}")
        lines.append(f"结论说明：{ALL_FACTS[result.final_conclusion].description}")
        lines.append(f"结论摘要：{result.summary}")

        if result.partial_matches:
            lines.append("最接近但未完全满足的规则：")
            for rule, missing in result.partial_matches:
                missing_labels = "、".join(ALL_FACTS[f].label for f in missing)
                lines.append(f"{rule.rule_id}: 还缺少 [{missing_labels}]。")

        return lines

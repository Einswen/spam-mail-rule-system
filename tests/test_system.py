import unittest

from spam_mail_rule_system.email_utils import parse_raw_email
from spam_mail_rule_system.feature_extractor import extract_evidence
from spam_mail_rule_system.inference_engine import ForwardChainingEngine


class SpamSystemTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = ForwardChainingEngine()

    def test_marketing_spam_case(self) -> None:
        evidence = extract_evidence(
            "FREE GIFT!!! 限时领取你的中奖礼包",
            "尊敬的用户，立即点击 https://bit.ly/test 和 https://promo.top/claim",
            "promo@promo-lucky.top",
        )
        result = self.engine.infer(evidence.facts)
        self.assertIn(result.final_conclusion, {"phishing_spam", "spam", "marketing_spam"})

    def test_normal_mail_case(self) -> None:
        evidence = extract_evidence(
            "人工智能实验安排",
            "本周课程实验安排如下，请按时到机房提交作业初稿。",
            "ta@cs.edu.cn",
        )
        result = self.engine.infer(evidence.facts)
        self.assertEqual(result.final_conclusion, "normal_mail")

    def test_phishing_case(self) -> None:
        evidence = extract_evidence(
            "账户异常，请立即验证",
            "Dear customer，请在24小时内验证账户并填写验证码。https://bit.ly/check https://bank.xyz/login",
            "notice@secure-bank-alert.xyz",
        )
        result = self.engine.infer(evidence.facts)
        self.assertIn(result.final_conclusion, {"phishing_spam", "spam"})

    def test_explicit_ad_subject_case(self) -> None:
        evidence = extract_evidence(
            "（广告）618会员日上新专场",
            "立即选购本周新品，点击查看详情。若不想继续接收，请点击退订。",
            "brand@news.example.com",
        )
        result = self.engine.infer(evidence.facts)
        self.assertIn("explicit_ad_label", evidence.facts)
        self.assertEqual(result.final_conclusion, "spam")

    def test_modern_marketing_mail_case(self) -> None:
        evidence = extract_evidence(
            "618会员日专享：新品上新 领券立减",
            "本周上新，领券后到手价更低。查看详情：https://brand.com/a https://brand.com/b",
            "market@brand-mail.com",
        )
        result = self.engine.infer(evidence.facts)
        self.assertIn(result.final_conclusion, {"marketing_spam", "spam"})

    def test_brand_impersonation_phishing_case(self) -> None:
        evidence = extract_evidence(
            "绝地伞兵征程开启<2267813303>",
            "绝地伞兵征程开启\n\n预约即可获得神秘大礼\n\n地 址>> http://www.steam-steam.shop?2267813303@qq.com",
            "老兵献礼<2018-inoo><til@pubgstea-ma11.com>",
        )
        result = self.engine.infer(evidence.facts)
        self.assertIn("brand_impersonation", evidence.facts)
        self.assertIn("suspicious_link_domain", evidence.facts)
        self.assertEqual(result.final_conclusion, "phishing_spam")
        self.assertIn("phishing_spam", result.all_facts)
        self.assertEqual(result.risk_level, "高风险")

    def test_raw_email_parse(self) -> None:
        raw = (
            "From: Brand Team <brand@example.com>\n"
            "Subject: （广告）618会员日上新专场\n"
            "\n"
            "立即选购本周新品，查看详情并可随时退订。"
        )
        parsed = parse_raw_email(raw)
        self.assertEqual(parsed.sender, "Brand Team <brand@example.com>")
        self.assertEqual(parsed.subject, "（广告）618会员日上新专场")
        self.assertIn("立即选购", parsed.body)

    def test_risk_score_exists(self) -> None:
        evidence = extract_evidence(
            "（广告）618会员日上新专场",
            "立即选购本周新品，点击查看详情。若不想继续接收，请点击退订。",
            "brand@news.example.com",
        )
        result = self.engine.infer(evidence.facts)
        self.assertGreaterEqual(result.risk_score, 40)
        self.assertIn(result.risk_level, {"低风险", "中风险", "高风险"})


if __name__ == "__main__":
    unittest.main()

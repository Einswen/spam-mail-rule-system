DEMO_CASES = {
    "营销垃圾邮件": {
        "subject": "FREE GIFT!!! 限时领取你的中奖礼包",
        "sender": "Promo Team <winner@promo-lucky.top>",
        "body": (
            "尊敬的用户，您已中奖！请立即点击以下链接领取免费礼包！\n"
            "https://bit.ly/free-gift\n"
            "https://promo-lucky.top/claim\n"
            "最后机会！！！"
        ),
    },
    "高风险钓鱼邮件": {
        "subject": "账户异常，请立即验证",
        "sender": "Bank Service <notice@secure-bank-alert.xyz>",
        "body": (
            "Dear customer，您的账户存在异常登录。\n"
            "请在24小时内完成验证，并提交验证码和银行卡信息。\n"
            "https://bit.ly/account-check\n"
            "https://secure-bank-alert.xyz/login"
        ),
    },
    "正常邮件": {
        "subject": "人工智能课程实验安排通知",
        "sender": "课程助教 <ta@cs.edu.cn>",
        "body": (
            "同学你好，本周四下午进行人工智能导论实验课。\n"
            "请携带上机作业初稿，并按课程群通知完成准备。\n"
            "如需请假，请提前向老师说明。"
        ),
    },
}

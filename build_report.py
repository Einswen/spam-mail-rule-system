from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
DELIVERABLES = ROOT / "deliverables"
DOCX_PATH = DELIVERABLES / "基于产生式系统的垃圾邮件识别系统报告.docx"
ARCH_IMG_PATH = DELIVERABLES / "system_architecture.png"
FLOW_IMG_PATH = DELIVERABLES / "modern_ad_reasoning.png"

TITLE = "基于产生式系统的垃圾邮件识别系统设计与实现"

ABSTRACT = (
    "本文设计并实现了一个基于产生式系统的垃圾邮件识别程序。系统采用 Python "
    "语言开发，以一阶谓词逻辑风格的事实和规则作为知识表示方式，通过正向推理实现对营销广告邮件、"
    "高风险钓鱼邮件和普通邮件的初步分类。系统将知识库、特征提取模块、推理机和图形交互界面分离，"
    "既支持用户手工输入证据，也支持自动从邮件主题、正文和发件人中提取特征。针对现代广告邮件不再频繁"
    "使用“中奖”等旧式词汇的特点，系统额外引入了“（广告）”标识、会员日、退订提示等特征规则。实验结果表明，该系统能够较好地识别典型营销"
    "垃圾邮件和高风险钓鱼邮件，并对正常业务邮件给出合理判断。"
)

KEYWORDS = "关键词：产生式系统；垃圾邮件识别；正向推理；知识库；Python"

SECTIONS = [
    (
        "1 研究背景和目的",
        [
            (
                "1.1 研究背景",
                [
                    "电子邮件仍然是办公、学习和商业营销中的重要沟通渠道，但它也长期面临垃圾邮件问题。所谓垃圾邮件，不仅包括传统意义上的诈骗和钓鱼邮件，也包括大量未经用户主动请求的广告、活动推广和批量营销通知。这类邮件会干扰用户的正常阅读体验，浪费时间和注意力，严重时还可能诱导用户访问陌生站点或泄露个人隐私信息。",
                    "过去很多垃圾邮件会直接出现“中奖”“免费领取”等词汇，但现代广告邮件的表达方式已经更加日常化，例如“会员日”“新品上新”“领券立减”“查看详情”等。如果识别系统仍然只依赖旧式诈骗词汇，就容易出现漏判，因此本课题需要设计一套更贴近现实邮件场景的小型识别系统。",
                ],
            ),
            (
                "1.2 研究目的",
                [
                    "本课题以“垃圾邮件识别”为应用背景，按照《人工智能导论》课程中“设计一个产生式系统”的要求，完成一个基于规则推理的教学型软件系统。系统采用 Python 语言实现，使用一阶谓词逻辑风格的事实与规则作为知识表示方式，并通过正向推理机完成分类判断。",
                    "本系统的目标主要有三点：验证产生式系统在分类任务中的适用性；通过“知识库与推理机分离”的方式提升系统可维护性；增强系统的教学演示价值和可解释性，使其不仅输出结论，还能展示证据与规则触发过程。",
                ],
            ),
        ],
    ),
    (
        "2 系统总体设计",
        [
            (
                "2.1 总体思路",
                [
                    "本系统采用“邮件输入层 + 特征提取层 + 综合数据库 + 规则推理层 + 结果展示层”的总体结构。用户可以输入邮件主题、发件人和正文，也可以直接载入示例邮件。系统首先对文本进行规则匹配，识别其中是否存在广告标识、退订提示、短链接、可疑域名、敏感信息索取等基础证据。自动识别出的证据与用户手工勾选的证据共同构成综合数据库中的初始事实集合。",
                    "随后，推理机按照知识库中的产生式规则做正向推理。当某条规则的前提条件全部满足时，就将该规则的结论加入事实集合，直到不再产生新的事实。最终系统输出“营销型垃圾邮件”“高风险钓鱼邮件”“垃圾邮件”“可疑邮件”或“普通邮件”等结论。",
                ],
            ),
            (
                "2.2 系统模块划分",
                [
                    "系统主要由四个模块构成。第一，知识库模块，用于存放事实定义和产生式规则。第二，特征提取模块，用于根据邮件内容自动提取初始证据，如“（广告）”“退订”、多个链接、可疑域名以及验证码等风险内容。第三，推理机模块，采用正向推理策略，根据已知事实不断推出新的中间结论和最终结论。第四，图形交互模块，基于 Tkinter 构建，支持邮件输入、证据勾选、示例载入、推理启动和结果解释展示。",
                ],
            ),
            (
                "2.3 知识表示方法",
                [
                    "系统使用一阶谓词逻辑风格表示知识。例如，`explicit_ad_label(email)` 表示邮件主题中出现广告标识，`shopping_promo_words(email)` 表示邮件包含现代电商促销词，`asks_sensitive_info(email)` 表示邮件索要验证码或密码，`phishing_spam(email)` 表示邮件被识别为高风险钓鱼邮件。",
                    "规则以“前提 -> 结论”的形式组织。例如：`explicit_ad_label(email) -> promotional_intent(email)`，`asks_sensitive_info(email) ^ sender_risk(email) -> phishing_intent(email)`，`promotional_intent(email) ^ bulk_marketing_pattern(email) -> marketing_spam(email)`。这种表示方式便于程序推理，也便于后续扩充知识库。",
                ],
            ),
        ],
    ),
    (
        "3 详细设计",
        [
            (
                "3.1 事实库设计",
                [
                    "为了便于推理和解释，系统将事实划分为三层。第一层是基础证据事实，如“包含促销词”“主题含有广告标识”“包含现代电商促销词”“包含退订提示”“发件域名可疑”“索要敏感信息”“邮件中链接较多”等。这些事实可由用户手工勾选，也可由程序自动识别。第二层是中间结论，如“具有营销诱导倾向”“链接风险较高”“发件人身份可疑”“存在钓鱼意图”“具有批量营销投递模式”等。第三层是最终结论，包括“营销型垃圾邮件”“高风险钓鱼邮件”“垃圾邮件”“可疑邮件”和“普通邮件”。",
                    "这种分层结构符合产生式系统从证据到中间结论、再到最终结论的推理过程，也提升了知识库的可维护性。",
                ],
            ),
            (
                "3.2 规则库设计",
                [
                    "当前系统共设计了 26 条核心规则，兼顾现代营销广告邮件、传统诈骗钓鱼邮件和正常业务邮件三类场景。改进后的知识库增加了对现代广告邮件的专门识别，包括“（广告）”“会员日”“上新”“领券立减”“查看详情”“退订”等更接近现实的营销特征。",
                    "例如，若主题含有“（广告）”，则可推出“具有营销诱导倾向”；若检测到“退订”，则可推出“具有批量营销投递模式”；若“具有营销诱导倾向”与“营销行动引导”同时成立，则可判定为“营销型垃圾邮件”；若“索要敏感信息”与“发件人身份可疑”同时满足，则可推出“存在钓鱼意图”；若“存在钓鱼意图”与“链接风险较高”同时成立，则可判定为“高风险钓鱼邮件”。",
                    "规则设计遵循四个原则：第一，尽量贴近真实邮件场景；第二，优先使用层次化规则，先推出中间结论，再推出最终结果；第三，在保证解释性的前提下减少规则冗余；第四，对钓鱼和诈骗类高风险邮件设置更严格的组合条件，以尽量减少误判。",
                ],
            ),
            (
                "3.3 正向推理机设计",
                [
                    "推理机采用正向推理策略。其流程为：首先读取综合数据库中的初始事实；然后依次扫描规则库；若某条规则的所有前提都已满足，且其结论尚未加入事实集合，则触发该规则并写入新事实；系统重复这一过程，直到没有新事实产生为止；最后根据事实优先级输出最终结论。为了增强解释能力，程序会记录每条被触发规则的编号、前提和结论。",
                    "这种设计适合本课题的特点。因为邮件识别更像是从多个局部证据出发逐步积累判断依据。正向推理可以让系统清楚展示“先识别到什么，再推出什么，最后为什么得到该结论”的过程。",
                ],
            ),
            (
                "3.4 自动特征提取与异常提示",
                [
                    "为了提升系统的实用性，程序在推理前先执行自动特征提取。该模块主要依赖关键词词表、正则表达式和邮件地址模式匹配，把自然语言邮件内容转化为推理机可直接使用的事实。比如，若主题中出现“（广告）”“[广告]”或“推广”，则加入“主题含有广告标识”；若正文中出现“会员日”“领券立减”“查看详情”等表达，则加入现代营销相关事实；若正文中出现多个网址或短链接，则加入链接风险事实；若邮件要求填写验证码、重置密码或银行卡信息，则加入安全风险事实。",
                    "系统还设计了异常提示功能。当某些规则已满足大部分条件但尚未完全成立时，界面会列出“最接近但未完全满足的规则”，帮助用户了解当前结论的证据缺口。",
                ],
            ),
        ],
    ),
    (
        "4 编码实现过程",
        [
            (
                "4.1 项目结构设计",
                [
                    "整个程序采用模块化组织方式。`knowledge_base.py` 保存事实定义和规则库；`feature_extractor.py` 实现自动证据提取；`inference_engine.py` 负责正向推理和解释构建；`app.py` 负责图形界面；`demo_cases.py` 保存课堂演示用示例邮件；`main.py` 作为入口文件。这种设计使知识表示、推理逻辑和界面逻辑彼此独立，便于后续继续扩充规则或更换交互方式。",
                ],
            ),
            (
                "4.2 关键实现流程",
                [
                    "核心实现可以概括为两步。第一步是“把自然邮件转成事实”；第二步是“把事实交给规则引擎做推理”。在推理部分，程序通过判断某条规则的前提集合是否为当前事实集合的子集来决定规则能否触发；如果规则被触发，就把新的结论加入事实库，并记录该规则，以便稍后输出解释链。",
                    "在自动特征提取部分，程序对原始邮件内容做轻量匹配。例如检测广告标识、领券上新等现代营销词，识别网址数量、短链接服务、退订提示和可疑域名等模式。这样做虽然不像机器学习模型那样能学习深层语义，但胜在结构清晰、结果可解释、规则修改方便，较适合课程作业的实现方式。",
                ],
            ),
            (
                "4.3 人机交互实现",
                [
                    "图形界面使用 Tkinter 编写。界面左侧为邮件主题、发件人和正文输入区，右侧包含证据库勾选区与推理结果区。用户既可以手工输入邮件内容，也可以直接载入示例邮件。点击“自动提取证据”后，系统会自动勾选识别出的事实；点击“开始推理”后，系统显示最终结论和触发规则。该界面满足题目对“简单人机交互”的要求。",
                ],
            ),
        ],
    ),
    (
        "5 结果展示与分析",
        [
            (
                "5.1 现代广告邮件测试",
                [
                    "在现代广告邮件测试中，样例标题设置为“（广告）618会员日上新专场”，正文包含“立即选购”“查看详情”和“退订”等典型营销表达。系统首先提取到“主题含有广告标识”“包含现代电商促销词”“包含营销行动引导”“包含退订提示”等事实，随后推出“具有营销诱导倾向”和“具有批量营销投递模式”，最终将其识别为“营销型垃圾邮件”和“垃圾邮件”。这一结果说明改进后的规则已经能够覆盖现代广告邮件场景。",
                ],
            ),
            (
                "5.2 高风险钓鱼邮件测试",
                [
                    "在钓鱼邮件测试中，样例标题为“账户异常，请立即验证”，发件人伪装成银行通知，正文要求用户提交验证码和银行卡信息，同时给出多个可疑链接。系统依次识别出“索要敏感信息”“多个链接”“短链接”“发件域名可疑”等基础证据，再由规则推出“链接风险较高”“发件人身份可疑”“存在钓鱼意图”，最后得出“高风险钓鱼邮件”的结论。",
                ],
            ),
            (
                "5.3 正常邮件测试",
                [
                    "在正常邮件测试中，样例来自课程通知场景，发件人为学校域名地址，正文涉及“课程”“实验”“作业”等明确业务语境，且没有出现广告、诈骗或诱导性风险词。系统提取到“发件人可信”“内容与工作或学习场景高度相关”“未出现明显风险词”等事实，并根据规则推出“普通邮件”。这说明系统不仅能识别垃圾邮件，也能对正常业务邮件保持较为合理的保守判断。",
                ],
            ),
            (
                "5.4 结果分析",
                [
                    "从整体实验结果来看，本系统对三类典型样例都能给出符合直觉的结论。与最初版本相比，改进后的知识库明显增强了对现代广告邮件的覆盖范围，减少了“标题已经写明广告但系统没有识别”的漏判现象。系统最大的优势在于可解释性较强。",
                    "当然，系统仍然存在不足。一方面，当前自动特征提取依赖人工编写的关键词和模式匹配，当邮件表达方式更加隐蔽时，仍可能发生误判或漏判。另一方面，系统尚未结合真实数据集进行大规模评测。因此，该系统更适合作为课程中的知识工程与规则推理示范系统，而不是直接用于工业场景的生产级邮件过滤器。",
                ],
            ),
        ],
    ),
    (
        "6 总结、体会与课程建议",
        [
            (
                "6.1 总结体会",
                [
                    "通过本次大作业，我较完整地经历了从选题、知识建模、规则设计、程序实现到结果验证的全过程。相比只实现单一算法函数，产生式系统更强调如何把经验知识拆分为结构化事实与规则，这让我对人工智能早期知识工程方法有了更直观的理解。",
                    "在实现过程中，我深刻体会到知识库和推理机分离的重要性。采用独立知识库后，无论是增加新规则，还是针对现代广告邮件补充“会员日”“退订”等新特征，都只需要修改相应模块即可。",
                ],
            ),
            (
                "6.2 课程建议",
                [
                    "我认为《人工智能导论》非常适合作为入门课程，因为它不仅讲解机器学习，还覆盖知识表示、搜索、推理、优化等多种经典思路。建议后续教学中增加更多贴近现实的小型项目案例，并提供从需求到知识抽象的示范过程，这样同学们更容易把理论知识和实际问题结合起来。",
                ],
            ),
            (
                "6.3 后续展望",
                [
                    "总体来说，本系统已经完成了题目要求中的主要内容：使用 Python 编写，采用一阶谓词逻辑风格的知识表示，构建了知识库与综合数据库，实现了正向推理的推理机，提供了简单的人机交互界面，并具备解释与异常提示功能。后续如果继续扩充规则库、引入真实邮件样本并结合机器学习方法进行对比分析，系统还可以进一步发展为一个更完整的邮件风险辅助分析工具。",
                ],
            ),
        ],
    ),
]

RULE_TABLE = [
    ("R1A", "主题含有广告标识", "具有营销诱导倾向"),
    ("R1B", "包含现代电商促销词", "具有营销诱导倾向"),
    ("R7A", "包含退订或订阅偏好提示", "具有批量营销投递模式"),
    ("R8B", "营销诱导倾向 且 营销行动引导", "营销型垃圾邮件"),
    ("R6", "索要敏感信息 且 发件人身份可疑", "存在钓鱼意图"),
    ("R10", "存在钓鱼意图 且 链接风险较高", "高风险钓鱼邮件"),
    ("R16", "可信发件人 且 业务场景明确 且 无风险词", "普通邮件"),
]

RESULT_TABLE = [
    ("现代广告邮件", "广告标识、会员日、上新、退订、查看详情", "垃圾邮件"),
    ("高风险钓鱼邮件", "敏感信息、可疑域名、多个链接、短链接", "高风险钓鱼邮件"),
    ("正常课程通知", "可信发件人、课程语境、无风险词", "普通邮件"),
]

CODE_SNIPPETS = [
    (
        "关键代码 1：正向推理触发逻辑",
        "if set(rule.premises).issubset(known_facts):\n"
        "    known_facts.add(rule.conclusion)\n"
        "    fired_rules.append(rule)",
    ),
    (
        "关键代码 2：广告邮件特征提取",
        "if EXPLICIT_AD_RE.search(subject_text):\n"
        '    facts.add(\"explicit_ad_label\")\n'
        "if _contains_any(combined, SHOPPING_PROMO_WORDS):\n"
        '    facts.add(\"shopping_promo_words\")\n'
        "if _contains_any(combined, UNSUBSCRIBE_WORDS):\n"
        '    facts.add(\"unsubscribe_hint\")',
    ),
]


def build_report() -> None:
    DELIVERABLES.mkdir(exist_ok=True)
    _create_architecture_image()
    _create_reasoning_image()

    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(2.5)

    _set_normal_style(doc)
    _add_cover(doc)
    doc.add_page_break()

    _add_heading(doc, "摘要", level=1)
    _add_body(doc, ABSTRACT)
    _add_body(doc, KEYWORDS, first_line=False)

    for section_title, subsections in SECTIONS:
        _add_heading(doc, section_title, level=1)
        for subtitle, paragraphs in subsections:
            _add_heading(doc, subtitle, level=2)
            for paragraph in paragraphs:
                _add_body(doc, paragraph)

        if section_title == "2 系统总体设计":
            _add_caption(doc, "图 1 系统总体结构示意图")
            doc.add_picture(str(ARCH_IMG_PATH), width=Inches(6.0))
            _center_last_paragraph(doc)

        if section_title == "3 详细设计":
            _add_caption(doc, "表 1 主要规则示例")
            _add_rule_table(doc)

        if section_title == "4 编码实现过程":
            for title, code in CODE_SNIPPETS:
                _add_heading(doc, title, level=2)
                _add_code_block(doc, code)

        if section_title == "5 结果展示与分析":
            _add_caption(doc, "图 2 现代广告邮件识别推理示意图")
            doc.add_picture(str(FLOW_IMG_PATH), width=Inches(6.0))
            _center_last_paragraph(doc)
            _add_caption(doc, "表 2 示例邮件测试结果")
            _add_result_table(doc)

    doc.save(DOCX_PATH)


def _set_normal_style(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "宋体"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(12)


def _add_cover(doc: Document) -> None:
    for _ in range(6):
        doc.add_paragraph()

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("《人工智能导论》大作业")
    _set_run_font(run, "宋体", 24, bold=True)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run(TITLE)
    _set_run_font(run, "宋体", 20, bold=True)

    for _ in range(6):
        doc.add_paragraph()

    fields = [
        "题    目：基于产生式系统的垃圾邮件识别系统",
        "姓    名：________________",
        "学    号：________________",
        "班    级：________________",
        "专    业：________________",
        "学    院：________________",
    ]
    for text in fields:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(text)
        _set_run_font(run, "宋体", 16)

    for _ in range(5):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("提交日期：2026 年 6 月")
    _set_run_font(run, "宋体", 14)


def _add_heading(doc: Document, text: str, level: int) -> None:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(12 if level == 1 else 6)
    paragraph.paragraph_format.space_after = Pt(6)
    run = paragraph.add_run(text)
    _set_run_font(run, "宋体", 16 if level == 1 else 14, bold=True)


def _add_body(doc: Document, text: str, first_line: bool = True) -> None:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.line_spacing = 1.5
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(6)
    if first_line:
        paragraph.paragraph_format.first_line_indent = Cm(0.84)
    run = paragraph.add_run(text)
    _set_run_font(run, "宋体", 12)


def _add_caption(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(6)
    paragraph.paragraph_format.space_after = Pt(6)
    run = paragraph.add_run(text)
    _set_run_font(run, "宋体", 11)


def _add_rule_table(doc: Document) -> None:
    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    for cell, text in zip(table.rows[0].cells, ["规则编号", "前提条件", "结论"]):
        _write_table_cell(cell, text, bold=True)
    for row in RULE_TABLE:
        cells = table.add_row().cells
        for cell, text in zip(cells, row):
            _write_table_cell(cell, text)
    _set_table_widths(table, [2.0, 9.1, 4.4])


def _add_result_table(doc: Document) -> None:
    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    for cell, text in zip(table.rows[0].cells, ["测试样例", "提取到的主要证据", "最终结论"]):
        _write_table_cell(cell, text, bold=True)
    for row in RESULT_TABLE:
        cells = table.add_row().cells
        for cell, text in zip(cells, row):
            _write_table_cell(cell, text)
    _set_table_widths(table, [2.8, 8.0, 4.7])


def _write_table_cell(cell, text: str, bold: bool = False) -> None:
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.25
    run = p.add_run(text)
    _set_run_font(run, "宋体", 10.5, bold=bold)

    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = OxmlElement("w:tcMar")
    for side in ("top", "bottom", "left", "right"):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), "120")
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)
    tc_pr.append(tc_mar)


def _set_table_widths(table, widths_cm: list[float]) -> None:
    for row in table.rows:
        for cell, width_cm in zip(row.cells, widths_cm):
            cell.width = Cm(width_cm)


def _add_code_block(doc: Document, code: str) -> None:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.left_indent = Cm(0.8)
    paragraph.paragraph_format.right_indent = Cm(0.5)
    paragraph.paragraph_format.space_before = Pt(2)
    paragraph.paragraph_format.space_after = Pt(8)
    paragraph.paragraph_format.line_spacing = 1.2
    for index, line in enumerate(code.splitlines()):
        run = paragraph.add_run(line)
        run.font.name = "Consolas"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "等宽更纱黑体 SC")
        run.font.size = Pt(10.5)
        if index != len(code.splitlines()) - 1:
            run.add_break(WD_BREAK.LINE)


def _set_run_font(run, name: str, size: float, bold: bool = False) -> None:
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold


def _center_last_paragraph(doc: Document) -> None:
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER


def _create_architecture_image() -> None:
    width, height = 1500, 900
    image = Image.new("RGB", (width, height), "#F8FAFC")
    draw = ImageDraw.Draw(image)
    title_font = _load_font(30)
    box_font = _load_font(38)

    def box(x1: int, y1: int, x2: int, y2: int, text: str, fill: str) -> None:
        draw.rounded_rectangle((x1, y1, x2, y2), radius=22, fill=fill, outline="#475467", width=4)
        bbox = draw.multiline_textbbox((0, 0), text, font=box_font, spacing=8, align="center")
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        draw.multiline_text(
            ((x1 + x2 - text_w) / 2, (y1 + y2 - text_h) / 2),
            text,
            font=box_font,
            fill="#101828",
            spacing=8,
            align="center",
        )

    def arrow(start: tuple[int, int], end: tuple[int, int]) -> None:
        draw.line([start, end], fill="#344054", width=6)
        ex, ey = end
        draw.polygon([(ex, ey), (ex - 22, ey - 12), (ex - 22, ey + 12)], fill="#344054")

    draw.text((110, 50), "垃圾邮件识别系统总体结构图", font=title_font, fill="#1D2939")
    box(90, 140, 360, 260, "邮件输入", "#D1E9FF")
    box(450, 140, 820, 260, "特征提取模块", "#D1FADF")
    box(930, 140, 1290, 260, "综合数据库\n（初始事实）", "#FEF3C7")
    box(450, 430, 820, 560, "知识库\n（事实 + 规则）", "#FCE7F6")
    box(930, 430, 1290, 560, "正向推理机", "#E0EAFF")
    box(930, 700, 1290, 820, "识别结论与解释", "#FEE4E2")
    arrow((360, 200), (450, 200))
    arrow((820, 200), (930, 200))
    arrow((820, 495), (930, 495))
    arrow((1110, 260), (1110, 430))
    arrow((1110, 560), (1110, 700))
    image.save(ARCH_IMG_PATH)


def _create_reasoning_image() -> None:
    width, height = 1500, 700
    image = Image.new("RGB", (width, height), "#FFFDF7")
    draw = ImageDraw.Draw(image)
    title_font = _load_font(30)
    box_font = _load_font(32)
    note_font = _load_font(24)

    def node(x1: int, y1: int, x2: int, y2: int, text: str, fill: str) -> None:
        draw.rounded_rectangle((x1, y1, x2, y2), radius=20, fill=fill, outline="#7A5A00", width=3)
        bbox = draw.multiline_textbbox((0, 0), text, font=box_font, spacing=8, align="center")
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        draw.multiline_text(((x1 + x2 - tw) / 2, (y1 + y2 - th) / 2), text, font=box_font, fill="#3B2F1E", spacing=8, align="center")

    def arrow(start: tuple[int, int], end: tuple[int, int], label: str) -> None:
        draw.line([start, end], fill="#7A5A00", width=5)
        ex, ey = end
        draw.polygon([(ex, ey), (ex - 20, ey - 10), (ex - 20, ey + 10)], fill="#7A5A00")
        draw.text(((start[0] + end[0]) / 2 - 30, start[1] - 42), label, font=note_font, fill="#7A5A00")

    draw.text((90, 45), "现代广告邮件推理示意图", font=title_font, fill="#5B3D00")
    node(80, 210, 360, 340, "（广告）\n618会员日上新", "#FDE68A")
    node(480, 210, 760, 340, "具有营销\n诱导倾向", "#FCD34D")
    node(880, 210, 1160, 340, "批量营销\n投递模式", "#FBBF24")
    node(1180, 210, 1440, 340, "营销型\n垃圾邮件", "#F59E0B")
    draw.text((130, 405), "附加证据：立即选购、查看详情、退订提示", font=note_font, fill="#7A5A00")
    arrow((360, 275), (480, 275), "R1A")
    arrow((760, 275), (880, 275), "R7A")
    arrow((1160, 275), (1180, 275), "R8C")
    image.save(FLOW_IMG_PATH)


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
    ]
    for candidate in candidates:
        path = Path(candidate)
        if path.exists():
            try:
                return ImageFont.truetype(str(path), size=size)
            except OSError:
                continue
    return ImageFont.load_default()


if __name__ == "__main__":
    build_report()

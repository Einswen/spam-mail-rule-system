from __future__ import annotations

import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText

from .demo_cases import DEMO_CASES
from .email_utils import parse_raw_email
from .feature_extractor import extract_evidence
from .inference_engine import ForwardChainingEngine, InferenceResult
from .knowledge_base import ALL_FACTS, EVIDENCE_FACTS


class SpamMailApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("垃圾邮件识别产生式系统")
        self.root.geometry("1180x760")

        self.engine = ForwardChainingEngine()
        self.check_vars: dict[str, tk.BooleanVar] = {
            key: tk.BooleanVar(value=False) for key in EVIDENCE_FACTS
        }

        self.subject_var = tk.StringVar()
        self.sender_var = tk.StringVar()
        self.result_var = tk.StringVar(value="等待分析")
        self.risk_var = tk.StringVar(value="风险等级：未分析")
        self.score_var = tk.StringVar(value="风险评分：--/100")
        self.summary_var = tk.StringVar(value="摘要：等待分析")
        self.history_records: list[dict[str, str | InferenceResult | list[str]]] = []
        self.current_result: InferenceResult | None = None
        self._build_layout()

    def _build_layout(self) -> None:
        main_frame = ttk.Frame(self.root, padding=12)
        main_frame.pack(fill=tk.BOTH, expand=True)
        main_frame.columnconfigure(0, weight=3)
        main_frame.columnconfigure(1, weight=2)
        main_frame.rowconfigure(0, weight=1)

        left_frame = ttk.Frame(main_frame)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        left_frame.columnconfigure(0, weight=1)
        left_frame.rowconfigure(5, weight=1)

        ttk.Label(left_frame, text="邮件主题").grid(row=0, column=0, sticky="w")
        ttk.Entry(left_frame, textvariable=self.subject_var).grid(
            row=1, column=0, sticky="ew", pady=(4, 8)
        )

        ttk.Label(left_frame, text="发件人").grid(row=2, column=0, sticky="w")
        ttk.Entry(left_frame, textvariable=self.sender_var).grid(
            row=3, column=0, sticky="ew", pady=(4, 8)
        )

        ttk.Label(left_frame, text="邮件正文").grid(row=4, column=0, sticky="w")
        self.body_text = ScrolledText(left_frame, wrap=tk.WORD, height=18)
        self.body_text.grid(row=5, column=0, sticky="nsew", pady=(4, 8))

        button_row = ttk.Frame(left_frame)
        button_row.grid(row=6, column=0, sticky="ew")
        for index in range(3):
            button_row.columnconfigure(index, weight=1)

        ttk.Button(button_row, text="自动提取证据", command=self.auto_extract).grid(
            row=0, column=0, padx=3, sticky="ew"
        )
        ttk.Button(button_row, text="一键分析", command=self.analyze).grid(
            row=0, column=1, padx=3, sticky="ew"
        )
        ttk.Button(button_row, text="清空", command=self.clear_all).grid(
            row=0, column=2, padx=3, sticky="ew"
        )

        tool_row = ttk.Frame(left_frame)
        tool_row.grid(row=7, column=0, sticky="ew", pady=(8, 0))
        for index in range(3):
            tool_row.columnconfigure(index, weight=1)

        demo_values = list(DEMO_CASES.keys())
        self.demo_choice = tk.StringVar(value=demo_values[0])
        ttk.Combobox(
            tool_row,
            textvariable=self.demo_choice,
            values=demo_values,
            state="readonly",
        ).grid(row=0, column=0, padx=3, sticky="ew")
        ttk.Button(tool_row, text="载入示例", command=self.load_demo).grid(
            row=0, column=1, padx=3, sticky="ew"
        )
        ttk.Button(tool_row, text="解析原始邮件", command=self.open_raw_parser).grid(
            row=0, column=2, padx=3, sticky="ew"
        )

        right_frame = ttk.Notebook(main_frame)
        right_frame.grid(row=0, column=1, sticky="nsew")

        fact_tab = ttk.Frame(right_frame, padding=10)
        result_tab = ttk.Frame(right_frame, padding=10)
        history_tab = ttk.Frame(right_frame, padding=10)
        right_frame.add(fact_tab, text="证据库")
        right_frame.add(result_tab, text="推理结果")
        right_frame.add(history_tab, text="分析历史")

        self._build_fact_tab(fact_tab)
        self._build_result_tab(result_tab)
        self._build_history_tab(history_tab)

    def _build_fact_tab(self, parent: ttk.Frame) -> None:
        parent.rowconfigure(1, weight=1)
        parent.columnconfigure(0, weight=1)

        ttk.Label(
            parent,
            text="勾选手工证据，或先点击“自动提取证据”让系统从邮件内容中识别特征。",
            wraplength=360,
        ).grid(row=0, column=0, columnspan=2, sticky="w")

        canvas = tk.Canvas(parent, highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=canvas.yview)
        scroll_frame = ttk.Frame(canvas)
        scroll_frame.bind(
            "<Configure>",
            lambda event: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas_window = canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.grid(row=1, column=0, sticky="nsew", pady=(8, 0))
        scrollbar.grid(row=1, column=1, sticky="ns", pady=(8, 0))

        def resize_scroll_frame(event: tk.Event) -> None:
            canvas.itemconfigure(canvas_window, width=event.width)

        canvas.bind("<Configure>", resize_scroll_frame)

        sections: dict[str, list[str]] = {}
        for key, fact in EVIDENCE_FACTS.items():
            sections.setdefault(fact.category, []).append(key)

        for category, keys in sections.items():
            frame = ttk.LabelFrame(scroll_frame, text=category, padding=8)
            frame.pack(fill=tk.X, expand=False, pady=(0, 8))
            for key in keys:
                ttk.Checkbutton(
                    frame,
                    text=EVIDENCE_FACTS[key].label,
                    variable=self.check_vars[key],
                ).pack(anchor="w")

    def _build_result_tab(self, parent: ttk.Frame) -> None:
        ttk.Label(parent, text="识别结论").pack(anchor="w")
        self.result_label = ttk.Label(
            parent,
            textvariable=self.result_var,
            font=("PingFang SC", 16, "bold"),
            foreground="#b42318",
        )
        self.result_label.pack(anchor="w", pady=(4, 10))
        ttk.Label(parent, textvariable=self.risk_var).pack(anchor="w")
        ttk.Label(parent, textvariable=self.score_var).pack(anchor="w", pady=(2, 0))
        ttk.Label(parent, textvariable=self.summary_var, wraplength=360).pack(
            anchor="w", pady=(2, 8)
        )
        ttk.Button(parent, text="导出本次结果", command=self.export_current_result).pack(
            anchor="w", pady=(0, 8)
        )

        ttk.Label(parent, text="推理说明").pack(anchor="w")
        self.result_text = ScrolledText(parent, wrap=tk.WORD, height=28)
        self.result_text.pack(fill=tk.BOTH, expand=True, pady=(4, 0))
        self.result_text.configure(state="disabled")

    def _build_history_tab(self, parent: ttk.Frame) -> None:
        ttk.Label(parent, text="最近分析记录").pack(anchor="w")
        columns = ("time", "conclusion", "score", "level")
        self.history_tree = ttk.Treeview(parent, columns=columns, show="headings", height=10)
        self.history_tree.heading("time", text="时间")
        self.history_tree.heading("conclusion", text="结论")
        self.history_tree.heading("score", text="评分")
        self.history_tree.heading("level", text="等级")
        self.history_tree.column("time", width=120, anchor="center")
        self.history_tree.column("conclusion", width=120, anchor="center")
        self.history_tree.column("score", width=80, anchor="center")
        self.history_tree.column("level", width=80, anchor="center")
        self.history_tree.pack(fill=tk.X, expand=False, pady=(6, 8))
        self.history_tree.bind("<<TreeviewSelect>>", self.show_selected_history)

        ttk.Label(parent, text="历史详情").pack(anchor="w")
        self.history_text = ScrolledText(parent, wrap=tk.WORD, height=18)
        self.history_text.pack(fill=tk.BOTH, expand=True)
        self.history_text.configure(state="disabled")

    def load_demo(self) -> None:
        case = DEMO_CASES[self.demo_choice.get()]
        self.subject_var.set(case["subject"])
        self.sender_var.set(case["sender"])
        self.body_text.delete("1.0", tk.END)
        self.body_text.insert("1.0", case["body"])
        self.clear_checks()
        self.result_var.set("已载入示例，请点击“开始推理”")
        self._write_result(["示例邮件已载入。"])

    def clear_checks(self) -> None:
        for variable in self.check_vars.values():
            variable.set(False)

    def clear_all(self) -> None:
        self.subject_var.set("")
        self.sender_var.set("")
        self.body_text.delete("1.0", tk.END)
        self.clear_checks()
        self.result_var.set("等待分析")
        self.risk_var.set("风险等级：未分析")
        self.score_var.set("风险评分：--/100")
        self.summary_var.set("摘要：等待分析")
        self.current_result = None
        self._write_result(["已清空输入。"])

    def auto_extract(self) -> None:
        self.clear_checks()
        evidence = extract_evidence(
            self.subject_var.get(),
            self.body_text.get("1.0", tk.END),
            self.sender_var.get(),
        )
        for fact in evidence.facts:
            if fact in self.check_vars:
                self.check_vars[fact].set(True)

        lines = ["自动提取完成。"]
        if evidence.notes:
            lines.append("识别说明：")
            lines.extend(f"- {note}" for note in evidence.notes)
        else:
            lines.append("当前文本中未提取到明显证据。")
        self._write_result(lines)

    def analyze(self) -> None:
        subject = self.subject_var.get().strip()
        sender = self.sender_var.get().strip()
        body = self.body_text.get("1.0", tk.END).strip()
        if not subject and not sender and not body:
            messagebox.showwarning("提示", "请先输入邮件内容或载入示例。")
            return

        auto_evidence = extract_evidence(subject, body, sender)
        selected_facts = {key for key, var in self.check_vars.items() if var.get()}
        facts = auto_evidence.facts | selected_facts
        result = self.engine.infer(facts)

        if result.final_conclusion == "normal_mail":
            self.result_label.configure(foreground="#067647")
        elif result.final_conclusion == "suspicious_email":
            self.result_label.configure(foreground="#b54708")
        else:
            self.result_label.configure(foreground="#b42318")
        self.result_var.set(result.final_label)
        self.risk_var.set(f"风险等级：{result.risk_level}")
        self.score_var.set(f"风险评分：{result.risk_score}/100")
        self.summary_var.set(f"摘要：{result.summary}")
        self.current_result = result

        lines = []
        if auto_evidence.notes:
            lines.append("自动特征提取：")
            lines.extend(f"- {note}" for note in auto_evidence.notes)
            lines.append("")

        lines.extend(self.engine.build_explanation(result))
        derived_fact_lines = [
            f"{ALL_FACTS[fact].label}（{ALL_FACTS[fact].predicate}）"
            for fact in sorted(result.all_facts - result.initial_facts)
        ]
        if derived_fact_lines:
            lines.append("新增中间结论/最终结论：")
            lines.extend(f"- {line}" for line in derived_fact_lines)
        self._write_result(lines)
        self._append_history(result, lines)

    def _write_result(self, lines: list[str]) -> None:
        self.result_text.configure(state="normal")
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert("1.0", "\n".join(lines))
        self.result_text.configure(state="disabled")

    def open_raw_parser(self) -> None:
        dialog = tk.Toplevel(self.root)
        dialog.title("解析原始邮件")
        dialog.geometry("760x520")

        ttk.Label(
            dialog,
            text="把包含邮件头的原始邮件内容粘贴到下方，系统会尝试自动解析 Subject、From 和正文。",
            wraplength=700,
        ).pack(anchor="w", padx=12, pady=(12, 6))

        raw_text = ScrolledText(dialog, wrap=tk.WORD)
        raw_text.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))

        def parse_and_fill() -> None:
            parsed = parse_raw_email(raw_text.get("1.0", tk.END))
            if not (parsed.subject or parsed.sender or parsed.body):
                messagebox.showinfo("提示", "没有解析出有效的邮件头或正文。")
                return
            self.subject_var.set(parsed.subject)
            self.sender_var.set(parsed.sender)
            self.body_text.delete("1.0", tk.END)
            self.body_text.insert("1.0", parsed.body)
            dialog.destroy()
            self._write_result(["原始邮件解析成功，已填充到输入框。"])

        actions = ttk.Frame(dialog)
        actions.pack(fill=tk.X, padx=12, pady=(0, 12))
        ttk.Button(actions, text="解析并填充", command=parse_and_fill).pack(
            side=tk.LEFT, padx=(0, 8)
        )
        ttk.Button(actions, text="关闭", command=dialog.destroy).pack(side=tk.LEFT)

    def export_current_result(self) -> None:
        if self.current_result is None:
            messagebox.showinfo("提示", "请先完成一次分析，再导出结果。")
            return

        filepath = filedialog.asksaveasfilename(
            title="导出分析结果",
            defaultextension=".txt",
            filetypes=[("文本文件", "*.txt")],
            initialfile="垃圾邮件识别结果.txt",
        )
        if not filepath:
            return

        lines = [
            f"邮件主题：{self.subject_var.get().strip()}",
            f"发件人：{self.sender_var.get().strip()}",
            f"识别结论：{self.current_result.final_label}",
            f"风险等级：{self.current_result.risk_level}",
            f"风险评分：{self.current_result.risk_score}/100",
            f"摘要：{self.current_result.summary}",
            "",
            "推理详情：",
            self.result_text.get("1.0", tk.END).strip(),
        ]
        Path(filepath).write_text("\n".join(lines), encoding="utf-8")
        messagebox.showinfo("提示", "结果已导出。")

    def _append_history(self, result: InferenceResult, lines: list[str]) -> None:
        timestamp = datetime.now().strftime("%m-%d %H:%M:%S")
        record = {
            "time": timestamp,
            "conclusion": result.final_label,
            "score": str(result.risk_score),
            "level": result.risk_level,
            "report": "\n".join(lines),
        }
        self.history_records.insert(0, record)
        self.history_records = self.history_records[:12]

        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        for index, history in enumerate(self.history_records):
            self.history_tree.insert(
                "",
                "end",
                iid=str(index),
                values=(
                    history["time"],
                    history["conclusion"],
                    history["score"],
                    history["level"],
                ),
            )
        self._write_history_text(record["report"])

    def show_selected_history(self, _event: tk.Event) -> None:
        selection = self.history_tree.selection()
        if not selection:
            return
        index = int(selection[0])
        if 0 <= index < len(self.history_records):
            self._write_history_text(str(self.history_records[index]["report"]))

    def _write_history_text(self, text: str) -> None:
        self.history_text.configure(state="normal")
        self.history_text.delete("1.0", tk.END)
        self.history_text.insert("1.0", text)
        self.history_text.configure(state="disabled")


def launch_app() -> None:
    root = tk.Tk()
    style = ttk.Style(root)
    if "clam" in style.theme_names():
        style.theme_use("clam")
    SpamMailApp(root)
    root.mainloop()

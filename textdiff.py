#!/usr/bin/env python3
"""TextDiff v2 — 行级+词级双重差异高亮 / Line+Word-level Diff Tool"""
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import difflib

TR = {
    "zh": {
        "title": "TextDiff · 文本对比",
        "left": "原文 (A)", "right": "对比 (B)",
        "compare": "🔍 对比", "clear": "🧹 清空", "swap": "⇄ 互换", "copy": "📋 复制结果",
        "added": "新增", "removed": "删除", "changed": "修改", "same": "相同", "lines": "行",
        "help_text": ("TextDiff v2 使用说明\n\n"
            "1. 下方两栏粘贴文本，点击「🔍 对比」或按 F5\n"
            "2. 整行变色：绿=新增 红=删除 黄=修改\n"
            "3. 词级高亮：同一行内具体哪个词改了（粗体深色）\n"
            "4. 左右并排对照，差异一目了然\n\n"
            "特色：行级+词级双重精度，纯本地零泄露。"),
        "disclaimer": ("⚠️ 免责声明\n\n"
            "1. TextDiff 是纯本地文本对比工具，不连接互联网、不上传任何数据。\n"
            "2. 所有文本处理完全在本地内存中完成，关闭程序后不留痕迹。\n"
            "3. 本软件按原样（AS-IS）提供，不提供任何明示或暗示的担保。\n"
            "4. 开发者不对因使用本软件产生的任何直接或间接损失承担责任。\n"
            "5. 使用者须遵守所在地法律法规。\n"
            "6. 对比结果仅供参考，重要文档建议使用专业 diff 工具复核。\n\n"
            "© 永远的兰兰"),
        "about": ("TextDiff v2.0\n\n行级+词级双重差异高亮\nPython 3 + tkinter + difflib\n单文件 ~10MB\n\n"
            "GitHub: github.com/podcatcher962/TextDiff\n© 永远的兰兰"),
    },
    "en": {
        "title": "TextDiff · Diff Tool",
        "left": "Original (A)", "right": "Modified (B)",
        "compare": "🔍 Compare", "clear": "🧹 Clear", "swap": "⇄ Swap", "copy": "📋 Copy Result",
        "added": "Added", "removed": "Removed", "changed": "Changed", "same": "Same", "lines": "lines",
        "help_text": ("TextDiff v2 Help\n\n"
            "1. Paste text in bottom panels, click Compare or F5\n"
            "2. Line: green=added red=removed yellow=changed\n"
            "3. Word: bold deep color shows exact word changes\n"
            "4. Side-by-side layout for easy comparison\n\n"
            "Unique: line+word dual precision. Pure local."),
        "disclaimer": ("⚠️ Disclaimer\n\n"
            "1. Pure local text diff tool. No internet, no upload.\n"
            "2. All text processing in local memory. No traces after close.\n"
            "3. Provided AS-IS without warranty of any kind.\n"
            "4. Developer not liable for any damages from use of this software.\n"
            "5. Users must comply with local laws.\n"
            "6. Results for reference only. Professional tools recommended for verification.\n\n"
            "© forever-chitanda"),
        "about": ("TextDiff v2.0\n\nLine+Word Dual Diff\nPython 3 + tkinter + difflib\n~10MB\n\n"
            "GitHub: github.com/podcatcher962/TextDiff\n© forever-chitanda"),
    },
}

def word_diff_tag(old, new):
    matcher = difflib.SequenceMatcher(None, old, new)
    o_parts, n_parts = [], []
    for tag, a0, a1, b0, b1 in matcher.get_opcodes():
        if tag == "equal":
            o_parts.append((old[a0:a1], None))
            n_parts.append((new[b0:b1], None))
        elif tag == "delete":
            o_parts.append((old[a0:a1], "rem_word"))
        elif tag == "insert":
            n_parts.append((new[b0:b1], "add_word"))
        elif tag == "replace":
            o_parts.append((old[a0:a1], "chg_word"))
            n_parts.append((new[b0:b1], "chg_word"))
    return o_parts, n_parts

class TextDiff:
    def __init__(self):
        self.root = tk.Tk()
        self.lang = "zh"
        self._orig_left = []; self._orig_right = []; self._opcodes = []; self._apply_idx = 0
        self.root.title("TextDiff")
        self.root.geometry("960x700")
        self.root.minsize(640, 450)
        self.root.configure(bg="#F5F5F5")
        self.accent = "#7C4DFF"; self.bg = "#F5F5F5"; self.fg = "#212121"
        self._build_menu(); self._build_ui(); self._toggle_lang()
        self.root.bind("<F5>", lambda e: self._compare())
        self.root.mainloop()

    def _t(self, k): return TR[self.lang].get(k, k)

    def _build_menu(self):
        mb = tk.Menu(self.root)
        hm = tk.Menu(mb, tearoff=0)
        hm.add_command(label=self._t("help_text")[:15], command=lambda: messagebox.showinfo("Help", self._t("help_text")))
        hm.add_command(label=self._t("disclaimer")[:15], command=lambda: messagebox.showinfo("Disclaimer", self._t("disclaimer")))
        hm.add_separator()
        hm.add_command(label=self._t("about")[:15], command=lambda: messagebox.showinfo("About", self._t("about")))
        mb.add_cascade(label="Help" if self.lang == "en" else "帮助", menu=hm)
        self.root.config(menu=mb)

    def _build_ui(self):
        # Title bar
        tb = tk.Frame(self.root, bg=self.accent, height=38)
        tb.pack(fill=tk.X, padx=8, pady=(8, 0)); tb.pack_propagate(False)
        self.title_lbl = tk.Label(tb, text="", font=('Microsoft YaHei UI', 12, 'bold'), fg="white", bg=self.accent)
        self.title_lbl.pack(side=tk.LEFT, padx=(16, 4), pady=6)
        tk.Label(tb, text="永远的兰兰", font=('Microsoft YaHei UI', 8), fg="#D1C4E9", bg=self.accent).pack(side=tk.LEFT, pady=6)
        self.lang_btn = tk.Button(tb, text="中/EN", font=('Microsoft YaHei UI', 9, 'bold'),
            bg="#4A148C", fg="white", relief=tk.FLAT, cursor="hand2", command=self._toggle_lang, padx=10, pady=3)
        self.lang_btn.pack(side=tk.RIGHT, padx=12, pady=6)

        # Stats bar
        ib = tk.Frame(self.root, bg="#F3E5FF")
        ib.pack(fill=tk.X, padx=8)
        self.stat_lbl = tk.Label(ib, text="", font=('Microsoft YaHei UI', 9), bg="#F3E5FF", fg=self.accent)
        self.stat_lbl.pack(side=tk.LEFT, padx=12, pady=6)

        # Result area: side-by-side
        lf = tk.Frame(self.root, bg=self.bg)
        lf.pack(fill=tk.X, padx=8, pady=(4, 0))
        self.left_lbl = tk.Label(lf, text="", font=('Microsoft YaHei UI', 10, 'bold'), bg=self.bg, fg=self.fg)
        self.left_lbl.pack(side=tk.LEFT, padx=8)
        self.right_lbl = tk.Label(lf, text="", font=('Microsoft YaHei UI', 10, 'bold'), bg=self.bg, fg=self.fg)
        self.right_lbl.pack(side=tk.RIGHT, padx=8)
        rw = tk.Frame(self.root, bg=self.bg)
        rw.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)
        rw.grid_columnconfigure(0, weight=1); rw.grid_columnconfigure(1, weight=1); rw.grid_rowconfigure(0, weight=1)
        self.left_result = scrolledtext.ScrolledText(rw, font=('Consolas', 10), wrap=tk.NONE,
            bg="#F8F4FF", fg=self.fg, relief=tk.FLAT, bd=1, state=tk.DISABLED)
        self.left_result.grid(row=0, column=0, sticky="nsew", padx=(0, 2))
        self.right_result = scrolledtext.ScrolledText(rw, font=('Consolas', 10), wrap=tk.NONE,
            bg="#FFF8F4", fg=self.fg, relief=tk.FLAT, bd=1, state=tk.DISABLED)
        self.right_result.grid(row=0, column=1, sticky="nsew", padx=(2, 0))

        # Input area
        tk.Frame(self.root, bg=self.accent, height=3).pack(fill=tk.X, padx=8, pady=(4, 0))
        inp = tk.Frame(self.root, bg=self.bg)
        inp.pack(fill=tk.X, padx=8, pady=(0, 4))
        inp.grid_columnconfigure(0, weight=1); inp.grid_columnconfigure(1, weight=1)
        self.left_input = scrolledtext.ScrolledText(inp, font=('Consolas', 10), height=8,
            bg="#F8F4FF", fg=self.fg, relief=tk.FLAT, bd=1, wrap=tk.WORD)
        self.left_input.grid(row=0, column=0, sticky="nsew", padx=(0, 2), pady=2)
        self.right_input = scrolledtext.ScrolledText(inp, font=('Consolas', 10), height=8,
            bg="#FFF8F4", fg=self.fg, relief=tk.FLAT, bd=1, wrap=tk.WORD)
        self.right_input.grid(row=0, column=1, sticky="nsew", padx=(2, 0), pady=2)
        ilf = tk.Frame(self.root, bg=self.bg)
        ilf.pack(fill=tk.X, padx=8)
        self.in_left_lbl = tk.Label(ilf, text="", font=('Microsoft YaHei UI', 9, 'bold'), bg=self.bg, fg=self.fg)
        self.in_left_lbl.pack(side=tk.LEFT, padx=8)
        self.in_right_lbl = tk.Label(ilf, text="", font=('Microsoft YaHei UI', 9, 'bold'), bg=self.bg, fg=self.fg)
        self.in_right_lbl.pack(side=tk.RIGHT, padx=8)

        # Bottom bar
        bf = tk.Frame(self.root, bg="#F3E5FF"); bf.pack(fill=tk.X, padx=8, pady=(2, 8))
        self.compare_btn = tk.Button(bf, text="", font=('Microsoft YaHei UI', 10, 'bold'),
            bg=self.accent, fg="white", relief=tk.FLAT, cursor="hand2", command=self._compare, padx=14, pady=5)
        self.compare_btn.pack(side=tk.RIGHT, padx=2, pady=5)
        self.clear_btn = tk.Button(bf, text="", font=('Microsoft YaHei UI', 10, 'bold'),
            bg="#FF5252", fg="white", relief=tk.FLAT, cursor="hand2", command=self._clear, padx=14, pady=5)
        self.clear_btn.pack(side=tk.RIGHT, padx=2, pady=5)
        self.swap_btn = tk.Button(bf, text="", font=('Microsoft YaHei UI', 10, 'bold'),
            bg="#FF9100", fg="white", relief=tk.FLAT, cursor="hand2", command=self._swap, padx=14, pady=5)
        self.swap_btn.pack(side=tk.RIGHT, padx=2, pady=5)
        self.copy_btn = tk.Button(bf, text="", font=('Microsoft YaHei UI', 10, 'bold'),
            bg="#448AFF", fg="white", relief=tk.FLAT, cursor="hand2", command=self._copy_result, padx=14, pady=5)
        self.copy_btn.pack(side=tk.RIGHT, padx=2, pady=5)
        self.apply_one_btn = tk.Button(bf, text="", font=('Microsoft YaHei UI', 10, 'bold'),
            bg="#00BFA5", fg="white", relief=tk.FLAT, cursor="hand2", command=self._apply_one, padx=14, pady=5)
        self.apply_one_btn.pack(side=tk.RIGHT, padx=2, pady=5)
        self.apply_all_btn = tk.Button(bf, text="", font=('Microsoft YaHei UI', 10, 'bold'),
            bg="#43A047", fg="white", relief=tk.FLAT, cursor="hand2", command=self._apply_all, padx=14, pady=5)
        self.apply_all_btn.pack(side=tk.RIGHT, padx=2, pady=5)

    def _configure_tags(self, w):
        for tag, bg, fg, bold in [
            ("rem_line", "#FFCDD2", "#B71C1C", False), ("add_line", "#C8E6C9", "#1B5E20", False),
            ("chg_line", "#FFF9C4", "#F57F17", False),
            ("rem_word", "#FF8A80", "#B71C1C", True), ("add_word", "#69F0AE", "#1B5E20", True),
            ("chg_word", "#FFD740", "#E65100", True),
        ]: w.tag_config(tag, background=bg, foreground=fg)
        if bold: w.tag_config(tag, font=('Consolas', 10, 'bold'))

    def _compare(self):
        left = self.left_input.get("1.0", tk.END); right = self.right_input.get("1.0", tk.END)
        if not left.strip() and not right.strip(): return
        ll = left.splitlines(); rl = right.splitlines()
        if ll and ll[-1] == "": ll = ll[:-1]
        if rl and rl[-1] == "": rl = rl[:-1]
        # Store for apply operations
        self._orig_left = ll[:]; self._orig_right = rl[:]
        self._apply_idx = 0
        matcher = difflib.SequenceMatcher(None, ll, rl)
        self._opcodes = matcher.get_opcodes()
        a_count = r_count = c_count = 0
        for w in [self.left_result, self.right_result]:
            self._configure_tags(w); w.config(state=tk.NORMAL); w.delete("1.0", tk.END)
        for tag, i1, i2, j1, j2 in self._opcodes:
            if tag == "equal":
                for l in ll[i1:i2]:
                    self.left_result.insert(tk.END, l + "\n"); self.right_result.insert(tk.END, l + "\n")
            elif tag == "delete":
                a_count += (i2 - i1)
                for l in ll[i1:i2]:
                    o_parts, _ = word_diff_tag(l, "")
                    for text, wtag in o_parts:
                        self.left_result.insert(tk.END, text, (wtag,) if wtag else ())
                    self.left_result.insert(tk.END, "\n"); self.right_result.insert(tk.END, "\n")
            elif tag == "insert":
                r_count += (j2 - j1)
                for l in rl[j1:j2]:
                    self.left_result.insert(tk.END, "\n")
                    _, n_parts = word_diff_tag("", l)
                    for text, wtag in n_parts:
                        self.right_result.insert(tk.END, text, (wtag,) if wtag else ())
                    self.right_result.insert(tk.END, "\n")
            elif tag == "replace":
                c_count += max(i2 - i1, j2 - j1)
                pairs = list(zip(ll[i1:i2] + [""] * max(0, (j2 - j1) - (i2 - i1)),
                                  rl[j1:j2] + [""] * max(0, (i2 - i1) - (j2 - j1))))
                for ol, nl in pairs:
                    if ol and nl:
                        o_parts, n_parts = word_diff_tag(ol, nl)
                        for text, wtag in o_parts: self.left_result.insert(tk.END, text, (wtag,) if wtag else ())
                        self.left_result.insert(tk.END, "\n")
                        for text, wtag in n_parts: self.right_result.insert(tk.END, text, (wtag,) if wtag else ())
                        self.right_result.insert(tk.END, "\n")
                    elif ol:
                        a_count += 1
                        o_parts, _ = word_diff_tag(ol, "")
                        for text, wtag in o_parts: self.left_result.insert(tk.END, text, (wtag,) if wtag else ())
                        self.left_result.insert(tk.END, "\n"); self.right_result.insert(tk.END, "\n")
                    else:
                        r_count += 1; self.left_result.insert(tk.END, "\n")
                        _, n_parts = word_diff_tag("", nl)
                        for text, wtag in n_parts: self.right_result.insert(tk.END, text, (wtag,) if wtag else ())
                        self.right_result.insert(tk.END, "\n")
        for w in [self.left_result, self.right_result]: w.config(state=tk.DISABLED)
        parts = []
        if a_count: parts.append(self._t("removed") + f":{a_count}")
        if r_count: parts.append(self._t("added") + f":{r_count}")
        if c_count: parts.append(self._t("changed") + f":{c_count}")
        if not parts: parts.append(self._t("same") + f" ({len(ll)} {self._t('lines')})")
        self.stat_lbl.config(text="  •  ".join(parts))

    def _apply_one(self):
        if not self._opcodes or not self._orig_right:
            return
        # Find next non-equal opcode
        while self._apply_idx < len(self._opcodes):
            tag, i1, i2, j1, j2 = self._opcodes[self._apply_idx]
            if tag != "equal":
                # Replace the left segment with the right segment
                result = self._orig_left[:i1] + self._orig_right[j1:j2] + self._orig_left[i2:]
                self._orig_left = result
                self._apply_idx += 1
                # Reconstitute input text and re-run diff
                self.left_input.delete("1.0", tk.END)
                self.left_input.insert("1.0", "\n".join(self._orig_left))
                self._compare()
                return
            self._apply_idx += 1
        # No more changes — left = right
        self._apply_all()

    def _apply_all(self):
        if not self._orig_right:
            return
        self.left_input.delete("1.0", tk.END)
        self.left_input.insert("1.0", "\n".join(self._orig_right))
        self._compare()

    def _clear(self):
        self.left_input.delete("1.0", tk.END); self.right_input.delete("1.0", tk.END)
        for w in [self.left_result, self.right_result]:
            w.config(state=tk.NORMAL); w.delete("1.0", tk.END); w.config(state=tk.DISABLED)
        self.stat_lbl.config(text="")

    def _swap(self):
        lt = self.left_input.get("1.0", tk.END); rt = self.right_input.get("1.0", tk.END)
        self.left_input.delete("1.0", tk.END); self.left_input.insert("1.0", rt)
        self.right_input.delete("1.0", tk.END); self.right_input.insert("1.0", lt)

    def _copy_result(self):
        text = self.left_result.get("1.0", tk.END)
        self.root.clipboard_clear(); self.root.clipboard_append(text)

    def _toggle_lang(self):
        self.lang = "en" if self.lang == "zh" else "zh"
        self.root.title(self._t("title")); self.title_lbl.config(text=self._t("title"))
        self.lang_btn.config(text="EN/中" if self.lang == "zh" else "中/EN")
        self.left_lbl.config(text=self._t("left")); self.right_lbl.config(text=self._t("right"))
        self.in_left_lbl.config(text=self._t("left")); self.in_right_lbl.config(text=self._t("right"))
        self.compare_btn.config(text=self._t("compare")); self.clear_btn.config(text=self._t("clear"))
        self.swap_btn.config(text=self._t("swap")); self.copy_btn.config(text=self._t("copy"))
        self.apply_one_btn.config(text=self._t("apply_one")); self.apply_all_btn.config(text=self._t("apply_all"))
        self._build_menu()

if __name__ == "__main__":
    TextDiff()

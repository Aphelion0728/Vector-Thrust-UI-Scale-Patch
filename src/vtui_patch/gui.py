# -*- coding: utf-8 -*-
"""图形安装向导（tkinter），支持中文 / 英文切换。"""

from __future__ import annotations

import queue
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from . import installer, patcher, steam
from .i18n import detect_system_language, get_language, set_language, tr

BG = "#1e232b"
FG = "#e8edf2"
OK = "#3ec46d"
WARN = "#f0a13c"
ERR = "#ff5f56"
LANG_LABELS = {"zh": "中文", "en": "English"}


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        set_language(detect_system_language())

        self.game_dir = tk.StringVar()
        self.status_text = tk.StringVar()
        self.step = 0
        self._busy = False
        self._log_lines: list[str] = []
        self._log_queue: queue.Queue[str] = queue.Queue()
        self._result: dict | None = None

        self.geometry("780x560")
        self.minsize(720, 520)
        self.configure(bg=BG)

        self._init_style()
        self._build_ui()
        self._auto_detect()
        self._show_step(0)
        self.after(80, self._drain_log)

    # ---------- UI ----------
    def _init_style(self):
        style = ttk.Style(self)
        if "vista" in style.theme_names():
            style.theme_use("vista")
        style.configure("TButton", font=("Microsoft YaHei UI", 10), padding=6)
        style.configure("Accent.TButton", font=("Microsoft YaHei UI", 10, "bold"),
                        padding=8)

    def _build_ui(self):
        self.title(tr("app_title"))

        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=18, pady=(14, 4))
        tk.Label(header, text=tr("app_title"), bg=BG, fg=FG,
                 font=("Microsoft YaHei UI", 15, "bold")).pack(side="left")
        lang_box = tk.Frame(header, bg=BG)
        lang_box.pack(side="right")
        tk.Label(lang_box, text=tr("language"), bg=BG, fg="#8b98a8",
                 font=("Microsoft YaHei UI", 9)).pack(side="left", padx=(0, 4))
        self.lang_combo = ttk.Combobox(
            lang_box, values=list(LANG_LABELS.values()), width=8,
            state="readonly", font=("Microsoft YaHei UI", 9))
        self.lang_combo.set(LANG_LABELS[get_language()])
        self.lang_combo.pack(side="left")
        self.lang_combo.bind("<<ComboboxSelected>>", self._on_language_change)

        self.step_label = tk.Label(self, text="", bg=BG, fg="#8b98a8",
                                   font=("Microsoft YaHei UI", 9), anchor="w")
        self.step_label.pack(fill="x", padx=18)
        tk.Label(self, text=tr("version"), bg=BG, fg="#5f6b7a",
                 font=("Microsoft YaHei UI", 8), anchor="w").pack(fill="x", padx=18)

        body = tk.Frame(self, bg="#252b34", bd=0, highlightthickness=1,
                        highlightbackground="#333a45")
        body.pack(fill="both", expand=True, padx=18, pady=8)

        # 第 0 步：欢迎
        self.page_welcome = tk.Frame(body, bg="#252b34")
        tk.Label(self.page_welcome, text=tr("welcome_text", hash=patcher.ORIGINAL_SHA256),
                 bg="#252b34", fg=FG, justify="left", anchor="nw",
                 font=("Microsoft YaHei UI", 10)).pack(
            fill="both", expand=True, padx=20, pady=18)

        # 第 1 步：目录
        self.page_dir = tk.Frame(body, bg="#252b34")
        tk.Label(self.page_dir, text=tr("dir_prompt"), bg="#252b34", fg=FG,
                 font=("Microsoft YaHei UI", 10)).pack(
            anchor="w", padx=20, pady=(20, 6))
        row = tk.Frame(self.page_dir, bg="#252b34")
        row.pack(fill="x", padx=20)
        ttk.Entry(row, textvariable=self.game_dir, font=("Consolas", 10)).pack(
            side="left", fill="x", expand=True, ipady=3)
        ttk.Button(row, text=tr("browse"), command=self._browse).pack(
            side="left", padx=(8, 0))
        ttk.Button(row, text=tr("autodetect"), command=self._auto_detect).pack(
            side="left", padx=(6, 0))
        self.status_label = tk.Label(self.page_dir, textvariable=self.status_text,
                                     bg="#252b34", fg="#8b98a8", justify="left",
                                     anchor="w", wraplength=680,
                                     font=("Microsoft YaHei UI", 9))
        self.status_label.pack(fill="x", padx=20, pady=10)

        # 第 2 步：执行
        self.page_action = tk.Frame(body, bg="#252b34")
        tk.Label(self.page_action, text=tr("action_hint"), bg="#252b34", fg=FG,
                 wraplength=680, justify="left",
                 font=("Microsoft YaHei UI", 10)).pack(
            anchor="w", padx=20, pady=(20, 14))
        btns = tk.Frame(self.page_action, bg="#252b34")
        btns.pack(anchor="w", padx=20)
        ttk.Button(btns, text=tr("btn_install"), style="Accent.TButton",
                   command=lambda: self._run("patch")).pack(side="left")
        ttk.Button(btns, text=tr("btn_restore"),
                   command=lambda: self._run("restore")).pack(side="left", padx=10)

        # 第 3 步：完成
        self.page_done = tk.Frame(body, bg="#252b34")
        self.done_label = tk.Label(self.page_done, text="", bg="#252b34", fg=FG,
                                   wraplength=680, justify="left",
                                   font=("Microsoft YaHei UI", 11))
        self.done_label.pack(anchor="w", padx=20, pady=20)

        self.pages = [self.page_welcome, self.page_dir, self.page_action,
                      self.page_done]
        for p in self.pages:
            p.place(relx=0, rely=0, relwidth=1, relheight=1)

        # 日志
        log_frame = tk.Frame(self, bg=BG)
        log_frame.pack(fill="both", padx=18, pady=(0, 6))
        self.log = tk.Text(log_frame, height=7, bg="#171b21", fg="#b9c4d0",
                           insertbackground=FG, relief="flat",
                           font=("Consolas", 9))
        self.log.pack(side="left", fill="both", expand=True)
        sb = ttk.Scrollbar(log_frame, command=self.log.yview)
        sb.pack(side="right", fill="y")
        self.log.configure(yscrollcommand=sb.set, state="disabled")

        # 导航
        nav = tk.Frame(self, bg=BG)
        nav.pack(fill="x", padx=18, pady=(0, 14))
        self.btn_back = ttk.Button(nav, text=tr("btn_back"), command=self._back)
        self.btn_back.pack(side="left")
        self.btn_close = ttk.Button(nav, text=tr("btn_close"), command=self.destroy)
        self.btn_close.pack(side="right")
        self.btn_next = ttk.Button(nav, text=tr("btn_next"), command=self._next)
        self.btn_next.pack(side="right", padx=8)

    # ---------- 语言 ----------
    def _on_language_change(self, _event=None):
        lang = "zh" if self.lang_combo.get() == LANG_LABELS["zh"] else "en"
        if self._busy:
            self.lang_combo.set(LANG_LABELS[get_language()])
            return
        if lang == get_language():
            return
        set_language(lang)
        self._rebuild()

    def _rebuild(self):
        step = self.step
        for w in self.winfo_children():
            w.destroy()
        self._build_ui()
        self._show_step(step)
        if step == 1:
            self._refresh_status()
        if step == 3 and self._result is not None:
            self._render_result()
        self.log.configure(state="normal")
        self.log.insert("end", "\n".join(self._log_lines))
        self.log.see("end")
        self.log.configure(state="disabled")

    # ---------- 流程 ----------
    def _show_step(self, step: int):
        self.step = step
        self.pages[step].tkraise()
        titles = [tr("step_welcome"), tr("step_dir"), tr("step_action"), tr("step_done")]
        self.step_label.configure(
            text=tr("step", n=step + 1, total=len(titles), title=titles[step]))
        self.btn_back.configure(
            state="normal" if step in (1, 2) and not self._busy else "disabled")
        texts = {0: tr("btn_next"), 1: tr("btn_next"),
                 2: tr("btn_start"), 3: tr("btn_close")}
        self.btn_next.configure(text=texts[step],
                                state="disabled" if self._busy else "normal")

    def _next(self):
        if self.step == 0:
            self._show_step(1)
        elif self.step == 1:
            if not self.game_dir.get().strip():
                messagebox.showwarning(tr("app_title"), tr("warn_no_dir"))
                return
            self._show_step(2)
        elif self.step == 2:
            self._run("patch")
        else:
            self.destroy()

    def _back(self):
        if self.step > 0 and not self._busy:
            self._show_step(self.step - 1)

    def _browse(self):
        d = filedialog.askdirectory(title=tr("dir_prompt"),
                                    initialdir=self.game_dir.get() or None)
        if d:
            self.game_dir.set(d)
            self._refresh_status()

    def _auto_detect(self):
        dirs = steam.find_game_dirs()
        if dirs:
            self.game_dir.set(str(dirs[0]))
        self._refresh_status()

    def _refresh_status(self):
        d = self.game_dir.get().strip()
        if not d:
            self.status_text.set(tr("status_no_dir"))
            self.status_label.configure(fg=WARN)
            return
        try:
            info = installer.check(Path(d))
        except Exception as exc:
            self.status_text.set(tr("status_read_error", err=exc))
            self.status_label.configure(fg=ERR)
            return
        status = info["status"]
        if status == "original":
            msg, fg = tr("status_original"), OK
        elif status == "patched":
            msg, fg = tr("status_patched"), OK
        elif status == "unknown":
            msg, fg = tr("status_unknown"), WARN
        else:
            msg, fg = tr("status_invalid"), ERR
        msg += "\n" + tr("status_sha", sha=info["sha256"])
        if info["backup"]:
            state = tr("state_valid") if info["backup_valid"] else tr("state_invalid")
            msg += "\n" + tr("status_backup", path=info["backup"], state=state)
        self.status_text.set(msg)
        self.status_label.configure(fg=fg)

    # ---------- 执行 ----------
    def _append_log(self, text: str):
        self._log_queue.put(text)

    def _drain_log(self):
        try:
            while True:
                line = self._log_queue.get_nowait()
                self._log_lines.append(line)
                self.log.configure(state="normal")
                self.log.insert("end", line + "\n")
                self.log.see("end")
                self.log.configure(state="disabled")
        except queue.Empty:
            pass
        self.after(80, self._drain_log)

    def _run(self, kind: str):
        if self._busy:
            return
        d = self.game_dir.get().strip()
        if not d:
            messagebox.showwarning(tr("app_title"), tr("warn_no_dir"))
            return
        self._busy = True
        self._result = None
        self._show_step(3)
        self.done_label.configure(text=tr("processing"), fg=FG)
        self._append_log(tr("log_start_patch" if kind == "patch" else "log_start_restore"))

        def worker():
            log = installer.Logger(callback=self._append_log)
            try:
                if kind == "patch":
                    installer.install(Path(d), log)
                    self._result = {"kind": "patch"}
                else:
                    installer.restore(Path(d), log)
                    self._result = {"kind": "restore"}
            except Exception as exc:
                self._append_log(str(exc))
                self._result = {"kind": "error", "err": str(exc)}
            finally:
                log.close()
            self.after(0, self._finish)

        threading.Thread(target=worker, daemon=True).start()

    def _finish(self):
        self._busy = False
        self.btn_next.configure(text=tr("btn_close"), state="normal")
        self._render_result()
        self._refresh_status()

    def _render_result(self):
        kind = self._result.get("kind") if self._result else None
        if kind == "patch":
            self.done_label.configure(text=tr("done_install"), fg=OK)
        elif kind == "restore":
            self.done_label.configure(text=tr("done_restore"), fg=OK)
        elif kind == "error":
            self.done_label.configure(
                text=tr("done_failed", err=self._result["err"]), fg=ERR)
        else:
            self.done_label.configure(text=tr("processing"), fg=FG)

    def run(self):
        self.mainloop()


def main():
    App().run()

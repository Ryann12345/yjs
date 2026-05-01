import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime
from typing import Optional, List

from models import Goal, GoalType, GoalStatus
from gui.styles import Colors, Fonts, Styles


class GoalDialog(tk.Toplevel):
    def __init__(self, parent, goal: Optional[Goal] = None, on_save=None):
        super().__init__(parent)
        self.goal = goal
        self.on_save = on_save
        self.result = None

        self.title("添加目标" if goal is None else "编辑目标")
        self.geometry("500x500")
        self.resizable(False, False)
        self.configure(bg=Colors.BG_MAIN)

        self.transient(parent)

        self._create_widgets()
        if self.goal:
            self._load_goal_data()

        self.center_window()

        self.focus_set()

    def center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')

    def _create_widgets(self):
        main_frame = tk.Frame(self, bg=Colors.BG_MAIN, padx=30, pady=25)
        main_frame.pack(fill=tk.BOTH, expand=True)

        title_label = tk.Label(
            main_frame,
            text="添加新目标" if self.goal is None else "编辑目标",
            font=(Fonts.FAMILY, 16, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_MAIN
        )
        title_label.pack(pady=(0, 20), anchor=tk.W)

        form_frame = tk.Frame(main_frame, bg=Colors.BG_MAIN)
        form_frame.pack(fill=tk.X)

        tk.Label(form_frame, text="目标名称：", bg=Colors.BG_MAIN, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL)).grid(row=0, column=0, sticky=tk.W, pady=8)
        self.name_entry = tk.Entry(form_frame, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=35)
        self.name_entry.grid(row=0, column=1, sticky=tk.EW, pady=8, padx=(10, 0))

        tk.Label(form_frame, text="目标类型：", bg=Colors.BG_MAIN, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL)).grid(row=1, column=0, sticky=tk.W, pady=8)
        type_values = [t.value for t in GoalType]
        self.type_combo = ttk.Combobox(form_frame, values=type_values, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=33, state="readonly")
        self.type_combo.set(GoalType.OTHER.value)
        self.type_combo.grid(row=1, column=1, sticky=tk.EW, pady=8, padx=(10, 0))

        tk.Label(form_frame, text="优先级：", bg=Colors.BG_MAIN, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL)).grid(row=2, column=0, sticky=tk.W, pady=8)
        priority_values = ["高", "中", "低"]
        self.priority_combo = ttk.Combobox(form_frame, values=priority_values, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=33, state="readonly")
        self.priority_combo.set("中")
        self.priority_combo.grid(row=2, column=1, sticky=tk.EW, pady=8, padx=(10, 0))

        tk.Label(form_frame, text="目标日期：", bg=Colors.BG_MAIN, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL)).grid(row=3, column=0, sticky=tk.W, pady=8)
        date_frame = tk.Frame(form_frame, bg=Colors.BG_MAIN)
        date_frame.grid(row=3, column=1, sticky=tk.W, pady=8, padx=(10, 0))
        self.target_date_var = tk.StringVar(value="")
        self.target_date_entry = tk.Entry(date_frame, textvariable=self.target_date_var, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=15)
        self.target_date_entry.pack(side=tk.LEFT)
        tk.Label(date_frame, text=" (YYYY-MM-DD，可选)", bg=Colors.BG_MAIN, fg=Colors.TEXT_SECONDARY, font=(Fonts.FAMILY, Fonts.SIZE_SMALL)).pack(side=tk.LEFT)

        tk.Label(form_frame, text="状态：", bg=Colors.BG_MAIN, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL)).grid(row=4, column=0, sticky=tk.W, pady=8)
        status_values = [s.value for s in GoalStatus]
        self.status_combo = ttk.Combobox(form_frame, values=status_values, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=33, state="readonly")
        self.status_combo.set(GoalStatus.NOT_STARTED.value)
        self.status_combo.grid(row=4, column=1, sticky=tk.EW, pady=8, padx=(10, 0))

        tk.Label(form_frame, text="进度(%)：", bg=Colors.BG_MAIN, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL)).grid(row=5, column=0, sticky=tk.W, pady=8)
        self.progress_var = tk.StringVar(value="0")
        self.progress_spinbox = tk.Spinbox(form_frame, from_=0, to=100, textvariable=self.progress_var, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=10)
        self.progress_spinbox.grid(row=5, column=1, sticky=tk.W, pady=8, padx=(10, 0))

        tk.Label(form_frame, text="描述：", bg=Colors.BG_MAIN, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL)).grid(row=6, column=0, sticky=tk.NW, pady=8)
        self.desc_text = tk.Text(form_frame, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=35, height=4, wrap=tk.WORD)
        self.desc_text.grid(row=6, column=1, sticky=tk.EW, pady=8, padx=(10, 0))

        form_frame.columnconfigure(1, weight=1)

        button_frame = tk.Frame(main_frame, bg=Colors.BG_MAIN)
        button_frame.pack(fill=tk.X, pady=(30, 0))

        save_btn = tk.Button(
            button_frame,
            text="保存",
            bg=Colors.ACCENT_PRIMARY,
            fg="#ffffff",
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_BOLD),
            relief=tk.FLAT,
            padx=25,
            pady=10,
            cursor="hand2",
            command=self._save
        )
        save_btn.pack(side=tk.RIGHT)

        cancel_btn = tk.Button(
            button_frame,
            text="取消",
            bg=Colors.BG_CARD,
            fg=Colors.TEXT_PRIMARY,
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
            relief=tk.SOLID,
            bd=1,
            padx=25,
            pady=10,
            cursor="hand2",
            command=self.destroy
        )
        cancel_btn.pack(side=tk.RIGHT, padx=(0, 10))

    def _load_goal_data(self):
        self.name_entry.insert(0, self.goal.name)
        self.type_combo.set(self.goal.goal_type.value)
        self.priority_combo.set(self.goal.priority)
        self.status_combo.set(self.goal.status.value)
        
        if self.goal.target_date:
            self.target_date_var.set(self.goal.target_date.isoformat())
        
        self.progress_var.set(str(int(self.goal.progress)))
        
        if self.goal.description:
            self.desc_text.insert(tk.END, self.goal.description)

    def _parse_date(self, date_str: str) -> Optional[date]:
        if not date_str or not date_str.strip():
            return None
        try:
            return datetime.strptime(date_str.strip(), "%Y-%m-%d").date()
        except ValueError:
            return None

    def _save(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showerror("错误", "请输入目标名称")
            return

        description = self.desc_text.get("1.0", tk.END).strip() or None

        goal_type = GoalType.OTHER
        for t in GoalType:
            if t.value == self.type_combo.get():
                goal_type = t
                break

        status = GoalStatus.NOT_STARTED
        for s in GoalStatus:
            if s.value == self.status_combo.get():
                status = s
                break

        target_date = self._parse_date(self.target_date_var.get())
        priority = self.priority_combo.get()

        try:
            progress = float(self.progress_var.get())
            progress = max(0, min(100, progress))
        except ValueError:
            progress = 0.0

        if self.goal is None:
            goal = Goal(
                name=name,
                description=description,
                goal_type=goal_type,
                status=status,
                target_date=target_date,
                progress=progress,
                priority=priority
            )
        else:
            goal = self.goal
            goal.update(
                name=name,
                description=description,
                goal_type=goal_type,
                status=status,
                target_date=target_date,
                progress=progress,
                priority=priority
            )

        self.result = goal
        if self.on_save:
            self.on_save(goal)
        self.destroy()

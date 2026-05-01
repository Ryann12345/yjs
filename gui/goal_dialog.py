import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime
from typing import Optional, Callable

from models import Goal, GoalType, GoalStatus
from gui.styles import Colors, Fonts, Spacing, Styles


class GoalDialog(tk.Toplevel):
    def __init__(self, parent, goal: Optional[Goal] = None, 
                 on_save: Callable[[Goal], None] = None, 
                 on_cancel: Callable[[], None] = None):
        super().__init__(parent)
        self.goal = goal
        self.on_save = on_save
        self.on_cancel = on_cancel
        self.result = None

        self.title("新建目标" if goal is None else "编辑目标")
        self.geometry("520x580")
        self.resizable(False, False)
        self.configure(bg=Colors.BG_MAIN)

        self.transient(parent)
        self.grab_set()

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
        header_frame = tk.Frame(self, bg=Colors.BG_CARD)
        header_frame.pack(fill=tk.X)
        header_frame.configure(highlightbackground=Colors.BORDER_COLOR, highlightthickness=1)

        title_label = tk.Label(
            header_frame,
            text="  🎯  新建目标" if self.goal is None else "  ✏️  编辑目标",
            font=(Fonts.FAMILY_TITLE, Fonts.SIZE_H3, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        title_label.pack(padx=Spacing.XL, pady=Spacing.LG, anchor=tk.W)

        canvas = tk.Canvas(self, bg=Colors.BG_MAIN, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=Colors.BG_MAIN)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor=tk.NW)
        canvas.configure(yscrollcommand=scrollbar.set)

        form_frame = tk.Frame(scrollable_frame, bg=Colors.BG_MAIN)
        form_frame.pack(fill=tk.BOTH, expand=True, padx=Spacing.XL, pady=Spacing.MD)

        label_style = {"bg": Colors.BG_MAIN, "font": (Fonts.FAMILY, Fonts.SIZE_SMALL, Fonts.WEIGHT_SEMIBOLD), "fg": Colors.TEXT_PRIMARY}
        field_style = {"bg": Colors.BG_MAIN, "font": (Fonts.FAMILY, Fonts.SIZE_NORMAL)}

        name_container = tk.Frame(form_frame, bg=Colors.BG_MAIN)
        name_container.pack(fill=tk.X, pady=(0, Spacing.MD))
        tk.Label(name_container, text="目标名称 *", **label_style).pack(anchor=tk.W)
        self.name_entry = tk.Entry(name_container, **field_style, relief=tk.SOLID, bd=1, highlightbackground=Colors.BORDER_COLOR)
        self.name_entry.pack(fill=tk.X, pady=(Spacing.SM, 0), ipady=6)

        type_container = tk.Frame(form_frame, bg=Colors.BG_MAIN)
        type_container.pack(fill=tk.X, pady=(0, Spacing.MD))
        tk.Label(type_container, text="目标类型", **label_style).pack(anchor=tk.W)
        type_values = [t.value for t in GoalType]
        self.type_combo = ttk.Combobox(type_container, values=type_values, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=33, state="readonly")
        self.type_combo.set(GoalType.OTHER.value)
        self.type_combo.pack(fill=tk.X, pady=(Spacing.SM, 0))

        priority_container = tk.Frame(form_frame, bg=Colors.BG_MAIN)
        priority_container.pack(fill=tk.X, pady=(0, Spacing.MD))
        tk.Label(priority_container, text="优先级", **label_style).pack(anchor=tk.W)
        priority_values = ["高", "中", "低"]
        self.priority_combo = ttk.Combobox(priority_container, values=priority_values, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=33, state="readonly")
        self.priority_combo.set("中")
        self.priority_combo.pack(fill=tk.X, pady=(Spacing.SM, 0))

        target_date_container = tk.Frame(form_frame, bg=Colors.BG_MAIN)
        target_date_container.pack(fill=tk.X, pady=(0, Spacing.MD))
        tk.Label(target_date_container, text="目标日期 (可选)", **label_style).pack(anchor=tk.W)
        self.target_date_var = tk.StringVar(value="")
        self.target_date_entry = tk.Entry(target_date_container, textvariable=self.target_date_var, **field_style, relief=tk.SOLID, bd=1, width=15)
        self.target_date_entry.pack(fill=tk.X, pady=(Spacing.SM, 0), ipady=6)
        tk.Label(target_date_container, text="格式: YYYY-MM-DD", bg=Colors.BG_MAIN, fg=Colors.TEXT_SECONDARY, font=(Fonts.FAMILY, Fonts.SIZE_TINY)).pack(anchor=tk.W, pady=(Spacing.XS, 0))

        status_container = tk.Frame(form_frame, bg=Colors.BG_MAIN)
        status_container.pack(fill=tk.X, pady=(0, Spacing.MD))
        tk.Label(status_container, text="状态", **label_style).pack(anchor=tk.W)
        status_values = [s.value for s in GoalStatus]
        self.status_combo = ttk.Combobox(status_container, values=status_values, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=33, state="readonly")
        self.status_combo.set(GoalStatus.NOT_STARTED.value)
        self.status_combo.pack(fill=tk.X, pady=(Spacing.SM, 0))

        progress_container = tk.Frame(form_frame, bg=Colors.BG_MAIN)
        progress_container.pack(fill=tk.X, pady=(0, Spacing.MD))
        tk.Label(progress_container, text="进度 (%)", **label_style).pack(anchor=tk.W)
        self.progress_var = tk.StringVar(value="0")
        self.progress_spinbox = tk.Spinbox(progress_container, from_=0, to=100, textvariable=self.progress_var, 
                                            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=10, relief=tk.SOLID, bd=1)
        self.progress_spinbox.pack(anchor=tk.W, pady=(Spacing.SM, 0), ipady=4)

        desc_container = tk.Frame(form_frame, bg=Colors.BG_MAIN)
        desc_container.pack(fill=tk.X, pady=(0, Spacing.MD))
        tk.Label(desc_container, text="描述 (可选)", **label_style).pack(anchor=tk.W)
        self.desc_text = tk.Text(desc_container, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=35, height=4, 
                                  wrap=tk.WORD, relief=tk.SOLID, bd=1, highlightbackground=Colors.BORDER_COLOR)
        self.desc_text.pack(fill=tk.X, pady=(Spacing.SM, 0))

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        button_frame = tk.Frame(self, bg=Colors.BG_CARD)
        button_frame.pack(fill=tk.X, side=tk.BOTTOM)
        button_frame.configure(highlightbackground=Colors.BORDER_COLOR, highlightthickness=1)

        btn_container = tk.Frame(button_frame, bg=Colors.BG_CARD)
        btn_container.pack(fill=tk.X, padx=Spacing.XL, pady=Spacing.MD)

        save_btn = tk.Button(
            btn_container,
            text="  保存  ",
            **Styles.get_button_style(primary=True)
        )
        save_btn.configure(command=self._save)
        save_btn.pack(side=tk.RIGHT)

        cancel_btn = tk.Button(
            btn_container,
            text="  取消  ",
            **Styles.get_button_style()
        )
        cancel_btn.configure(command=self._cancel)
        cancel_btn.pack(side=tk.RIGHT, padx=(0, Spacing.SM))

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

    def _cancel(self):
        if self.on_cancel:
            self.on_cancel()
        self.destroy()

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

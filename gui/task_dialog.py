import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime
from typing import Optional, Callable

from models import Task, TaskType, TaskStatus, Priority
from gui.styles import Colors, Fonts, Spacing, Styles


class TaskDialog(tk.Toplevel):
    def __init__(self, parent, task: Optional[Task] = None, 
                 on_save: Callable[[Task], None] = None, 
                 on_cancel: Callable[[], None] = None):
        super().__init__(parent)
        self.task = task
        self.on_save = on_save
        self.on_cancel = on_cancel
        self.result = None

        self.title("新建任务" if task is None else "编辑任务")
        self.geometry("520x600")
        self.resizable(False, False)
        self.configure(bg=Colors.BG_MAIN)

        self.transient(parent)
        self.grab_set()

        self._create_widgets()
        if self.task:
            self._load_task_data()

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
            text="  📋  新建任务" if self.task is None else "  ✏️  编辑任务",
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

        field_style = {"bg": Colors.BG_MAIN, "font": (Fonts.FAMILY, Fonts.SIZE_NORMAL)}
        label_style = {"bg": Colors.BG_MAIN, "font": (Fonts.FAMILY, Fonts.SIZE_SMALL, Fonts.WEIGHT_SEMIBOLD), "fg": Colors.TEXT_PRIMARY}

        title_container = tk.Frame(form_frame, bg=Colors.BG_MAIN)
        title_container.pack(fill=tk.X, pady=(0, Spacing.MD))
        tk.Label(title_container, text="任务标题 *", **label_style).pack(anchor=tk.W)
        self.title_entry = tk.Entry(title_container, **field_style, relief=tk.SOLID, bd=1, highlightbackground=Colors.BORDER_COLOR)
        self.title_entry.pack(fill=tk.X, pady=(Spacing.SM, 0), ipady=6)

        type_container = tk.Frame(form_frame, bg=Colors.BG_MAIN)
        type_container.pack(fill=tk.X, pady=(0, Spacing.MD))
        tk.Label(type_container, text="任务类型", **label_style).pack(anchor=tk.W)
        type_values = [t.value for t in TaskType]
        self.type_combo = ttk.Combobox(type_container, values=type_values, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=33, state="readonly")
        self.type_combo.set(TaskType.OTHER.value)
        self.type_combo.pack(fill=tk.X, pady=(Spacing.SM, 0))

        priority_container = tk.Frame(form_frame, bg=Colors.BG_MAIN)
        priority_container.pack(fill=tk.X, pady=(0, Spacing.MD))
        tk.Label(priority_container, text="优先级", **label_style).pack(anchor=tk.W)
        priority_values = [p.value for p in Priority]
        self.priority_combo = ttk.Combobox(priority_container, values=priority_values, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=33, state="readonly")
        self.priority_combo.set(Priority.MEDIUM.value)
        self.priority_combo.pack(fill=tk.X, pady=(Spacing.SM, 0))

        dates_container = tk.Frame(form_frame, bg=Colors.BG_MAIN)
        dates_container.pack(fill=tk.X, pady=(0, Spacing.MD))

        start_container = tk.Frame(dates_container, bg=Colors.BG_MAIN)
        start_container.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, Spacing.MD))
        tk.Label(start_container, text="开始日期", **label_style).pack(anchor=tk.W)
        today = date.today()
        self.start_date_var = tk.StringVar(value=today.isoformat())
        self.start_date_entry = tk.Entry(start_container, textvariable=self.start_date_var, **field_style, relief=tk.SOLID, bd=1, width=12)
        self.start_date_entry.pack(fill=tk.X, pady=(Spacing.SM, 0), ipady=6)

        end_container = tk.Frame(dates_container, bg=Colors.BG_MAIN)
        end_container.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(end_container, text="截止日期 (可选)", **label_style).pack(anchor=tk.W)
        self.end_date_var = tk.StringVar(value="")
        self.end_date_entry = tk.Entry(end_container, textvariable=self.end_date_var, **field_style, relief=tk.SOLID, bd=1, width=12)
        self.end_date_entry.pack(fill=tk.X, pady=(Spacing.SM, 0), ipady=6)

        status_container = tk.Frame(form_frame, bg=Colors.BG_MAIN)
        status_container.pack(fill=tk.X, pady=(0, Spacing.MD))
        tk.Label(status_container, text="状态", **label_style).pack(anchor=tk.W)
        status_values = [s.value for s in TaskStatus]
        self.status_combo = ttk.Combobox(status_container, values=status_values, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=33, state="readonly")
        self.status_combo.set(TaskStatus.PENDING.value)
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

    def _load_task_data(self):
        self.title_entry.insert(0, self.task.title)
        self.type_combo.set(self.task.task_type.value)
        self.priority_combo.set(self.task.priority.value)
        self.status_combo.set(self.task.status.value)
        
        if self.task.start_date:
            self.start_date_var.set(self.task.start_date.isoformat())
        
        if self.task.end_date:
            self.end_date_var.set(self.task.end_date.isoformat())
        
        self.progress_var.set(str(int(self.task.progress)))
        
        if self.task.description:
            self.desc_text.insert(tk.END, self.task.description)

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
        title = self.title_entry.get().strip()
        if not title:
            messagebox.showerror("错误", "请输入任务标题")
            return

        description = self.desc_text.get("1.0", tk.END).strip() or None

        task_type = TaskType.OTHER
        for t in TaskType:
            if t.value == self.type_combo.get():
                task_type = t
                break

        priority = Priority.MEDIUM
        for p in Priority:
            if p.value == self.priority_combo.get():
                priority = p
                break

        status = TaskStatus.PENDING
        for s in TaskStatus:
            if s.value == self.status_combo.get():
                status = s
                break

        start_date = self._parse_date(self.start_date_var.get())
        end_date = self._parse_date(self.end_date_var.get())

        try:
            progress = float(self.progress_var.get())
            progress = max(0, min(100, progress))
        except ValueError:
            progress = 0.0

        if self.task is None:
            task = Task(
                title=title,
                description=description,
                task_type=task_type,
                priority=priority,
                status=status,
                start_date=start_date,
                end_date=end_date,
                progress=progress
            )
        else:
            task = self.task
            task.update(
                title=title,
                description=description,
                task_type=task_type,
                priority=priority,
                status=status,
                start_date=start_date,
                end_date=end_date,
                progress=progress
            )

        self.result = task
        if self.on_save:
            self.on_save(task)
        self.destroy()

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime
from typing import Optional

from models import Task, TaskType, TaskStatus, Priority
from gui.styles import Colors, Fonts, Styles


class TaskDialog(tk.Toplevel):
    def __init__(self, parent, task: Optional[Task] = None, on_save=None):
        super().__init__(parent)
        self.task = task
        self.on_save = on_save
        self.result = None

        self.title("添加任务" if task is None else "编辑任务")
        self.geometry("500x550")
        self.resizable(False, False)
        self.configure(bg=Colors.BG_MAIN)

        self.transient(parent)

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
        main_frame = tk.Frame(self, bg=Colors.BG_MAIN, padx=30, pady=25)
        main_frame.pack(fill=tk.BOTH, expand=True)

        title_label = tk.Label(
            main_frame,
            text="添加新任务" if self.task is None else "编辑任务",
            font=(Fonts.FAMILY, 16, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_MAIN
        )
        title_label.pack(pady=(0, 20), anchor=tk.W)

        form_frame = tk.Frame(main_frame, bg=Colors.BG_MAIN)
        form_frame.pack(fill=tk.X)

        tk.Label(form_frame, text="任务标题：", bg=Colors.BG_MAIN, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL)).grid(row=0, column=0, sticky=tk.W, pady=8)
        self.title_entry = tk.Entry(form_frame, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=35)
        self.title_entry.grid(row=0, column=1, sticky=tk.EW, pady=8, padx=(10, 0))

        tk.Label(form_frame, text="任务类型：", bg=Colors.BG_MAIN, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL)).grid(row=1, column=0, sticky=tk.W, pady=8)
        type_values = [t.value for t in TaskType]
        self.type_combo = ttk.Combobox(form_frame, values=type_values, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=33, state="readonly")
        self.type_combo.set(TaskType.OTHER.value)
        self.type_combo.grid(row=1, column=1, sticky=tk.EW, pady=8, padx=(10, 0))

        tk.Label(form_frame, text="优先级：", bg=Colors.BG_MAIN, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL)).grid(row=2, column=0, sticky=tk.W, pady=8)
        priority_values = [p.value for p in Priority]
        self.priority_combo = ttk.Combobox(form_frame, values=priority_values, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=33, state="readonly")
        self.priority_combo.set(Priority.MEDIUM.value)
        self.priority_combo.grid(row=2, column=1, sticky=tk.EW, pady=8, padx=(10, 0))

        tk.Label(form_frame, text="开始日期：", bg=Colors.BG_MAIN, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL)).grid(row=3, column=0, sticky=tk.W, pady=8)
        date_frame = tk.Frame(form_frame, bg=Colors.BG_MAIN)
        date_frame.grid(row=3, column=1, sticky=tk.W, pady=8, padx=(10, 0))
        today = date.today()
        self.start_date_var = tk.StringVar(value=today.isoformat())
        self.start_date_entry = tk.Entry(date_frame, textvariable=self.start_date_var, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=15)
        self.start_date_entry.pack(side=tk.LEFT)
        tk.Label(date_frame, text=" (YYYY-MM-DD)", bg=Colors.BG_MAIN, fg=Colors.TEXT_SECONDARY, font=(Fonts.FAMILY, Fonts.SIZE_SMALL)).pack(side=tk.LEFT)

        tk.Label(form_frame, text="截止日期：", bg=Colors.BG_MAIN, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL)).grid(row=4, column=0, sticky=tk.W, pady=8)
        end_date_frame = tk.Frame(form_frame, bg=Colors.BG_MAIN)
        end_date_frame.grid(row=4, column=1, sticky=tk.W, pady=8, padx=(10, 0))
        self.end_date_var = tk.StringVar(value="")
        self.end_date_entry = tk.Entry(end_date_frame, textvariable=self.end_date_var, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=15)
        self.end_date_entry.pack(side=tk.LEFT)
        tk.Label(end_date_frame, text=" (可选)", bg=Colors.BG_MAIN, fg=Colors.TEXT_SECONDARY, font=(Fonts.FAMILY, Fonts.SIZE_SMALL)).pack(side=tk.LEFT)

        tk.Label(form_frame, text="状态：", bg=Colors.BG_MAIN, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL)).grid(row=5, column=0, sticky=tk.W, pady=8)
        status_values = [s.value for s in TaskStatus]
        self.status_combo = ttk.Combobox(form_frame, values=status_values, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=33, state="readonly")
        self.status_combo.set(TaskStatus.PENDING.value)
        self.status_combo.grid(row=5, column=1, sticky=tk.EW, pady=8, padx=(10, 0))

        tk.Label(form_frame, text="进度(%)：", bg=Colors.BG_MAIN, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL)).grid(row=6, column=0, sticky=tk.W, pady=8)
        self.progress_var = tk.StringVar(value="0")
        self.progress_spinbox = tk.Spinbox(form_frame, from_=0, to=100, textvariable=self.progress_var, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=10)
        self.progress_spinbox.grid(row=6, column=1, sticky=tk.W, pady=8, padx=(10, 0))

        tk.Label(form_frame, text="描述：", bg=Colors.BG_MAIN, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL)).grid(row=7, column=0, sticky=tk.NW, pady=8)
        self.desc_text = tk.Text(form_frame, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=35, height=4, wrap=tk.WORD)
        self.desc_text.grid(row=7, column=1, sticky=tk.EW, pady=8, padx=(10, 0))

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

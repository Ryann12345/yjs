import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, timedelta
from typing import Optional, Callable

from models import Task, TaskStatus, TaskType, Priority
from gui.styles import Colors, Fonts, Spacing, Styles


class TaskDialog:
    def __init__(self, parent, data_manager, task: Optional[Task] = None, 
                 on_save: Callable[[Task], None] = None, 
                 on_delete: Callable[[Task], None] = None):
        self.parent = parent
        self.data_manager = data_manager
        self.task = task
        self.on_save = on_save
        self.on_delete = on_delete
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("编辑任务" if task else "新建任务")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        screen_width = parent.winfo_screenwidth()
        screen_height = parent.winfo_screenheight()
        dialog_width = 520
        dialog_height = 580
        x = (screen_width - dialog_width) // 2
        y = (screen_height - dialog_height) // 2
        self.dialog.geometry(f"{dialog_width}x{dialog_height}+{x}+{y}")
        self.dialog.resizable(False, False)
        self.dialog.configure(bg=Colors.BG_CARD)
        
        self._create_widgets()
        
        if task:
            self._load_task_data()
        
        self.dialog.wait_window(self.dialog)

    def _create_widgets(self):
        main_frame = tk.Frame(self.dialog, bg=Colors.BG_CARD)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=Spacing.XXL, pady=Spacing.XL)

        header_frame = tk.Frame(main_frame, bg=Colors.BG_CARD)
        header_frame.pack(fill=tk.X, pady=(0, Spacing.LG))

        title_label = tk.Label(
            header_frame,
            text="编辑任务" if self.task else "新建任务",
            font=(Fonts.FAMILY_TITLE, Fonts.SIZE_LARGE, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        title_label.pack(anchor=tk.W)

        content_frame = tk.Frame(main_frame, bg=Colors.BG_CARD)
        content_frame.pack(fill=tk.BOTH, expand=True)

        title_frame = tk.Frame(content_frame, bg=Colors.BG_CARD)
        title_frame.pack(fill=tk.X, pady=(0, Spacing.MD))

        title_label = tk.Label(
            title_frame,
            text="任务标题",
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        title_label.pack(anchor=tk.W, pady=(0, Spacing.XS))

        self.title_entry = tk.Entry(
            title_frame,
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
            bg=Colors.BG_CARD_LIGHT,
            fg=Colors.TEXT_PRIMARY,
            insertbackground=Colors.TEXT_PRIMARY,
            relief=tk.FLAT,
            highlightthickness=1,
            highlightbackground=Colors.BORDER_COLOR,
            highlightcolor=Colors.ACCENT_PRIMARY
        )
        self.title_entry.pack(fill=tk.X, ipady=Spacing.MD)

        type_frame = tk.Frame(content_frame, bg=Colors.BG_CARD)
        type_frame.pack(fill=tk.X, pady=(0, Spacing.MD))

        type_label = tk.Label(
            type_frame,
            text="任务类型",
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        type_label.pack(anchor=tk.W, pady=(0, Spacing.XS))

        self.type_var = tk.StringVar(value="学习")
        type_options = [t.value for t in TaskType]
        
        type_container = tk.Frame(type_frame, bg=Colors.BG_CARD_LIGHT)
        type_container.pack(fill=tk.X)
        type_container.configure(highlightbackground=Colors.BORDER_COLOR, highlightthickness=1)

        self.type_combobox = ttk.Combobox(
            type_container,
            textvariable=self.type_var,
            values=type_options,
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
            state="readonly"
        )
        self.type_combobox.pack(fill=tk.X, padx=Spacing.MD, pady=Spacing.MD)

        priority_frame = tk.Frame(content_frame, bg=Colors.BG_CARD)
        priority_frame.pack(fill=tk.X, pady=(0, Spacing.MD))

        priority_label = tk.Label(
            priority_frame,
            text="优先级",
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        priority_label.pack(anchor=tk.W, pady=(0, Spacing.XS))

        self.priority_var = tk.StringVar(value="中")
        priority_options = [p.value for p in Priority]
        
        priority_container = tk.Frame(priority_frame, bg=Colors.BG_CARD_LIGHT)
        priority_container.pack(fill=tk.X)
        priority_container.configure(highlightbackground=Colors.BORDER_COLOR, highlightthickness=1)

        self.priority_combobox = ttk.Combobox(
            priority_container,
            textvariable=self.priority_var,
            values=priority_options,
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
            state="readonly"
        )
        self.priority_combobox.pack(fill=tk.X, padx=Spacing.MD, pady=Spacing.MD)

        date_frame = tk.Frame(content_frame, bg=Colors.BG_CARD)
        date_frame.pack(fill=tk.X, pady=(0, Spacing.MD))

        date_label = tk.Label(
            date_frame,
            text="截止日期",
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        date_label.pack(anchor=tk.W, pady=(0, Spacing.XS))

        self.end_date_var = tk.StringVar()
        
        date_container = tk.Frame(date_frame, bg=Colors.BG_CARD_LIGHT)
        date_container.pack(fill=tk.X)
        date_container.configure(highlightbackground=Colors.BORDER_COLOR, highlightthickness=1)

        self.end_date_entry = tk.Entry(
            date_container,
            textvariable=self.end_date_var,
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
            bg=Colors.BG_CARD_LIGHT,
            fg=Colors.TEXT_PRIMARY,
            insertbackground=Colors.TEXT_PRIMARY,
            relief=tk.FLAT
        )
        self.end_date_entry.pack(fill=tk.X, padx=Spacing.MD, pady=Spacing.MD)

        desc_frame = tk.Frame(content_frame, bg=Colors.BG_CARD)
        desc_frame.pack(fill=tk.BOTH, expand=True, pady=(0, Spacing.MD))

        desc_label = tk.Label(
            desc_frame,
            text="任务描述",
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        desc_label.pack(anchor=tk.W, pady=(0, Spacing.XS))

        desc_container = tk.Frame(desc_frame, bg=Colors.BG_CARD_LIGHT)
        desc_container.pack(fill=tk.BOTH, expand=True)
        desc_container.configure(highlightbackground=Colors.BORDER_COLOR, highlightthickness=1)

        self.desc_text = tk.Text(
            desc_container,
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
            bg=Colors.BG_CARD_LIGHT,
            fg=Colors.TEXT_PRIMARY,
            insertbackground=Colors.TEXT_PRIMARY,
            relief=tk.FLAT,
            wrap=tk.WORD,
            height=4
        )
        self.desc_text.pack(fill=tk.BOTH, expand=True, padx=Spacing.MD, pady=Spacing.MD)

        button_frame = tk.Frame(main_frame, bg=Colors.BG_CARD)
        button_frame.pack(fill=tk.X, pady=(Spacing.MD, 0))

        if self.task and self.on_delete:
            delete_btn = tk.Button(
                button_frame,
                text="删除任务",
                bg=Colors.BG_CARD_LIGHT,
                fg=Colors.ACCENT_DANGER,
                font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
                relief=tk.FLAT,
                bd=0,
                padx=Spacing.XL,
                pady=Spacing.LG,
                cursor="hand2",
                activebackground=Colors.BG_HOVER,
                activeforeground=Colors.ACCENT_DANGER,
                command=self._delete_task
            )
            delete_btn.pack(side=tk.LEFT)

        btn_right_frame = tk.Frame(button_frame, bg=Colors.BG_CARD)
        btn_right_frame.pack(side=tk.RIGHT)

        cancel_btn = tk.Button(
            btn_right_frame,
            text="取消",
            bg=Colors.BG_CARD_LIGHT,
            fg=Colors.TEXT_SECONDARY,
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
            relief=tk.FLAT,
            bd=0,
            padx=Spacing.XL,
            pady=Spacing.LG,
            cursor="hand2",
            activebackground=Colors.BG_HOVER,
            activeforeground=Colors.TEXT_PRIMARY,
            command=self.dialog.destroy
        )
        cancel_btn.pack(side=tk.LEFT, padx=(0, Spacing.SM))

        save_btn = tk.Button(
            btn_right_frame,
            text="保存任务",
            bg=Colors.ACCENT_PRIMARY,
            fg="#ffffff",
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
            relief=tk.FLAT,
            bd=0,
            padx=Spacing.XL,
            pady=Spacing.LG,
            cursor="hand2",
            activebackground=Colors.ACCENT_HOVER,
            activeforeground="#ffffff",
            command=self._save_task
        )
        save_btn.pack(side=tk.LEFT)

    def _load_task_data(self):
        if self.task:
            self.title_entry.insert(0, self.task.title)
            self.type_var.set(self.task.task_type.value)
            self.priority_var.set(self.task.priority.value)
            
            if self.task.end_date:
                self.end_date_var.set(self.task.end_date.strftime("%Y-%m-%d"))
            
            if self.task.description:
                self.desc_text.insert(tk.END, self.task.description)

    def _save_task(self):
        title = self.title_entry.get().strip()
        if not title:
            messagebox.showerror("错误", "请输入任务标题", parent=self.dialog)
            return

        task_type = TaskType(self.type_var.get())
        priority = Priority(self.priority_var.get())

        end_date_str = self.end_date_var.get().strip()
        end_date = None
        if end_date_str:
            try:
                end_date = date.fromisoformat(end_date_str)
            except ValueError:
                messagebox.showerror("错误", "请输入正确的日期格式 (YYYY-MM-DD)", parent=self.dialog)
                return

        description = self.desc_text.get("1.0", tk.END).strip()

        if self.task:
            self.task.title = title
            self.task.task_type = task_type
            self.task.priority = priority
            self.task.end_date = end_date
            self.task.description = description
            self.data_manager.update_task(self.task)
            self.result = self.task
        else:
            new_task = Task(
                title=title,
                task_type=task_type,
                priority=priority,
                start_date=date.today(),
                end_date=end_date,
                description=description
            )
            self.data_manager.add_task(new_task)
            self.result = new_task

        if self.on_save:
            self.on_save(self.result)
        
        self.dialog.destroy()

    def _delete_task(self):
        if self.task and self.on_delete:
            if messagebox.askyesno(
                "确认删除", 
                f"确定要删除任务「{self.task.title}」吗？\n\n此操作无法撤销。",
                parent=self.dialog
            ):
                self.on_delete(self.task)
                self.dialog.destroy()

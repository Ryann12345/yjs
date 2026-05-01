import tkinter as tk
from tkinter import ttk
from datetime import date, timedelta
from typing import List, Dict, Optional

from models import Task, TaskType, TaskStatus
from gui.styles import Colors, Fonts, Styles
from logic import TimelineManager


class TimelinePanel(tk.Frame):
    def __init__(self, parent, data_manager):
        super().__init__(parent, bg=Colors.BG_CARD)
        self.data_manager = data_manager
        self.timeline_manager = TimelineManager()
        
        self._create_widgets()

    def _create_widgets(self):
        header_frame = tk.Frame(self, bg=Colors.BG_CARD)
        header_frame.pack(fill=tk.X, pady=(10, 5), padx=15)

        title_label = tk.Label(
            header_frame,
            text="时间线",
            font=(Fonts.FAMILY, Fonts.SIZE_TITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        title_label.pack(side=tk.LEFT)

        filter_frame = tk.Frame(header_frame, bg=Colors.BG_CARD)
        filter_frame.pack(side=tk.RIGHT)

        type_values = ["全部类型"] + [t.value for t in TaskType]
        self.filter_var = tk.StringVar(value="全部类型")
        self.filter_combo = ttk.Combobox(
            filter_frame,
            textvariable=self.filter_var,
            values=type_values,
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            width=12,
            state="readonly"
        )
        self.filter_combo.pack(side=tk.RIGHT)
        self.filter_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh())

        self.timeline_container = tk.Frame(self, bg=Colors.BG_CARD)
        self.timeline_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.refresh()

    def refresh(self):
        for widget in self.timeline_container.winfo_children():
            widget.destroy()

        all_tasks = self.data_manager.get_all_tasks()
        
        filter_type = self.filter_var.get()
        if filter_type != "全部类型":
            task_type = None
            for t in TaskType:
                if t.value == filter_type:
                    task_type = t
                    break
            if task_type:
                all_tasks = [t for t in all_tasks if t.task_type == task_type]

        if not all_tasks:
            empty_label = tk.Label(
                self.timeline_container,
                text="📅 时间线中暂无任务\n添加任务后即可在时间线中查看",
                font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
                fg=Colors.TEXT_SECONDARY,
                bg=Colors.BG_CARD,
                justify=tk.CENTER
            )
            empty_label.pack(expand=True, pady=30)
            return

        today = date.today()
        start_date = today - timedelta(days=7)
        end_date = today + timedelta(days=90)

        timeline_data = self.timeline_manager.get_timeline_by_date(all_tasks, start_date, end_date)

        if not timeline_data:
            empty_label = tk.Label(
                self.timeline_container,
                text="📅 近90天内无任务\n尝试调整筛选条件或添加新任务",
                font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
                fg=Colors.TEXT_SECONDARY,
                bg=Colors.BG_CARD,
                justify=tk.CENTER
            )
            empty_label.pack(expand=True, pady=30)
            return

        canvas = tk.Canvas(self.timeline_container, bg=Colors.BG_CARD, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.timeline_container, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=Colors.BG_CARD)

        def _on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def _on_canvas_configure(event):
            canvas.itemconfig(canvas_window, width=event.width)

        scrollable_frame.bind("<Configure>", _on_frame_configure)
        canvas.bind("<Configure>", _on_canvas_configure)

        canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor=tk.NW)
        canvas.configure(yscrollcommand=scrollbar.set)

        current_group = None
        for task_date, tasks in sorted(timeline_data.items()):
            if task_date < today:
                group = "过去"
            elif task_date == today:
                group = "今天"
            elif task_date <= today + timedelta(days=7):
                group = "本周"
            elif task_date <= today + timedelta(days=30):
                group = "本月"
            else:
                group = "未来"

            if group != current_group:
                current_group = group
                self._create_group_header(scrollable_frame, group, task_date)

            self._create_date_section(scrollable_frame, task_date, tasks, today)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _create_group_header(self, parent, group_name: str, date_ref: date):
        if group_name == "过去":
            fg = Colors.TEXT_SECONDARY
        elif group_name == "今天":
            fg = Colors.ACCENT_PRIMARY
        elif group_name == "本周":
            fg = Colors.ACCENT_WARNING
        else:
            fg = Colors.TEXT_PRIMARY

        header_frame = tk.Frame(parent, bg=Colors.BG_CARD)
        header_frame.pack(fill=tk.X, pady=(15, 5), padx=10)

        line_frame = tk.Frame(header_frame, bg=Colors.BORDER_COLOR, height=1)
        line_frame.pack(fill=tk.X, pady=(10, 0))

        group_label = tk.Label(
            header_frame,
            text=group_name,
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
            fg=fg,
            bg=Colors.BG_CARD
        )
        group_label.place(x=10, y=0)

    def _create_date_section(self, parent, task_date: date, tasks: List[Task], today: date):
        date_frame = tk.Frame(parent, bg=Colors.BG_CARD)
        date_frame.pack(fill=tk.X, pady=5, padx=15)

        if task_date == today:
            date_fg = Colors.ACCENT_PRIMARY
            date_text = f"今天 ({task_date.strftime('%m-%d')})"
        elif task_date < today:
            date_fg = Colors.TEXT_SECONDARY
            date_text = task_date.strftime("%Y-%m-%d")
        else:
            date_fg = Colors.TEXT_PRIMARY
            date_text = task_date.strftime("%Y-%m-%d")

        date_label = tk.Label(
            date_frame,
            text=date_text,
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_BOLD),
            fg=date_fg,
            bg=Colors.BG_CARD
        )
        date_label.pack(anchor=tk.W, pady=(5, 0))

        for task in tasks:
            self._create_timeline_task(date_frame, task)

    def _create_timeline_task(self, parent, task: Task):
        task_frame = tk.Frame(parent, bg=Colors.BG_CARD)
        task_frame.pack(fill=tk.X, pady=3, padx=(20, 0))

        type_color = task.get_type_color()
        dot_frame = tk.Frame(task_frame, bg=type_color, width=8, height=8)
        dot_frame.pack(side=tk.LEFT, padx=(0, 10))

        title_text = task.title
        if task.status == TaskStatus.COMPLETED:
            title_fg = Colors.TEXT_SECONDARY
        elif task.status == TaskStatus.OVERDUE:
            title_fg = Colors.ACCENT_DANGER
        else:
            title_fg = Colors.TEXT_PRIMARY

        title_label = tk.Label(
            task_frame,
            text=title_text,
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
            fg=title_fg,
            bg=Colors.BG_CARD
        )
        title_label.pack(side=tk.LEFT)

        type_label = tk.Label(
            task_frame,
            text=f"【{task.task_type.value}】",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg=type_color,
            bg=Colors.BG_CARD
        )
        type_label.pack(side=tk.LEFT, padx=(10, 0))

        status_text = ""
        status_fg = Colors.TEXT_SECONDARY
        if task.status == TaskStatus.COMPLETED:
            status_text = "✓ 已完成"
            status_fg = Colors.ACCENT_SUCCESS
        elif task.status == TaskStatus.OVERDUE:
            status_text = "已逾期"
            status_fg = Colors.ACCENT_DANGER
        elif task.status == TaskStatus.IN_PROGRESS:
            status_text = "进行中"
            status_fg = Colors.ACCENT_WARNING

        if status_text:
            status_label = tk.Label(
                task_frame,
                text=status_text,
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                fg=status_fg,
                bg=Colors.BG_CARD
            )
            status_label.pack(side=tk.RIGHT)

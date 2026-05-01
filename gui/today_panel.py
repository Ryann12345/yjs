import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from typing import List, Optional

from models import Task, TaskStatus, TaskType
from gui.styles import Colors, Fonts, Styles
from logic import ReminderManager


class TodayPanel(tk.Frame):
    def __init__(self, parent, data_manager, on_task_click=None):
        super().__init__(parent, bg=Colors.BG_CARD)
        self.data_manager = data_manager
        self.on_task_click = on_task_click
        self.reminder_manager = ReminderManager()
        
        self._create_widgets()

    def _create_widgets(self):
        header_frame = tk.Frame(self, bg=Colors.BG_CARD)
        header_frame.pack(fill=tk.X, pady=(10, 5), padx=15)

        title_label = tk.Label(
            header_frame,
            text="今日待办",
            font=(Fonts.FAMILY, Fonts.SIZE_TITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        title_label.pack(side=tk.LEFT)

        date_label = tk.Label(
            header_frame,
            text=date.today().strftime("%Y年%m月%d日"),
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
            fg=Colors.TEXT_SECONDARY,
            bg=Colors.BG_CARD
        )
        date_label.pack(side=tk.RIGHT)

        self.task_container = tk.Frame(self, bg=Colors.BG_CARD)
        self.task_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.refresh()

    def refresh(self):
        for widget in self.task_container.winfo_children():
            widget.destroy()

        tasks = self.data_manager.get_today_tasks()
        urgent_tasks = self.data_manager.get_urgent_tasks()

        reminder_counts = self.reminder_manager.get_reminder_count(
            self.data_manager.get_all_tasks()
        )

        has_overdue = reminder_counts["overdue"] > 0
        has_urgent = reminder_counts["urgent"] > 0

        if has_overdue or has_urgent:
            alert_frame = tk.Frame(self.task_container, bg="#fff3e0")
            alert_frame.pack(fill=tk.X, pady=5, padx=5)

            alert_text = ""
            if has_overdue:
                alert_text += f"🚨 有 {reminder_counts['overdue']} 个任务已逾期  "
            if has_urgent:
                alert_text += f"⚡ 有 {reminder_counts['urgent']} 个任务即将截止"

            alert_label = tk.Label(
                alert_frame,
                text=alert_text,
                font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
                fg="#e65100",
                bg="#fff3e0",
                padx=10,
                pady=8
            )
            alert_label.pack(fill=tk.X)

        if not tasks and not urgent_tasks:
            empty_label = tk.Label(
                self.task_container,
                text="🎉 今日暂无待办任务\n添加任务开始规划吧！",
                font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
                fg=Colors.TEXT_SECONDARY,
                bg=Colors.BG_CARD,
                justify=tk.CENTER
            )
            empty_label.pack(expand=True, pady=30)
            return

        all_display_tasks = []
        seen_ids = set()

        for task in urgent_tasks:
            if task.id not in seen_ids:
                seen_ids.add(task.id)
                all_display_tasks.append((task, True))

        for task in tasks:
            if task.id not in seen_ids:
                seen_ids.add(task.id)
                all_display_tasks.append((task, False))

        canvas = tk.Canvas(self.task_container, bg=Colors.BG_CARD, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.task_container, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=Colors.BG_CARD)

        def _on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def _on_canvas_configure(event):
            canvas.itemconfig(canvas_window, width=event.width)

        scrollable_frame.bind("<Configure>", _on_frame_configure)
        canvas.bind("<Configure>", _on_canvas_configure)

        canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor=tk.NW)
        canvas.configure(yscrollcommand=scrollbar.set)

        for task, is_urgent in all_display_tasks:
            self._create_task_card(scrollable_frame, task, is_urgent)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _create_task_card(self, parent, task: Task, is_urgent: bool):
        card_bg = "#fff9e6" if is_urgent else Colors.BG_CARD
        card_frame = tk.Frame(parent, bg=card_bg, relief=tk.FLAT, bd=1)
        card_frame.pack(fill=tk.X, pady=5, padx=5)

        left_frame = tk.Frame(card_frame, bg=card_bg)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        type_color = task.get_type_color()
        color_indicator = tk.Frame(left_frame, bg=type_color, width=4, height=30)
        color_indicator.pack(side=tk.LEFT, padx=(0, 10))

        checkbox_var = tk.BooleanVar(value=task.status == TaskStatus.COMPLETED)
        checkbox = tk.Checkbutton(
            left_frame,
            variable=checkbox_var,
            bg=card_bg,
            activebackground=card_bg,
            cursor="hand2",
            command=lambda t=task, v=checkbox_var: self._toggle_task_status(t, v)
        )
        checkbox.pack(side=tk.LEFT)

        info_frame = tk.Frame(card_frame, bg=card_bg)
        info_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, pady=8)

        title_text = task.title
        if task.status == TaskStatus.COMPLETED:
            title_fg = Colors.TEXT_SECONDARY
        else:
            title_fg = Colors.TEXT_PRIMARY

        title_label = tk.Label(
            info_frame,
            text=title_text,
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, 
                  Fonts.WEIGHT_BOLD if is_urgent else Fonts.WEIGHT_NORMAL),
            fg=title_fg,
            bg=card_bg,
            anchor=tk.W
        )
        title_label.pack(fill=tk.X)

        meta_frame = tk.Frame(info_frame, bg=card_bg)
        meta_frame.pack(fill=tk.X, pady=(5, 0))

        type_label = tk.Label(
            meta_frame,
            text=f"【{task.task_type.value}】",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg=type_color,
            bg=card_bg
        )
        type_label.pack(side=tk.LEFT)

        if task.end_date:
            days_remaining = task.get_days_until_deadline()
            if days_remaining is not None:
                if days_remaining < 0:
                    date_text = f"已逾期 {abs(days_remaining)} 天"
                    date_fg = Colors.ACCENT_DANGER
                elif days_remaining == 0:
                    date_text = "今天截止"
                    date_fg = Colors.ACCENT_DANGER
                elif days_remaining == 1:
                    date_text = "明天截止"
                    date_fg = Colors.ACCENT_WARNING
                else:
                    date_text = f"剩余 {days_remaining} 天"
                    date_fg = Colors.TEXT_SECONDARY

                date_label = tk.Label(
                    meta_frame,
                    text=date_text,
                    font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                    fg=date_fg,
                    bg=card_bg
                )
                date_label.pack(side=tk.LEFT, padx=(10, 0))

        right_frame = tk.Frame(card_frame, bg=card_bg)
        right_frame.pack(side=tk.RIGHT, padx=10, pady=10)

        if self.on_task_click:
            edit_btn = tk.Button(
                right_frame,
                text="编辑",
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                fg=Colors.ACCENT_PRIMARY,
                bg=card_bg,
                relief=tk.FLAT,
                cursor="hand2",
                command=lambda t=task: self.on_task_click(t)
            )
            edit_btn.pack(side=tk.RIGHT)

        if task.progress > 0:
            progress_frame = tk.Frame(right_frame, bg=card_bg)
            progress_frame.pack(side=tk.RIGHT, padx=(0, 10))

            progress_bar_bg = tk.Frame(progress_frame, bg=Colors.BORDER_COLOR, width=60, height=6)
            progress_bar_bg.pack()

            progress_width = int(task.progress * 0.6)
            progress_bar = tk.Frame(progress_bar_bg, bg=Colors.get_progress_color(task.progress), 
                                     width=progress_width, height=6)
            progress_bar.place(x=0, y=0)

            progress_label = tk.Label(
                progress_frame,
                text=f"{task.progress:.0f}%",
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                fg=Colors.TEXT_SECONDARY,
                bg=card_bg
            )
            progress_label.pack()

    def _toggle_task_status(self, task: Task, var: tk.BooleanVar):
        if var.get():
            task.status = TaskStatus.COMPLETED
            task.progress = 100.0
        else:
            task.status = TaskStatus.IN_PROGRESS
        self.data_manager.update_task(task)
        self.refresh()

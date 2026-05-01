import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from typing import Optional

from models import Task, Goal, UserInfo
from gui.styles import Colors, Fonts, Styles
from gui.setup_dialog import SetupDialog
from gui.task_dialog import TaskDialog
from gui.goal_dialog import GoalDialog
from gui.today_panel import TodayPanel
from gui.goals_panel import GoalsPanel
from gui.timeline_panel import TimelinePanel
from gui.progress_panel import ProgressPanel
from gui.advice_panel import AdvicePanel
from storage import DataManager
from logic import ReminderManager


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()

        self.data_manager = DataManager()
        self.reminder_manager = ReminderManager()

        self.title("研究生规划助手")
        self.geometry("1200x800")
        self.minsize(1000, 700)
        self.configure(bg=Colors.BG_MAIN)

        self._set_window_icon()
        self._create_menu_bar()
        self._create_main_layout()

        if not self.data_manager.has_user_info():
            self._show_setup_dialog()

        self._check_reminders()

    def _set_window_icon(self):
        try:
            self.iconbitmap(default="")
        except:
            pass

    def _create_menu_bar(self):
        menu_bar = tk.Menu(self)
        self.config(menu=menu_bar)

        file_menu = tk.Menu(menu_bar, tearoff=0)
        menu_bar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="添加任务", command=self._add_task)
        file_menu.add_command(label="添加目标", command=self._add_goal)
        file_menu.add_separator()
        file_menu.add_command(label="导出数据", command=self._export_data)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.quit)

        edit_menu = tk.Menu(menu_bar, tearoff=0)
        menu_bar.add_cascade(label="编辑", menu=edit_menu)
        edit_menu.add_command(label="个人信息", command=self._show_setup_dialog)
        edit_menu.add_separator()
        edit_menu.add_command(label="刷新", command=self._refresh_all)

        help_menu = tk.Menu(menu_bar, tearoff=0)
        menu_bar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="关于", command=self._show_about)

    def _create_main_layout(self):
        self.main_paned = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        self.main_paned.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self._create_left_panel()
        self._create_right_panel()

    def _create_left_panel(self):
        left_frame = tk.Frame(self.main_paned, bg=Colors.BG_CARD)
        self.main_paned.add(left_frame, weight=3)

        user_info = self.data_manager.get_user_info()
        if user_info:
            header_frame = tk.Frame(left_frame, bg=Colors.BG_HEADER)
            header_frame.pack(fill=tk.X)

            info_text = ""
            if user_info.major:
                info_text += f"专业：{user_info.major}"
            if user_info.grade:
                info_text += f" | 年级：{user_info.grade}"
            if user_info.research_direction:
                info_text += f"\n研究方向：{user_info.research_direction}"
            if user_info.target:
                info_text += f" | 目标：{user_info.target.value}"

            info_label = tk.Label(
                header_frame,
                text=info_text,
                font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
                fg=Colors.TEXT_LIGHT,
                bg=Colors.BG_HEADER,
                justify=tk.LEFT,
                padx=15,
                pady=10
            )
            info_label.pack(fill=tk.X)

        button_frame = tk.Frame(left_frame, bg=Colors.BG_CARD)
        button_frame.pack(fill=tk.X, padx=10, pady=10)

        add_task_btn = tk.Button(
            button_frame,
            text="+ 添加任务",
            bg=Colors.ACCENT_PRIMARY,
            fg="#ffffff",
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_BOLD),
            relief=tk.FLAT,
            padx=20,
            pady=10,
            cursor="hand2",
            command=self._add_task
        )
        add_task_btn.pack(side=tk.LEFT, padx=(0, 10))

        add_goal_btn = tk.Button(
            button_frame,
            text="+ 添加目标",
            bg=Colors.ACCENT_SUCCESS,
            fg="#ffffff",
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_BOLD),
            relief=tk.FLAT,
            padx=20,
            pady=10,
            cursor="hand2",
            command=self._add_goal
        )
        add_goal_btn.pack(side=tk.LEFT)

        self.notebook = ttk.Notebook(left_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.today_panel = TodayPanel(
            self.notebook,
            self.data_manager,
            on_task_click=self._edit_task
        )
        self.notebook.add(self.today_panel, text="今日待办")

        self.goals_panel = GoalsPanel(
            self.notebook,
            self.data_manager,
            on_goal_click=self._edit_goal
        )
        self.notebook.add(self.goals_panel, text="长期目标")

        self.timeline_panel = TimelinePanel(
            self.notebook,
            self.data_manager
        )
        self.notebook.add(self.timeline_panel, text="时间线")

    def _create_right_panel(self):
        right_frame = tk.Frame(self.main_paned, bg=Colors.BG_CARD)
        self.main_paned.add(right_frame, weight=2)

        progress_label = tk.Label(
            right_frame,
            text="进度概览",
            font=(Fonts.FAMILY, Fonts.SIZE_TITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        progress_label.pack(fill=tk.X, padx=15, pady=(15, 5))

        self.progress_panel = ProgressPanel(
            right_frame,
            self.data_manager
        )
        self.progress_panel.pack(fill=tk.BOTH, expand=True)

        advice_label = tk.Label(
            right_frame,
            text="规划建议",
            font=(Fonts.FAMILY, Fonts.SIZE_TITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        advice_label.pack(fill=tk.X, padx=15, pady=(15, 5))

        self.advice_panel = AdvicePanel(
            right_frame,
            self.data_manager
        )
        self.advice_panel.pack(fill=tk.BOTH, expand=True)

    def _show_setup_dialog(self):
        SetupDialog(self, self.data_manager, on_complete=self._on_setup_complete)

    def _on_setup_complete(self, user_info: Optional[UserInfo]):
        self._refresh_all()

    def _add_task(self):
        TaskDialog(self, on_save=self._on_task_saved)

    def _edit_task(self, task: Task):
        TaskDialog(self, task=task, on_save=self._on_task_saved)

    def _on_task_saved(self, task: Task):
        existing_task = self.data_manager.get_task(task.id)
        if existing_task:
            self.data_manager.update_task(task)
        else:
            self.data_manager.add_task(task)
        self._refresh_all()

    def _add_goal(self):
        GoalDialog(self, on_save=self._on_goal_saved)

    def _edit_goal(self, goal: Goal):
        GoalDialog(self, goal=goal, on_save=self._on_goal_saved)

    def _on_goal_saved(self, goal: Goal):
        existing_goal = self.data_manager.get_goal(goal.id)
        if existing_goal:
            self.data_manager.update_goal(goal)
        else:
            self.data_manager.add_goal(goal)
        self._refresh_all()

    def _refresh_all(self):
        self.today_panel.refresh()
        self.goals_panel.refresh()
        self.timeline_panel.refresh()
        self.progress_panel.refresh()
        self.advice_panel.refresh()

    def _check_reminders(self):
        tasks = self.data_manager.get_all_tasks()
        reminder_counts = self.reminder_manager.get_reminder_count(tasks)

        total_reminders = reminder_counts["overdue"] + reminder_counts["urgent"]
        if total_reminders > 0:
            overdue_text = f"{reminder_counts['overdue']} 个任务已逾期" if reminder_counts["overdue"] > 0 else ""
            urgent_text = f"{reminder_counts['urgent']} 个任务即将截止" if reminder_counts["urgent"] > 0 else ""
            
            reminder_text = "你有提醒事项：\n"
            if overdue_text:
                reminder_text += f"- {overdue_text}\n"
            if urgent_text:
                reminder_text += f"- {urgent_text}\n"
            reminder_text += "\n请及时处理。"

            messagebox.showinfo("提醒", reminder_text)

    def _export_data(self):
        from datetime import datetime
        import json

        data = {
            "export_date": datetime.now().isoformat(),
            "user_info": self.data_manager.get_user_info().to_dict() if self.data_manager.get_user_info() else None,
            "tasks": [t.to_dict() for t in self.data_manager.get_all_tasks()],
            "goals": [g.to_dict() for g in self.data_manager.get_all_goals()]
        }

        try:
            filename = f"graduate_plan_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("导出成功", f"数据已导出到：{filename}")
        except Exception as e:
            messagebox.showerror("导出失败", f"导出数据时出错：{str(e)}")

    def _show_about(self):
        messagebox.showinfo(
            "关于",
            "研究生规划助手 v1.0\n\n"
            "一款帮助研究生规划学习和生活的工具软件。\n\n"
            "功能特性：\n"
            "- 个人信息设置（专业、年级、研究方向、目标）\n"
            "- 任务管理（课程、论文、实习、竞赛、导师沟通等）\n"
            "- 目标管理（读博、就业、发论文等）\n"
            "- 时间线视图\n"
            "- 进度跟踪\n"
            "- 智能提醒\n"
            "- 规划建议\n"
            "- 本地数据存储"
        )

    def run(self):
        self.mainloop()

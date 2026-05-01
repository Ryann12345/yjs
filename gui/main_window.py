import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date, datetime
from typing import Optional
import json

from models import Task, Goal, UserInfo
from gui.styles import Colors, Fonts, Spacing, Styles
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
        
        self._active_dialog: Optional[tk.Toplevel] = None

        self.title("研究生规划工作台")
        self.geometry("1400x900")
        self.minsize(1200, 750)
        self.configure(bg=Colors.BG_MAIN)

        self._set_window_icon()
        self._create_menu_bar()
        self._create_main_layout()

        self._needs_setup = not self.data_manager.has_user_info()

    def _set_window_icon(self):
        try:
            self.iconbitmap(default="")
        except:
            pass

    def _create_menu_bar(self):
        menu_bar = tk.Menu(self, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY)
        self.config(menu=menu_bar)

        file_menu = tk.Menu(menu_bar, tearoff=0, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY)
        menu_bar.add_cascade(label="文件(F)", menu=file_menu)
        file_menu.add_command(label="新建任务\tCtrl+N", command=self._add_task, accelerator="Ctrl+N")
        file_menu.add_command(label="新建目标\tCtrl+G", command=self._add_goal, accelerator="Ctrl+G")
        file_menu.add_separator()
        file_menu.add_command(label="导入数据...", command=self._import_data)
        file_menu.add_command(label="导出数据...", command=self._export_data)
        file_menu.add_separator()
        file_menu.add_command(label="备份数据", command=self._backup_data)
        file_menu.add_separator()
        file_menu.add_command(label="退出\tAlt+F4", command=self.quit, accelerator="Alt+F4")

        edit_menu = tk.Menu(menu_bar, tearoff=0, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY)
        menu_bar.add_cascade(label="编辑(E)", menu=edit_menu)
        edit_menu.add_command(label="个人信息设置...", command=self._show_setup_dialog)
        edit_menu.add_command(label="查看所有任务", command=self._show_all_tasks)
        edit_menu.add_command(label="查看所有目标", command=self._show_all_goals)
        edit_menu.add_separator()
        edit_menu.add_command(label="刷新视图\tF5", command=self._refresh_all, accelerator="F5")
        edit_menu.add_separator()
        edit_menu.add_command(label="清除所有数据...", command=self._clear_all_data)

        view_menu = tk.Menu(menu_bar, tearoff=0, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY)
        menu_bar.add_cascade(label="视图(V)", menu=view_menu)
        view_menu.add_command(label="今日待办", command=lambda: self._switch_tab(0))
        view_menu.add_command(label="长期目标", command=lambda: self._switch_tab(1))
        view_menu.add_command(label="时间线", command=lambda: self._switch_tab(2))

        help_menu = tk.Menu(menu_bar, tearoff=0, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY)
        menu_bar.add_cascade(label="帮助(H)", menu=help_menu)
        help_menu.add_command(label="使用指南", command=self._show_guide)
        help_menu.add_command(label="快捷键说明", command=self._show_shortcuts)
        help_menu.add_separator()
        help_menu.add_command(label="关于", command=self._show_about)

        self.bind_all("<Control-n>", lambda e: self._add_task())
        self.bind_all("<Control-g>", lambda e: self._add_goal())
        self.bind_all("<F5>", lambda e: self._refresh_all())

    def _create_main_layout(self):
        self.main_container = tk.Frame(self, bg=Colors.BG_MAIN)
        self.main_container.pack(fill=tk.BOTH, expand=True, padx=Spacing.WINDOW_PADDING, pady=Spacing.WINDOW_PADDING)

        user_info = self.data_manager.get_user_info()
        if user_info:
            self._create_header(user_info)

        content_container = tk.Frame(self.main_container, bg=Colors.BG_MAIN)
        content_container.pack(fill=tk.BOTH, expand=True, pady=(Spacing.XL if user_info else 0, 0))

        left_frame = tk.Frame(content_container, bg=Colors.BG_MAIN)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, Spacing.MD))

        right_frame = tk.Frame(content_container, bg=Colors.BG_MAIN, width=340)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y)
        right_frame.pack_propagate(False)

        self._create_left_panel(left_frame)
        self._create_right_panel(right_frame)

    def _create_header(self, user_info: UserInfo):
        header_frame = tk.Frame(self.main_container, bg=Colors.BG_CARD)
        header_frame.pack(fill=tk.X)
        header_frame.configure(highlightbackground=Colors.BORDER_COLOR, highlightthickness=1)

        left_header = tk.Frame(header_frame, bg=Colors.BG_CARD)
        left_header.pack(side=tk.LEFT, padx=Spacing.XXL, pady=Spacing.XL)

        icon_label = tk.Label(
            left_header,
            text="📚",
            font=(Fonts.FAMILY, 28),
            bg=Colors.BG_CARD
        )
        icon_label.pack(side=tk.LEFT, padx=(0, Spacing.XL))

        title_container = tk.Frame(left_header, bg=Colors.BG_CARD)
        title_container.pack(side=tk.LEFT)

        welcome_label = tk.Label(
            title_container,
            text="研究生规划工作台",
            font=(Fonts.FAMILY_TITLE, Fonts.SIZE_H2, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        welcome_label.pack(anchor=tk.W)

        info_parts = []
        if user_info.major:
            info_parts.append(f"专业：{user_info.major}")
        if user_info.grade:
            info_parts.append(f"年级：{user_info.grade}")
        if user_info.research_direction:
            info_parts.append(f"研究方向：{user_info.research_direction}")
        if user_info.target:
            info_parts.append(f"发展目标：{user_info.target.value}")

        if info_parts:
            info_text = "  ·  ".join(info_parts)
            info_label = tk.Label(
                title_container,
                text=info_text,
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                fg=Colors.TEXT_SECONDARY,
                bg=Colors.BG_CARD
            )
            info_label.pack(anchor=tk.W, pady=(Spacing.XS, 0))

        right_header = tk.Frame(header_frame, bg=Colors.BG_CARD)
        right_header.pack(side=tk.RIGHT, padx=Spacing.XXL, pady=Spacing.XL)

        weekday_map = {
            0: "周一", 1: "周二", 2: "周三", 3: "周四", 
            4: "周五", 5: "周六", 6: "周日"
        }
        today = date.today()
        weekday = weekday_map[today.weekday()]

        date_frame = tk.Frame(right_header, bg=Colors.BG_CARD)
        date_frame.pack(anchor=tk.E)

        day_label = tk.Label(
            date_frame,
            text=f"{weekday}",
            font=(Fonts.FAMILY_TITLE, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.ACCENT_PRIMARY,
            bg=Colors.BG_CARD
        )
        day_label.pack(side=tk.RIGHT, padx=(Spacing.SM, 0))

        date_label = tk.Label(
            date_frame,
            text=today.strftime("%Y年%m月%d日"),
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
            fg=Colors.TEXT_SECONDARY,
            bg=Colors.BG_CARD
        )
        date_label.pack(side=tk.RIGHT)

    def _create_left_panel(self, parent):
        toolbar_frame = tk.Frame(parent, bg=Colors.BG_CARD)
        toolbar_frame.pack(fill=tk.X, pady=(0, Spacing.MD))
        toolbar_frame.configure(highlightbackground=Colors.BORDER_COLOR, highlightthickness=1)

        btn_container = tk.Frame(toolbar_frame, bg=Colors.BG_CARD)
        btn_container.pack(fill=tk.X, padx=Spacing.XXL, pady=Spacing.XL)

        add_task_btn = tk.Button(
            btn_container,
            text="  ✏️  新建任务  ",
            **Styles.get_button_style(primary=True)
        )
        add_task_btn.configure(command=self._add_task)
        add_task_btn.pack(side=tk.LEFT, padx=(0, Spacing.SM))

        add_goal_btn = tk.Button(
            btn_container,
            text="  🎯  新建目标  ",
            **Styles.get_button_style(success=True)
        )
        add_goal_btn.configure(command=self._add_goal)
        add_goal_btn.pack(side=tk.LEFT, padx=(0, Spacing.LG))

        refresh_btn = tk.Button(
            btn_container,
            text="  🔄  刷新  ",
            **Styles.get_button_style()
        )
        refresh_btn.configure(command=self._refresh_all)
        refresh_btn.pack(side=tk.LEFT)

        notebook_frame = tk.Frame(parent, bg=Colors.BG_CARD)
        notebook_frame.pack(fill=tk.BOTH, expand=True)
        notebook_frame.configure(highlightbackground=Colors.BORDER_COLOR, highlightthickness=1)

        style = ttk.Style()
        style.configure('TNotebook', background=Colors.BG_CARD, borderwidth=0)
        style.configure('TNotebook.Tab', 
                       font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_NORMAL),
                       padding=[20, 10],
                       background=Colors.BG_CARD_LIGHT,
                       foreground=Colors.TEXT_SECONDARY)
        style.map('TNotebook.Tab',
                  background=[('selected', Colors.BG_CARD)],
                  foreground=[('selected', Colors.ACCENT_PRIMARY)],
                  padding=[('selected', [20, 12])])

        self.notebook = ttk.Notebook(notebook_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self.today_panel = TodayPanel(
            self.notebook,
            self.data_manager,
            on_task_click=self._edit_task,
            on_task_delete=self._delete_task
        )
        self.notebook.add(self.today_panel, text="  📋  今日待办  ")

        self.goals_panel = GoalsPanel(
            self.notebook,
            self.data_manager,
            on_goal_click=self._edit_goal,
            on_goal_delete=self._delete_goal
        )
        self.notebook.add(self.goals_panel, text="  🎯  长期目标  ")

        self.timeline_panel = TimelinePanel(
            self.notebook,
            self.data_manager
        )
        self.notebook.add(self.timeline_panel, text="  📅  时间线  ")

    def _create_right_panel(self, parent):
        progress_card = tk.Frame(parent, bg=Colors.BG_CARD)
        progress_card.pack(fill=tk.X, pady=(0, Spacing.MD))
        progress_card.configure(highlightbackground=Colors.BORDER_COLOR, highlightthickness=1)

        self.progress_panel = ProgressPanel(
            progress_card,
            self.data_manager
        )
        self.progress_panel.pack(fill=tk.BOTH, expand=True)

        advice_card = tk.Frame(parent, bg=Colors.BG_CARD)
        advice_card.pack(fill=tk.BOTH, expand=True)
        advice_card.configure(highlightbackground=Colors.BORDER_COLOR, highlightthickness=1)

        self.advice_panel = AdvicePanel(
            advice_card,
            self.data_manager
        )
        self.advice_panel.pack(fill=tk.BOTH, expand=True)

    def _show_setup_dialog(self):
        if self._check_dialog_open():
            return
        dialog = SetupDialog(self, self.data_manager, on_complete=self._on_setup_complete)
        self._set_active_dialog(dialog)
        self.wait_window(dialog)

    def _on_setup_complete(self, user_info: Optional[UserInfo]):
        self._clear_active_dialog()
        self._refresh_all()

    def _check_dialog_open(self) -> bool:
        if self._active_dialog and self._active_dialog.winfo_exists():
            self._active_dialog.lift()
            self._active_dialog.focus_force()
            return True
        return False

    def _set_active_dialog(self, dialog: tk.Toplevel):
        self._active_dialog = dialog

    def _clear_active_dialog(self):
        self._active_dialog = None

    def _add_task(self):
        if self._check_dialog_open():
            return
        dialog = TaskDialog(self, on_save=self._on_task_saved, on_cancel=self._clear_active_dialog)
        self._set_active_dialog(dialog)

    def _edit_task(self, task: Task):
        if self._check_dialog_open():
            return
        dialog = TaskDialog(self, task=task, on_save=self._on_task_saved, on_cancel=self._clear_active_dialog)
        self._set_active_dialog(dialog)

    def _delete_task(self, task: Task):
        if messagebox.askyesno("确认删除", f"确定要删除任务「{task.title}」吗？\n此操作无法撤销。"):
            self.data_manager.delete_task(task.id)
            self._refresh_all()

    def _on_task_saved(self, task: Task):
        self._clear_active_dialog()
        existing_task = self.data_manager.get_task(task.id)
        if existing_task:
            self.data_manager.update_task(task)
        else:
            self.data_manager.add_task(task)
        self._refresh_all()

    def _add_goal(self):
        if self._check_dialog_open():
            return
        dialog = GoalDialog(self, on_save=self._on_goal_saved, on_cancel=self._clear_active_dialog)
        self._set_active_dialog(dialog)

    def _edit_goal(self, goal: Goal):
        if self._check_dialog_open():
            return
        dialog = GoalDialog(self, goal=goal, on_save=self._on_goal_saved, on_cancel=self._clear_active_dialog)
        self._set_active_dialog(dialog)

    def _delete_goal(self, goal: Goal):
        if messagebox.askyesno("确认删除", f"确定要删除目标「{goal.name}」吗？\n此操作无法撤销。"):
            self.data_manager.delete_goal(goal.id)
            self._refresh_all()

    def _on_goal_saved(self, goal: Goal):
        self._clear_active_dialog()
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

    def _switch_tab(self, index: int):
        self.notebook.select(index)

    def _show_all_tasks(self):
        self.notebook.select(0)

    def _show_all_goals(self):
        self.notebook.select(1)

    def _import_data(self):
        file_path = filedialog.askopenfilename(
            title="导入数据",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                if messagebox.askyesno("确认导入", "导入数据将覆盖现有数据，是否继续？"):
                    if "tasks" in data:
                        for task_dict in data["tasks"]:
                            self.data_manager.add_task(Task.from_dict(task_dict))
                    if "goals" in data:
                        for goal_dict in data["goals"]:
                            self.data_manager.add_goal(Goal.from_dict(goal_dict))
                    if "user_info" in data and data["user_info"]:
                        self.data_manager.save_user_info(UserInfo.from_dict(data["user_info"]))
                    
                    self._refresh_all()
                    messagebox.showinfo("导入成功", "数据已成功导入！")
            except Exception as e:
                messagebox.showerror("导入失败", f"导入数据时出错：{str(e)}")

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
            messagebox.showinfo("导出成功", f"数据已导出到：\n{filename}")
        except Exception as e:
            messagebox.showerror("导出失败", f"导出数据时出错：{str(e)}")

    def _backup_data(self):
        try:
            self.data_manager.backup_data()
            messagebox.showinfo("备份成功", "数据已备份到 data/backup 目录")
        except Exception as e:
            messagebox.showerror("备份失败", f"备份数据时出错：{str(e)}")

    def _clear_all_data(self):
        if messagebox.askyesno("警告", "确定要清除所有数据吗？\n此操作将删除所有任务和目标，且无法撤销！"):
            if messagebox.askyesno("确认", "再次确认：真的要清除所有数据吗？"):
                self.data_manager.clear_all_data()
                self._refresh_all()
                messagebox.showinfo("已清除", "所有数据已清除")

    def _show_guide(self):
        guide_text = """研究生规划工作台 - 使用指南

📋 任务管理
• 点击「新建任务」添加任务
• 设置任务类型、优先级和截止日期
• 勾选复选框标记任务完成
• 点击「编辑」修改任务详情

🎯 目标管理
• 点击「新建目标」添加长期目标
• 设置目标类型和目标日期
• 追踪目标进度

📊 进度查看
• 右侧面板显示实时统计
• 任务统计和目标统计分开显示
• 整体进度一目了然

💡 规划建议
• 根据当前状态提供智能建议
• 帮助你优化时间规划

快捷键：
• Ctrl+N  新建任务
• Ctrl+G  新建目标
• F5      刷新视图"""
        messagebox.showinfo("使用指南", guide_text)

    def _show_shortcuts(self):
        shortcuts_text = """快捷键说明

▸ 全局快捷键
  Ctrl + N    新建任务
  Ctrl + G    新建目标
  F5          刷新视图
  Alt + F4    退出程序

▸ 操作提示
  • 点击任务卡片可以编辑
  • 点击目标卡片可以编辑
  • 右键菜单（如有）提供更多操作

▸ 数据管理
  • 数据自动保存到本地
  • 可通过「文件」菜单导入/导出
  • 建议定期备份数据"""
        messagebox.showinfo("快捷键说明", shortcuts_text)

    def _show_about(self):
        messagebox.showinfo(
            "关于",
            "研究生规划工作台 v2.0\n\n"
            "一款专业的研究生学习生活规划工具。\n\n"
            "功能特性：\n"
            "✓ 个人信息设置（专业、年级、研究方向、发展目标）\n"
            "✓ 任务管理（课程、论文、实习、竞赛、导师沟通等）\n"
            "✓ 目标管理（读博、就业、发论文、奖学金、项目等）\n"
            "✓ 时间线视图 - 直观查看任务分布\n"
            "✓ 进度跟踪 - 任务和目标统计分离\n"
            "✓ 智能提醒 - 逾期和即将截止提醒\n"
            "✓ 规划建议 - 基于AI的智能建议\n"
            "✓ 本地数据存储 - 数据安全可靠\n"
            "✓ 数据导入/导出 - 灵活的数据管理"
        )

    def _after_init(self):
        if self._needs_setup:
            self._show_setup_dialog()
        else:
            self._check_reminders()

    def run(self):
        self.after(100, self._after_init)
        self.mainloop()

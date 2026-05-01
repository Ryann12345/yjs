import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional

from models import UserInfo, TargetType
from gui.styles import Colors, Fonts, Styles


class SetupDialog(tk.Toplevel):
    def __init__(self, parent, data_manager, on_complete=None):
        super().__init__(parent)
        self.data_manager = data_manager
        self.on_complete = on_complete
        
        self.title("设置个人信息 - 研究生规划助手")
        self.geometry("500x600")
        self.resizable(False, False)
        self.configure(bg=Colors.BG_MAIN)
        
        self.transient(parent)
        
        self.result = None
        
        self._create_widgets()
        self._load_existing_data()
        
        self.center_window()
        
        self.update()
        self.grab_set()

    def center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')

    def _create_widgets(self):
        main_frame = tk.Frame(self, bg=Colors.BG_MAIN, padx=30, pady=30)
        main_frame.pack(fill=tk.BOTH, expand=True)

        title_label = tk.Label(
            main_frame,
            text="欢迎使用研究生规划助手",
            font=(Fonts.FAMILY, 18, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_MAIN
        )
        title_label.pack(pady=(0, 10))

        subtitle_label = tk.Label(
            main_frame,
            text="请先设置您的个人信息，以便获得更好的规划建议",
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
            fg=Colors.TEXT_SECONDARY,
            bg=Colors.BG_MAIN,
            wraplength=440
        )
        subtitle_label.pack(pady=(0, 30))

        form_frame = tk.Frame(main_frame, bg=Colors.BG_MAIN)
        form_frame.pack(fill=tk.X, pady=10)

        tk.Label(form_frame, text="姓名（选填）：", bg=Colors.BG_MAIN, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL)).grid(row=0, column=0, sticky=tk.W, pady=8)
        self.name_entry = tk.Entry(form_frame, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=30)
        self.name_entry.grid(row=0, column=1, sticky=tk.EW, pady=8, padx=(10, 0))

        tk.Label(form_frame, text="专业：", bg=Colors.BG_MAIN, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL)).grid(row=1, column=0, sticky=tk.W, pady=8)
        self.major_entry = tk.Entry(form_frame, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=30)
        self.major_entry.grid(row=1, column=1, sticky=tk.EW, pady=8, padx=(10, 0))

        tk.Label(form_frame, text="年级：", bg=Colors.BG_MAIN, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL)).grid(row=2, column=0, sticky=tk.W, pady=8)
        grade_values = ["研一", "研二", "研三", "其他"]
        self.grade_combo = ttk.Combobox(form_frame, values=grade_values, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=28, state="readonly")
        self.grade_combo.grid(row=2, column=1, sticky=tk.EW, pady=8, padx=(10, 0))

        tk.Label(form_frame, text="研究方向：", bg=Colors.BG_MAIN, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL)).grid(row=3, column=0, sticky=tk.W, pady=8)
        self.research_entry = tk.Entry(form_frame, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=30)
        self.research_entry.grid(row=3, column=1, sticky=tk.EW, pady=8, padx=(10, 0))

        tk.Label(form_frame, text="目标：", bg=Colors.BG_MAIN, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL)).grid(row=4, column=0, sticky=tk.W, pady=8)
        target_values = [t.value for t in TargetType]
        self.target_combo = ttk.Combobox(form_frame, values=target_values, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=28, state="readonly")
        self.target_combo.grid(row=4, column=1, sticky=tk.EW, pady=8, padx=(10, 0))
        self.target_combo.bind("<<ComboboxSelected>>", self._on_target_selected)

        self.custom_target_frame = tk.Frame(form_frame, bg=Colors.BG_MAIN)
        self.custom_target_frame.grid(row=5, column=0, columnspan=2, sticky=tk.W, pady=8)
        tk.Label(self.custom_target_frame, text="自定义目标：", bg=Colors.BG_MAIN, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL)).pack(side=tk.LEFT)
        self.custom_target_entry = tk.Entry(self.custom_target_frame, font=(Fonts.FAMILY, Fonts.SIZE_NORMAL), width=30)
        self.custom_target_entry.pack(side=tk.LEFT, padx=(10, 0))
        self.custom_target_frame.grid_remove()

        form_frame.columnconfigure(1, weight=1)

        button_frame = tk.Frame(main_frame, bg=Colors.BG_MAIN)
        button_frame.pack(fill=tk.X, pady=(40, 0))

        save_btn = tk.Button(
            button_frame,
            text="保存并开始",
            bg=Colors.ACCENT_PRIMARY,
            fg="#ffffff",
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_BOLD),
            relief=tk.FLAT,
            padx=30,
            pady=12,
            cursor="hand2",
            command=self._save_and_close
        )
        save_btn.pack(side=tk.RIGHT)

        skip_btn = tk.Button(
            button_frame,
            text="稍后设置",
            bg=Colors.BG_MAIN,
            fg=Colors.TEXT_SECONDARY,
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
            relief=tk.FLAT,
            padx=20,
            pady=12,
            cursor="hand2",
            command=self._skip
        )
        skip_btn.pack(side=tk.LEFT)

    def _on_target_selected(self, event=None):
        selected = self.target_combo.get()
        if selected == TargetType.OTHER.value:
            self.custom_target_frame.grid()
        else:
            self.custom_target_frame.grid_remove()

    def _load_existing_data(self):
        user_info = self.data_manager.get_user_info()
        if user_info:
            if user_info.name:
                self.name_entry.insert(0, user_info.name)
            if user_info.major:
                self.major_entry.insert(0, user_info.major)
            if user_info.grade:
                self.grade_combo.set(user_info.grade)
            if user_info.research_direction:
                self.research_entry.insert(0, user_info.research_direction)
            if user_info.target:
                self.target_combo.set(user_info.target.value)
                self._on_target_selected()
                if user_info.custom_target:
                    self.custom_target_entry.insert(0, user_info.custom_target)

    def _save_and_close(self):
        name = self.name_entry.get().strip() or None
        major = self.major_entry.get().strip() or None
        grade = self.grade_combo.get() or None
        research_direction = self.research_entry.get().strip() or None
        
        target_value = self.target_combo.get()
        target = None
        custom_target = None
        
        if target_value:
            for t in TargetType:
                if t.value == target_value:
                    target = t
                    break
            
            if target == TargetType.OTHER:
                custom_target = self.custom_target_entry.get().strip() or None

        user_info = UserInfo(
            name=name,
            major=major,
            grade=grade,
            research_direction=research_direction,
            target=target,
            custom_target=custom_target
        )

        self.data_manager.save_user_info(user_info)
        self.result = user_info

        if self.on_complete:
            self.on_complete(user_info)

        self.destroy()

    def _skip(self):
        if self.on_complete:
            self.on_complete(None)
        self.destroy()

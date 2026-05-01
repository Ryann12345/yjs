class Colors:
    BG_MAIN = "#0f172a"
    BG_CARD = "#1e293b"
    BG_CARD_LIGHT = "#334155"
    BG_HOVER = "#475569"
    BG_ACCENT = "#3b82f6"
    BG_ACCENT_LIGHT = "#60a5fa"
    BG_SECTION = "#1e293b"
    
    TEXT_PRIMARY = "#f1f5f9"
    TEXT_SECONDARY = "#94a3b8"
    TEXT_MUTED = "#64748b"
    TEXT_ACCENT = "#60a5fa"
    
    ACCENT_PRIMARY = "#3b82f6"
    ACCENT_SUCCESS = "#22c55e"
    ACCENT_WARNING = "#f59e0b"
    ACCENT_DANGER = "#ef4444"
    ACCENT_INFO = "#8b5cf6"
    ACCENT_PURPLE = "#a855f7"
    ACCENT_CYAN = "#06b6d4"
    ACCENT_PINK = "#ec4899"
    
    BORDER_COLOR = "#334155"
    BORDER_LIGHT = "#475569"
    BORDER_ACCENT = "#3b82f6"
    
    SHADOW_LIGHT = "rgba(0, 0, 0, 0.1)"
    SHADOW_MEDIUM = "rgba(0, 0, 0, 0.2)"
    SHADOW_HEAVY = "rgba(0, 0, 0, 0.3)"
    
    GRADIENT_BLUE_START = "#3b82f6"
    GRADIENT_BLUE_END = "#1d4ed8"
    GRADIENT_PURPLE_START = "#8b5cf6"
    GRADIENT_PURPLE_END = "#6d28d9"
    GRADIENT_CYAN_START = "#06b6d4"
    GRADIENT_CYAN_END = "#0891b2"
    
    TASK_TYPE_COLORS = {
        "课程": "#22c55e",
        "论文": "#3b82f6",
        "实习": "#f59e0b",
        "竞赛": "#8b5cf6",
        "导师沟通": "#ef4444",
        "其他": "#64748b"
    }
    
    GOAL_TYPE_COLORS = {
        "读博": "#8b5cf6",
        "就业": "#f59e0b",
        "发论文": "#3b82f6",
        "奖学金": "#f59e0b",
        "项目": "#22c55e",
        "其他": "#64748b"
    }
    
    CHIP_COLORS = {
        "高": "#ef4444",
        "中": "#f59e0b",
        "低": "#22c55e"
    }
    
    @staticmethod
    def get_progress_color(progress: float) -> str:
        if progress >= 80:
            return Colors.ACCENT_SUCCESS
        elif progress >= 60:
            return Colors.ACCENT_WARNING
        elif progress >= 40:
            return Colors.ACCENT_PRIMARY
        elif progress >= 20:
            return Colors.ACCENT_PURPLE
        else:
            return Colors.ACCENT_DANGER
    
    @staticmethod
    def get_task_type_color(task_type: str) -> str:
        return Colors.TASK_TYPE_COLORS.get(task_type, Colors.TASK_TYPE_COLORS["其他"])
    
    @staticmethod
    def get_goal_type_color(goal_type: str) -> str:
        return Colors.GOAL_TYPE_COLORS.get(goal_type, Colors.GOAL_TYPE_COLORS["其他"])


class Fonts:
    FAMILY = "Microsoft YaHei UI, Segoe UI, Roboto, Arial, sans-serif"
    FAMILY_TITLE = "Microsoft YaHei UI, SimHei, sans-serif"
    FAMILY_MONO = "Consolas, Monaco, monospace"
    
    SIZE_H1 = 26
    SIZE_H2 = 22
    SIZE_H3 = 18
    SIZE_TITLE = 16
    SIZE_SUBTITLE = 14
    SIZE_NORMAL = 13
    SIZE_SMALL = 12
    SIZE_TINY = 11
    SIZE_MICRO = 10
    
    WEIGHT_BOLD = "bold"
    WEIGHT_SEMIBOLD = "bold"
    WEIGHT_NORMAL = "normal"
    WEIGHT_LIGHT = "normal"


class Spacing:
    XS = 2
    SM = 4
    MD = 6
    LG = 8
    XL = 12
    XXL = 16
    XXXL = 20
    XXXXL = 24
    
    CARD_PADDING = 12
    SECTION_PADDING = 14
    WINDOW_PADDING = 16
    
    BORDER_RADIUS = 8
    BORDER_RADIUS_SMALL = 6
    BORDER_RADIUS_LARGE = 12
    BORDER_RADIUS_PILL = 20


class Shadows:
    @staticmethod
    def get_shadow_style(intensity: str = "medium") -> dict:
        if intensity == "light":
            return {
                "relief": "flat",
                "bd": 0
            }
        elif intensity == "heavy":
            return {
                "relief": "flat",
                "bd": 0
            }
        else:
            return {
                "relief": "flat",
                "bd": 0
            }


class Styles:
    @staticmethod
    def get_tk_style() -> dict:
        return {
            "bg": Colors.BG_MAIN,
            "fg": Colors.TEXT_PRIMARY,
            "font": (Fonts.FAMILY, Fonts.SIZE_NORMAL)
        }
    
    @staticmethod
    def get_card_style(accented: bool = False) -> dict:
        return {
            "bg": Colors.BG_CARD,
            "relief": "flat",
            "bd": 0,
            "highlightbackground": Colors.BORDER_COLOR if not accented else Colors.BORDER_ACCENT,
            "highlightthickness": 1
        }
    
    @staticmethod
    def get_title_style() -> dict:
        return {
            "bg": Colors.BG_CARD,
            "fg": Colors.TEXT_PRIMARY,
            "font": (Fonts.FAMILY_TITLE, Fonts.SIZE_TITLE, Fonts.WEIGHT_BOLD)
        }
    
    @staticmethod
    def get_subtitle_style() -> dict:
        return {
            "bg": Colors.BG_CARD,
            "fg": Colors.TEXT_SECONDARY,
            "font": (Fonts.FAMILY, Fonts.SIZE_SUBTITLE)
        }
    
    @staticmethod
    def get_button_style(primary: bool = False, success: bool = False, danger: bool = False, ghost: bool = False) -> dict:
        if ghost:
            return {
                "bg": Colors.BG_CARD,
                "fg": Colors.ACCENT_PRIMARY,
                "font": (Fonts.FAMILY, Fonts.SIZE_SMALL, Fonts.WEIGHT_SEMIBOLD),
                "relief": "flat",
                "bd": 0,
                "padx": 12,
                "pady": 6,
                "cursor": "hand2",
                "activebackground": Colors.BG_HOVER,
                "activeforeground": Colors.TEXT_PRIMARY
            }
        elif primary:
            return {
                "bg": Colors.ACCENT_PRIMARY,
                "fg": "#ffffff",
                "font": (Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
                "relief": "flat",
                "bd": 0,
                "padx": 16,
                "pady": 8,
                "cursor": "hand2",
                "activebackground": "#2563eb",
                "activeforeground": "#ffffff"
            }
        elif success:
            return {
                "bg": Colors.ACCENT_SUCCESS,
                "fg": "#ffffff",
                "font": (Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
                "relief": "flat",
                "bd": 0,
                "padx": 16,
                "pady": 8,
                "cursor": "hand2",
                "activebackground": "#16a34a",
                "activeforeground": "#ffffff"
            }
        elif danger:
            return {
                "bg": Colors.ACCENT_DANGER,
                "fg": "#ffffff",
                "font": (Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
                "relief": "flat",
                "bd": 0,
                "padx": 16,
                "pady": 8,
                "cursor": "hand2",
                "activebackground": "#dc2626",
                "activeforeground": "#ffffff"
            }
        else:
            return {
                "bg": Colors.BG_CARD_LIGHT,
                "fg": Colors.TEXT_PRIMARY,
                "font": (Fonts.FAMILY, Fonts.SIZE_NORMAL),
                "relief": "flat",
                "bd": 0,
                "padx": 16,
                "pady": 8,
                "cursor": "hand2",
                "activebackground": Colors.BG_HOVER,
                "activeforeground": Colors.TEXT_PRIMARY
            }
    
    @staticmethod
    def get_text_button_style(danger: bool = False) -> dict:
        if danger:
            return {
                "bg": Colors.BG_CARD,
                "fg": Colors.ACCENT_DANGER,
                "font": (Fonts.FAMILY, Fonts.SIZE_SMALL, Fonts.WEIGHT_SEMIBOLD),
                "relief": "flat",
                "bd": 0,
                "padx": 8,
                "pady": 4,
                "cursor": "hand2",
                "activebackground": Colors.BG_HOVER,
                "activeforeground": Colors.ACCENT_DANGER
            }
        return {
            "bg": Colors.BG_CARD,
            "fg": Colors.ACCENT_PRIMARY,
            "font": (Fonts.FAMILY, Fonts.SIZE_SMALL, Fonts.WEIGHT_SEMIBOLD),
            "relief": "flat",
            "bd": 0,
            "padx": 8,
            "pady": 4,
            "cursor": "hand2",
            "activebackground": Colors.BG_HOVER,
            "activeforeground": Colors.ACCENT_PRIMARY
        }
    
    @staticmethod
    def get_chip_style(color: str = None) -> dict:
        return {
            "bg": color if color else Colors.BG_CARD_LIGHT,
            "fg": "#ffffff" if color else Colors.TEXT_PRIMARY,
            "font": (Fonts.FAMILY, Fonts.SIZE_TINY, Fonts.WEIGHT_SEMIBOLD),
            "relief": "flat",
            "bd": 0,
            "padx": 8,
            "pady": 3
        }
    
    @staticmethod
    def get_stat_card_style() -> dict:
        return {
            "bg": Colors.BG_CARD_LIGHT,
            "relief": "flat",
            "bd": 0
        }
    
    @staticmethod
    def get_input_style() -> dict:
        return {
            "bg": Colors.BG_MAIN,
            "fg": Colors.TEXT_PRIMARY,
            "font": (Fonts.FAMILY, Fonts.SIZE_NORMAL),
            "insertbackground": Colors.ACCENT_PRIMARY,
            "selectbackground": Colors.ACCENT_PRIMARY,
            "selectforeground": "#ffffff",
            "relief": "solid",
            "bd": 1,
            "highlightthickness": 1,
            "highlightbackground": Colors.BORDER_COLOR,
            "highlightcolor": Colors.ACCENT_PRIMARY
        }
    
    @staticmethod
    def get_textarea_style() -> dict:
        return {
            "bg": Colors.BG_MAIN,
            "fg": Colors.TEXT_PRIMARY,
            "font": (Fonts.FAMILY, Fonts.SIZE_NORMAL),
            "insertbackground": Colors.ACCENT_PRIMARY,
            "selectbackground": Colors.ACCENT_PRIMARY,
            "selectforeground": "#ffffff",
            "relief": "solid",
            "bd": 1,
            "highlightthickness": 1,
            "highlightbackground": Colors.BORDER_COLOR,
            "highlightcolor": Colors.ACCENT_PRIMARY
        }
    
    @staticmethod
    def get_label_style(secondary: bool = False, muted: bool = False, accent: bool = False) -> dict:
        if muted:
            fg = Colors.TEXT_MUTED
        elif secondary:
            fg = Colors.TEXT_SECONDARY
        elif accent:
            fg = Colors.ACCENT_PRIMARY
        else:
            fg = Colors.TEXT_PRIMARY
        
        return {
            "bg": Colors.BG_CARD,
            "fg": fg,
            "font": (Fonts.FAMILY, Fonts.SIZE_NORMAL)
        }

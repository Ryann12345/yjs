class Colors:
    BG_MAIN = "#f0f2f5"
    BG_CARD = "#ffffff"
    BG_SIDEBAR = "#2c3e50"
    BG_HEADER = "#1a73e8"
    BG_HOVER = "#f8f9fa"
    BG_SECTION = "#e8f0fe"
    
    TEXT_PRIMARY = "#202124"
    TEXT_SECONDARY = "#5f6368"
    TEXT_LIGHT = "#ffffff"
    TEXT_DISABLED = "#9aa0a6"
    
    ACCENT_PRIMARY = "#1a73e8"
    ACCENT_SUCCESS = "#34a853"
    ACCENT_WARNING = "#fbbc04"
    ACCENT_DANGER = "#ea4335"
    ACCENT_INFO = "#4285f4"
    ACCENT_PURPLE = "#9334e6"
    
    BORDER_COLOR = "#dadce0"
    BORDER_LIGHT = "#e8eaed"
    
    SHADOW_COLOR = "rgba(0, 0, 0, 0.1)"
    
    TASK_TYPE_COLORS = {
        "课程": "#34a853",
        "论文": "#1a73e8",
        "实习": "#fbbc04",
        "竞赛": "#9334e6",
        "导师沟通": "#ea4335",
        "其他": "#5f6368"
    }
    
    GOAL_TYPE_COLORS = {
        "读博": "#9334e6",
        "就业": "#fbbc04",
        "发论文": "#1a73e8",
        "奖学金": "#fbbc04",
        "项目": "#34a853",
        "其他": "#5f6368"
    }
    
    CARD_GRADIENT_START = "#ffffff"
    CARD_GRADIENT_END = "#f8f9fa"
    
    @staticmethod
    def get_progress_color(progress: float) -> str:
        if progress >= 80:
            return Colors.ACCENT_SUCCESS
        elif progress >= 50:
            return Colors.ACCENT_WARNING
        elif progress >= 30:
            return Colors.ACCENT_INFO
        else:
            return Colors.ACCENT_DANGER
    
    @staticmethod
    def get_task_type_color(task_type: str) -> str:
        return Colors.TASK_TYPE_COLORS.get(task_type, Colors.TASK_TYPE_COLORS["其他"])
    
    @staticmethod
    def get_goal_type_color(goal_type: str) -> str:
        return Colors.GOAL_TYPE_COLORS.get(goal_type, Colors.GOAL_TYPE_COLORS["其他"])


class Fonts:
    FAMILY = "Microsoft YaHei UI, Segoe UI, Arial, sans-serif"
    FAMILY_TITLE = "Microsoft YaHei UI, SimHei, sans-serif"
    
    SIZE_H1 = 24
    SIZE_H2 = 20
    SIZE_H3 = 18
    SIZE_TITLE = 16
    SIZE_SUBTITLE = 14
    SIZE_NORMAL = 13
    SIZE_SMALL = 11
    SIZE_TINY = 10
    
    WEIGHT_BOLD = "bold"
    WEIGHT_SEMIBOLD = "bold"
    WEIGHT_NORMAL = "normal"
    WEIGHT_LIGHT = "normal"


class Spacing:
    XS = 2
    SM = 4
    MD = 8
    LG = 12
    XL = 16
    XXL = 24
    XXXL = 32
    
    CARD_PADDING = 16
    SECTION_PADDING = 20
    WINDOW_PADDING = 24
    
    BORDER_RADIUS = 8
    BORDER_RADIUS_SMALL = 4
    BORDER_RADIUS_LARGE = 12


class Styles:
    @staticmethod
    def get_tk_style() -> dict:
        return {
            "bg": Colors.BG_MAIN,
            "fg": Colors.TEXT_PRIMARY,
            "font": (Fonts.FAMILY, Fonts.SIZE_NORMAL)
        }
    
    @staticmethod
    def get_card_style() -> dict:
        return {
            "bg": Colors.BG_CARD,
            "relief": "flat",
            "bd": 0,
            "highlightbackground": Colors.BORDER_COLOR,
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
    def get_button_style(primary: bool = False, success: bool = False, danger: bool = False) -> dict:
        if primary:
            return {
                "bg": Colors.ACCENT_PRIMARY,
                "fg": "#ffffff",
                "font": (Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
                "relief": "flat",
                "bd": 0,
                "padx": 20,
                "pady": 10,
                "cursor": "hand2",
                "activebackground": "#1557b0"
            }
        elif success:
            return {
                "bg": Colors.ACCENT_SUCCESS,
                "fg": "#ffffff",
                "font": (Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
                "relief": "flat",
                "bd": 0,
                "padx": 20,
                "pady": 10,
                "cursor": "hand2",
                "activebackground": "#2d8e47"
            }
        elif danger:
            return {
                "bg": Colors.ACCENT_DANGER,
                "fg": "#ffffff",
                "font": (Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
                "relief": "flat",
                "bd": 0,
                "padx": 20,
                "pady": 10,
                "cursor": "hand2",
                "activebackground": "#c23328"
            }
        else:
            return {
                "bg": Colors.BG_CARD,
                "fg": Colors.TEXT_PRIMARY,
                "font": (Fonts.FAMILY, Fonts.SIZE_NORMAL),
                "relief": "solid",
                "bd": 1,
                "padx": 20,
                "pady": 10,
                "cursor": "hand2",
                "activebackground": Colors.BG_HOVER
            }
    
    @staticmethod
    def get_text_button_style() -> dict:
        return {
            "bg": Colors.BG_CARD,
            "fg": Colors.ACCENT_PRIMARY,
            "font": (Fonts.FAMILY, Fonts.SIZE_SMALL, Fonts.WEIGHT_SEMIBOLD),
            "relief": "flat",
            "bd": 0,
            "padx": 8,
            "pady": 4,
            "cursor": "hand2",
            "activebackground": Colors.BG_HOVER
        }
    
    @staticmethod
    def get_chip_style() -> dict:
        return {
            "bg": Colors.BG_SECTION,
            "fg": Colors.TEXT_PRIMARY,
            "font": (Fonts.FAMILY, Fonts.SIZE_SMALL),
            "relief": "flat",
            "bd": 0,
            "padx": 10,
            "pady": 4
        }
    
    @staticmethod
    def get_stat_card_style() -> dict:
        return {
            "bg": Colors.BG_CARD,
            "relief": "flat",
            "bd": 0,
            "highlightbackground": Colors.BORDER_LIGHT,
            "highlightthickness": 1
        }

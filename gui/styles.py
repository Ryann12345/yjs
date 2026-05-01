class Colors:
    BG_MAIN = "#f5f5f5"
    BG_CARD = "#ffffff"
    BG_SIDEBAR = "#2c3e50"
    BG_HEADER = "#34495e"
    
    TEXT_PRIMARY = "#2c3e50"
    TEXT_SECONDARY = "#7f8c8d"
    TEXT_LIGHT = "#ecf0f1"
    
    ACCENT_PRIMARY = "#3498db"
    ACCENT_SUCCESS = "#27ae60"
    ACCENT_WARNING = "#f39c12"
    ACCENT_DANGER = "#e74c3c"
    ACCENT_INFO = "#3498db"
    
    BORDER_COLOR = "#e0e0e0"
    
    TASK_TYPE_COLORS = {
        "课程": "#4CAF50",
        "论文": "#2196F3",
        "实习": "#FF9800",
        "竞赛": "#9C27B0",
        "导师沟通": "#F44336",
        "其他": "#607D8B"
    }
    
    GOAL_TYPE_COLORS = {
        "读博": "#9C27B0",
        "就业": "#FF9800",
        "发论文": "#2196F3",
        "奖学金": "#FFEB3B",
        "项目": "#4CAF50",
        "其他": "#607D8B"
    }
    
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


class Fonts:
    FAMILY = "Microsoft YaHei UI, Segoe UI, Arial, sans-serif"
    
    SIZE_TITLE = 16
    SIZE_SUBTITLE = 14
    SIZE_NORMAL = 12
    SIZE_SMALL = 10
    
    WEIGHT_BOLD = "bold"
    WEIGHT_NORMAL = "normal"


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
            "bd": 1
        }
    
    @staticmethod
    def get_title_style() -> dict:
        return {
            "bg": Colors.BG_CARD,
            "fg": Colors.TEXT_PRIMARY,
            "font": (Fonts.FAMILY, Fonts.SIZE_TITLE, Fonts.WEIGHT_BOLD)
        }
    
    @staticmethod
    def get_subtitle_style() -> dict:
        return {
            "bg": Colors.BG_CARD,
            "fg": Colors.TEXT_SECONDARY,
            "font": (Fonts.FAMILY, Fonts.SIZE_SUBTITLE)
        }
    
    @staticmethod
    def get_button_style(primary: bool = False) -> dict:
        if primary:
            return {
                "bg": Colors.ACCENT_PRIMARY,
                "fg": "#ffffff",
                "font": (Fonts.FAMILY, Fonts.SIZE_NORMAL),
                "relief": "flat",
                "bd": 0,
                "padx": 15,
                "pady": 8,
                "cursor": "hand2"
            }
        else:
            return {
                "bg": Colors.BG_CARD,
                "fg": Colors.TEXT_PRIMARY,
                "font": (Fonts.FAMILY, Fonts.SIZE_NORMAL),
                "relief": "solid",
                "bd": 1,
                "padx": 15,
                "pady": 8,
                "cursor": "hand2"
            }

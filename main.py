"""
研究生规划助手
一款帮助研究生规划学习和生活的工具软件。

功能特性：
- 个人信息设置（专业、年级、研究方向、目标）
- 任务管理（课程、论文、实习、竞赛、导师沟通等）
- 目标管理（读博、就业、发论文等）
- 时间线视图
- 进度跟踪
- 智能提醒
- 规划建议
- 本地数据存储
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui import MainWindow
from storage import DataManager


def main():
    data_manager = DataManager()
    app = MainWindow(data_manager)
    app.run()


if __name__ == "__main__":
    main()

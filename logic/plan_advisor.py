from typing import List, Dict, Optional
from datetime import date, timedelta
from collections import defaultdict

from models import UserInfo, TargetType, Task, TaskType, TaskStatus, Goal, GoalType, GoalStatus


class PlanAdvisor:
    def __init__(self):
        self.target_specific_advice = {
            TargetType.PHD: [
                "建议尽早联系目标院校导师，了解招生要求",
                "注重学术论文发表，尤其是SCI/SSCI期刊",
                "积极参与学术会议，扩展学术人脉",
                "保持较高的GPA，部分院校有成绩要求",
                "准备推荐信，提前联系合适的推荐人"
            ],
            TargetType.EMPLOYMENT: [
                "提前准备简历和自我介绍，突出相关经历",
                "多参加实习，积累行业经验和人脉",
                "关注目标行业的招聘信息和趋势",
                "准备面试，常见问题和专业知识都要复习",
                "考取相关的职业资格证书可能有帮助"
            ],
            TargetType.PAPER: [
                "尽早确定研究方向和论文题目",
                "制定详细的文献阅读计划",
                "定期与导师沟通研究进展",
                "注意期刊的投稿周期和要求",
                "尽早开始写作，预留修改时间"
            ],
            TargetType.OTHER: [
                "定期评估你的目标进展",
                "根据实际情况调整计划",
                "保持学习的连贯性和系统性",
                "注意劳逸结合，避免过度压力"
            ]
        }

    def get_basic_advice(self, user_info: Optional[UserInfo]) -> List[str]:
        advice = []

        if user_info is None:
            advice.append("请先完善你的个人信息（专业、年级、研究方向、目标），系统将为你提供更个性化的建议。")
            return advice

        if not user_info.major:
            advice.append("建议补充专业信息，有助于更精准的规划建议。")
        if not user_info.grade:
            advice.append("建议补充年级信息，系统可以根据年级推荐更合适的规划。")
        if not user_info.research_direction:
            advice.append("确定研究方向有助于更有针对性地规划任务。")
        if not user_info.target:
            advice.append("明确目标（读博/就业/发论文）是制定规划的第一步。")

        return advice

    def get_target_specific_advice(self, target: Optional[TargetType]) -> List[str]:
        if target is None:
            return []
        return self.target_specific_advice.get(target, self.target_specific_advice[TargetType.OTHER])

    def get_task_based_advice(self, tasks: List[Task]) -> List[str]:
        advice = []

        if not tasks:
            advice.append("建议开始添加任务，系统会帮助你跟踪进度。")
            return advice

        overdue_tasks = [t for t in tasks if t.status == TaskStatus.OVERDUE]
        if overdue_tasks:
            advice.append(f"有 {len(overdue_tasks)} 个任务已逾期，建议优先处理。")

        urgent_tasks = [t for t in tasks if t.is_urgent() and t.status != TaskStatus.COMPLETED]
        if urgent_tasks:
            advice.append(f"有 {len(urgent_tasks)} 个紧急任务，即将截止，请尽快处理。")

        no_deadline_tasks = [t for t in tasks if t.end_date is None and t.status != TaskStatus.COMPLETED]
        if len(no_deadline_tasks) > 2:
            advice.append(f"有 {len(no_deadline_tasks)} 个任务未设置截止日期，建议为重要任务设置明确的时间节点。")

        in_progress_tasks = [t for t in tasks if t.status == TaskStatus.IN_PROGRESS]
        if len(in_progress_tasks) > 5:
            advice.append(f"当前有 {len(in_progress_tasks)} 个任务在进行中，建议合理分配时间，避免压力过大。")

        return advice

    def get_goal_based_advice(self, goals: List[Goal]) -> List[str]:
        advice = []

        if not goals:
            advice.append("建议设定长期目标，这将帮助你更系统地规划研究生生涯。")
            return advice

        active_goals = [g for g in goals if g.status in [GoalStatus.NOT_STARTED, GoalStatus.IN_PROGRESS]]

        for goal in active_goals:
            if goal.progress < 30 and goal.get_days_remaining() is not None:
                days = goal.get_days_remaining()
                if days and days < 30:
                    advice.append(f"目标「{goal.name}」进度仅 {goal.progress:.0f}%，但只剩 {days} 天，需要加快进度。")

        no_target_date_goals = [g for g in active_goals if g.target_date is None]
        if no_target_date_goals:
            advice.append(f"有 {len(no_target_date_goals)} 个目标未设置目标日期，建议设定明确的时间期限。")

        return advice

    def get_time_management_advice(self, tasks: List[Task], goals: List[Goal]) -> List[str]:
        advice = []

        all_tasks = [t for t in tasks if t.status != TaskStatus.COMPLETED]
        all_goals = [g for g in goals if g.status in [GoalStatus.NOT_STARTED, GoalStatus.IN_PROGRESS]]

        if len(all_tasks) >= 10:
            advice.append("任务数量较多，建议使用时间管理技巧（如番茄工作法）提高效率。")

        course_tasks = [t for t in all_tasks if t.task_type == TaskType.COURSE]
        paper_tasks = [t for t in all_tasks if t.task_type == TaskType.PAPER]
        internship_tasks = [t for t in all_tasks if t.task_type == TaskType.INTERNSHIP]

        if course_tasks and not paper_tasks and not internship_tasks:
            advice.append("目前主要是课程任务，建议适当分配时间到科研或实习上，丰富研究生经历。")

        if paper_tasks and len(paper_tasks) >= 3:
            advice.append("同时进行多项论文相关任务，建议合理安排时间，确保研究质量。")

        return advice

    def get_comprehensive_advice(self, user_info: Optional[UserInfo], 
                                  tasks: List[Task], 
                                  goals: List[Goal]) -> Dict[str, List[str]]:
        all_advice = {
            "基础建议": self.get_basic_advice(user_info),
            "目标相关建议": self.get_target_specific_advice(user_info.target if user_info else None),
            "任务建议": self.get_task_based_advice(tasks),
            "目标进度建议": self.get_goal_based_advice(goals),
            "时间管理建议": self.get_time_management_advice(tasks, goals)
        }

        return {k: v for k, v in all_advice.items() if v}

    def generate_advice_report(self, user_info: Optional[UserInfo],
                                tasks: List[Task],
                                goals: List[Goal]) -> str:
        advice_dict = self.get_comprehensive_advice(user_info, tasks, goals)

        lines = ["=" * 50]
        lines.append("规划建议")
        lines.append("=" * 50)

        for category, advice_list in advice_dict.items():
            lines.append(f"\n【{category}】")
            for i, advice in enumerate(advice_list, 1):
                lines.append(f"  {i}. {advice}")

        if not any(advice_dict.values()):
            lines.append("\n你目前的规划状态良好，请继续保持！")

        lines.append(f"\n{'=' * 50}")

        return "\n".join(lines)

    def get_priority_tasks_suggestion(self, tasks: List[Task]) -> List[Task]:
        prioritized = []

        for task in tasks:
            if task.status == TaskStatus.COMPLETED:
                continue

            priority_score = 0

            if task.priority.value == "高":
                priority_score += 3
            elif task.priority.value == "中":
                priority_score += 2
            else:
                priority_score += 1

            days_remaining = task.get_days_until_deadline()
            if days_remaining is not None:
                if days_remaining < 0:
                    priority_score += 5
                elif days_remaining <= 3:
                    priority_score += 4
                elif days_remaining <= 7:
                    priority_score += 2

            if task.status == TaskStatus.IN_PROGRESS:
                priority_score += 1

            prioritized.append((task, priority_score))

        prioritized.sort(key=lambda x: x[1], reverse=True)

        return [task for task, score in prioritized]

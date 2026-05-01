from typing import List, Dict, Optional
from datetime import date, timedelta
from enum import Enum

from models import Task, TaskType, TaskStatus, Goal, GoalType, GoalStatus
from logic.plan_advisor import PlanAdvisor


class AdviceCategory(Enum):
    TIME_MANAGEMENT = "时间管理"
    PRIORITY = "优先级"
    PROGRESS_TRACKING = "进度跟踪"
    SUGGESTION = "建议"
    RISK = "风险"


class Advices:
    def __init__(self, title: str, description: str, category: str = "建议",
                 action: Optional[str] = None, target_id: Optional[str] = None,
                 action_text: str = "查看详情"):
        self.title = title
        self.description = description
        self.category = AdviceCategory(category)
        self.action = action
        self.target_id = target_id
        self.action_text = action_text


class AdviceManager:
    def __init__(self, tasks: List[Task], goals: List[Goal]):
        self.tasks = tasks
        self.goals = goals
        self.plan_advisor = PlanAdvisor()

    def get_all_advices(self) -> List[Advices]:
        advices = []
        
        advices.extend(self._get_task_advices())
        advices.extend(self._get_goal_advices())
        advices.extend(self._get_time_management_advices())
        advices.extend(self._get_priority_advices())
        
        return advices

    def _get_task_advices(self) -> List[Advices]:
        advices = []
        
        overdue_tasks = [t for t in self.tasks if t.status == TaskStatus.OVERDUE]
        for task in overdue_tasks:
            advices.append(Advices(
                title=f"任务「{task.title}」已逾期",
                description="该任务已超过截止日期，请尽快完成或调整计划。",
                category="风险",
                action="edit_task",
                target_id=task.id,
                action_text="编辑任务"
            ))
        
        urgent_tasks = [t for t in self.tasks if t.is_urgent() and t.status != TaskStatus.COMPLETED]
        for task in urgent_tasks:
            days_remaining = task.get_days_until_deadline()
            if days_remaining is not None and days_remaining <= 2 and days_remaining >= 0:
                if days_remaining == 0:
                    desc = "该任务今天截止，请优先处理。"
                else:
                    desc = f"该任务还剩 {days_remaining} 天，建议尽快开始。"
                
                advices.append(Advices(
                    title=f"任务「{task.title}」即将截止",
                    description=desc,
                    category="时间管理",
                    action="edit_task",
                    target_id=task.id,
                    action_text="查看任务"
                ))
        
        in_progress_tasks = [t for t in self.tasks if t.status == TaskStatus.IN_PROGRESS]
        if len(in_progress_tasks) > 5:
            advices.append(Advices(
                title="同时进行的任务较多",
                description=f"当前有 {len(in_progress_tasks)} 个任务在进行中，建议合理分配时间，避免压力过大。",
                category="时间管理"
            ))
        
        no_deadline_tasks = [t for t in self.tasks if t.end_date is None and t.status != TaskStatus.COMPLETED]
        if len(no_deadline_tasks) > 2:
            advices.append(Advices(
                title="部分任务未设置截止日期",
                description=f"有 {len(no_deadline_tasks)} 个任务未设置截止日期，建议为重要任务设置明确的时间节点。",
                category="进度跟踪"
            ))
        
        if not self.tasks:
            advices.append(Advices(
                title="还没有创建任务",
                description="建议开始添加任务，系统会帮助你跟踪进度和提供提醒。",
                category="建议",
                action="create_task",
                action_text="新建任务"
            ))
        
        return advices

    def _get_goal_advices(self) -> List[Advices]:
        advices = []
        
        active_goals = [g for g in self.goals if g.status in [GoalStatus.NOT_STARTED, GoalStatus.IN_PROGRESS]]
        
        for goal in active_goals:
            if goal.progress < 30:
                days_remaining = goal.get_days_remaining()
                if days_remaining is not None:
                    if days_remaining < 0:
                        advices.append(Advices(
                            title=f"目标「{goal.name}」已逾期",
                            description=f"该目标进度仅 {goal.progress:.0f}%，已超过目标日期，请重新评估或调整计划。",
                            category="风险",
                            action="edit_goal",
                            target_id=goal.id,
                            action_text="编辑目标"
                        ))
                    elif days_remaining < 30:
                        advices.append(Advices(
                            title=f"目标「{goal.name}」进度偏低",
                            description=f"该目标进度仅 {goal.progress:.0f}%，但只剩 {days_remaining} 天，需要加快进度。",
                            category="进度跟踪",
                            action="edit_goal",
                            target_id=goal.id,
                            action_text="更新进度"
                        ))
        
        no_target_date_goals = [g for g in active_goals if g.target_date is None]
        if no_target_date_goals:
            advices.append(Advices(
                title="部分目标未设置目标日期",
                description=f"有 {len(no_target_date_goals)} 个目标未设置目标日期，建议设定明确的时间期限。",
                category="进度跟踪"
            ))
        
        if not self.goals:
            advices.append(Advices(
                title="还没有设定目标",
                description="建议设定长期目标，这将帮助你更系统地规划研究生生涯。",
                category="建议",
                action="create_goal",
                action_text="新建目标"
            ))
        
        return advices

    def _get_time_management_advices(self) -> List[Advices]:
        advices = []
        
        all_tasks = [t for t in self.tasks if t.status != TaskStatus.COMPLETED]
        
        if len(all_tasks) >= 10:
            advices.append(Advices(
                title="任务数量较多",
                description="任务数量较多，建议使用时间管理技巧（如番茄工作法）提高效率。",
                category="时间管理"
            ))
        
        course_tasks = [t for t in all_tasks if t.task_type == TaskType.COURSE]
        paper_tasks = [t for t in all_tasks if t.task_type == TaskType.PAPER]
        internship_tasks = [t for t in all_tasks if t.task_type == TaskType.INTERNSHIP]
        
        if course_tasks and not paper_tasks and not internship_tasks:
            advices.append(Advices(
                title="任务类型较为单一",
                description="目前主要是课程任务，建议适当分配时间到科研或实习上，丰富研究生经历。",
                category="建议"
            ))
        
        if paper_tasks and len(paper_tasks) >= 3:
            advices.append(Advices(
                title="多项论文任务进行中",
                description="同时进行多项论文相关任务，建议合理安排时间，确保研究质量。",
                category="时间管理"
            ))
        
        return advices

    def _get_priority_advices(self) -> List[Advices]:
        advices = []
        
        high_priority_tasks = [t for t in self.tasks if t.priority.value == "高" and t.status != TaskStatus.COMPLETED]
        
        if len(high_priority_tasks) >= 3:
            advices.append(Advices(
                title="高优先级任务较多",
                description=f"有 {len(high_priority_tasks)} 个高优先级任务，建议优先处理这些任务。",
                category="优先级"
            ))
        
        return advices

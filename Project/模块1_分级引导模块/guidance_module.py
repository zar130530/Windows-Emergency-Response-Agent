"""
分级引导模块 —— Guidance Module
负责等级递进控制、状态条渲染、决策点引导、NPC对话管理、事件升级判定
"""

import sys
import os
# 将项目根目录加入路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from 工具.utils import (
    format_status_bar,
    format_npc,
    format_decision_point,
    format_alert,
)
from 数据.scenario_data import (
    NPC_DIALOGUES,
    LEVEL1_DECISIONS,
    LEVEL2_DECISIONS,
    LEVEL3_DECISIONS,
)


class GuidanceModule:
    """分级引导模块：管理整个实训的等级递进、状态展示和分支引导"""

    def __init__(self):
        # 当前状态
        self.level = 1                # 当前响应级别 1/2/3
        self.event_level = "一般安全事件（四级）"
        self.remain_min = 60
        self.tasks_done = 0
        self.tasks_total = 3
        self.completed_decisions = []  # 已完成的分支列表
        self.failed = False
        self.role_code = None          # 当前角色代码

        # 等级配置映射
        self.level_config = {
            1: {"event_level": "一般安全事件（四级）", "remain": 60, "tasks": 3, "decisions": LEVEL1_DECISIONS},
            2: {"event_level": "较大安全事件（三级）", "remain": 45, "tasks": 3, "decisions": LEVEL2_DECISIONS},
            3: {"event_level": "重大安全事件（二级）", "remain": 30, "tasks": 3, "decisions": LEVEL3_DECISIONS},
        }

    # ===================== 状态管理 =====================

    def set_role(self, role_code: str):
        """设置当前角色"""
        self.role_code = role_code

    def get_status_bar(self) -> str:
        """获取当前状态条"""
        return format_status_bar(
            self.level,
            self.event_level,
            self.remain_min,
            self.tasks_done,
            self.tasks_total,
        )

    def refresh_status(self):
        """根据当前等级刷新状态"""
        config = self.level_config.get(self.level)
        if config:
            self.event_level = config["event_level"]
            self.remain_min = config["remain"]
            self.tasks_total = config["tasks"]
            self.tasks_done = 0

    # ===================== 等级管理 =====================

    def upgrade_level(self, failure: bool = False) -> str:
        """升级到下一级，返回升级告警消息"""
        old_level = self.level
        self.level += 1

        if self.level > 3:
            return "所有等级已完成，实训结束。"

        self.refresh_status()
        self.completed_decisions = []
        self.tasks_done = 0

        if failure:
            msg = self._get_failure_upgrade_message(old_level, self.level)
        else:
            msg = self._get_normal_upgrade_message(self.level)

        return msg

    def _get_failure_upgrade_message(self, old_level: int, new_level: int) -> str:
        """获取失败升级消息"""
        messages = {
            (1, 2): (
                "你刚清理完表面账号，但隐藏的计划任务没发现。"
                "攻击者利用残留后门在深夜上传了 Webshell，拿到了更高权限。"
                f"事件升级为**较大安全事件（三级）**，启动**二级响应**。"
            ),
            (2, 3): (
                "你以为清干净了，但残留了一个注册表启动项。"
                "第二天，攻击者通过远控木马重新接入，批量投放了勒索病毒。"
                "多台服务器数据被加密，桌面出现勒索信。"
                f"事件升级为**重大安全事件（二级）**，启动**三级响应**。"
            ),
        }
        msg = messages.get((old_level, new_level), "事件升级，启动更高级别响应。")
        return format_alert("事件升级告警", msg)

    def _get_normal_upgrade_message(self, new_level: int) -> str:
        """获取正常升级消息"""
        messages = {
            2: "一级响应处置完成。经确认，事件中发现的 Webshell 后门需要进一步处置，自动进入**二级响应**。",
            3: "二级响应处置完成。事件溯源显示攻击者可能已投放勒索病毒，自动进入**三级响应**。",
        }
        msg = messages.get(new_level, "进入下一级响应。")
        return format_alert("响应级别升级", msg)

    # ===================== 决策引导 =====================

    def get_decision_point(self) -> tuple:
        """获取当前等级的决策点，返回 (描述文字, 选项字典)"""
        decisions = self.level_config[self.level]["decisions"]
        remaining = {}
        for key, dec in decisions.items():
            if key not in self.completed_decisions:
                remaining[key] = dec

        if not remaining:
            return None, None

        title = f"请选择处置方向（第 {self.level} 级响应）"
        options = [f"{dec['title']}" for key, dec in remaining.items()]
        return format_decision_point(title, options), remaining

    def select_decision(self, choice_idx: int) -> tuple:
        """选择某个决策分支，返回 (findings, next_branch, steps)"""
        decisions = self.level_config[self.level]["decisions"]
        remaining = {}
        for key, dec in decisions.items():
            if key not in self.completed_decisions:
                remaining[key] = dec

        keys = list(remaining.keys())
        if choice_idx < 0 or choice_idx >= len(keys):
            return None, None, None

        chosen_key = keys[choice_idx]
        chosen = remaining[chosen_key]
        self.completed_decisions.append(chosen_key)
        self.tasks_done += 1

        return chosen["findings"], chosen["next_branch"], chosen["steps"]

    # ===================== NPC 对话 =====================

    def get_npc_dialogue(self, key: str) -> str:
        """获取 NPC 对话"""
        dialogue = NPC_DIALOGUES.get(key, "")
        if dialogue:
            return format_npc(dialogue.split("：")[0], "：".join(dialogue.split("：")[1:]))
        return ""

    # ===================== 任务指令 =====================

    def get_task_instruction(self, task: str, tools: list, goal: str) -> str:
        """获取任务指令"""
        from 工具.utils import format_task_instruction
        return format_task_instruction(task, tools, goal)

    # ===================== 通关判定 =====================

    def is_level_complete(self) -> bool:
        """判断当前等级是否所有决策分支已完成"""
        decisions = self.level_config[self.level]["decisions"]
        return len(self.completed_decisions) >= len(decisions)

    def is_all_complete(self) -> bool:
        """判断是否所有等级已完成"""
        return self.level >= 3 and self.is_level_complete()

    def get_completion_info(self) -> dict:
        """获取通关信息"""
        return {
            "level": self.level,
            "event_level": self.event_level,
            "tasks_done": self.tasks_done,
            "tasks_total": self.tasks_total,
            "completed_decisions": self.completed_decisions,
            "all_complete": self.is_all_complete(),
        }


# ===================== 独立运行测试 =====================
if __name__ == "__main__":
    gm = GuidanceModule()
    print("=== 分级引导模块 独立测试 ===")
    print(gm.get_status_bar())
    print()
    desc, options = gm.get_decision_point()
    print(desc)
    print()
    print("测试选择决策 1...")
    findings, next_branch, steps = gm.select_decision(0)
    print(f"发现：{findings}")
    print(f"下一分支：{next_branch}")
    print(f"步骤数：{len(steps) if steps else 0}")
#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Windows 应急响应等级智能体 · 对话式主程序
以对话驱动的状态机模式运行，适配 AI 对话场景
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from 模块1_分级引导模块.guidance_module import GuidanceModule
from 模块2_分级模拟实操模块.simulation_module import SimulationModule
from 模块3_原理讲解模块.explanation_module import ExplanationModule
from 模块4_分级报告生成模块.report_module import ReportModule
from 数据.scenario_data import (
    SCENE_OPENING, ROLES, NPC_DIALOGUES,
    LEVEL1_DECISIONS, LEVEL2_DECISIONS, LEVEL3_DECISIONS,
)
from 工具.utils import (
    format_status_bar, format_scene, format_npc,
    format_decision_point, format_task_instruction,
)


class DialogueSystem:
    """
    对话驱动的应急响应实训系统
    每次调用 process_input() 处理一条用户输入，返回响应文本
    """

    def __init__(self):
        # 初始化所有模块
        self.guidance = GuidanceModule()
        self.simulation = SimulationModule()
        self.explanation = ExplanationModule()
        self.report = ReportModule()

        # 系统状态
        self.state = "opening"          # 当前状态: opening | role_select | decision | practice | level_complete | final_report | ended
        self.role = None                # 当前角色
        self.decision_options = {}      # 当前可用的决策选项
        self.decision_keys = []         # 当前决策键列表
        self.current_steps = []         # 当前步骤列表
        self.level_results = {
            "level1_pass": False, "level2_pass": False, "level3_pass": False,
            "level_time": {}, "level_accuracy": {},
            "total_errors": 0, "total_vulns": 10, "found_vulns": 0,
            "time_used_minutes": {}, "harden_items": {"done": 0, "total": 10},
        }
        self.current_decision_findings = []
        self.role_initialized = False
        self.first_message = True
        self.pending_level_complete = False

    # ===================== 主入口 =====================

    def get_greeting(self) -> str:
        """获取开场问候语（第 1-2 步）"""
        lines = []
        lines.append("=" * 56)
        lines.append("  Windows 应急响应等级智能体 · 实训系统")
        lines.append("=" * 56)
        lines.append("")
        lines.append(format_scene(SCENE_OPENING))
        lines.append("")
        lines.append("-" * 56)
        lines.append("请选择你要扮演的角色（输入数字）：")
        lines.append("-" * 56)
        for key, role in ROLES.items():
            lines.append(f"  **{key}.** {role['name']}")
            lines.append(f"     → {role['view']}")
            lines.append(f"     适合人群：{role['suitable']}")
            lines.append("")
        lines.append("-" * 56)
        lines.append("请输入角色编号 **1**、**2** 或 **3**：")
        self.state = "role_select"
        return "\n".join(lines)

    def process_input(self, user_input: str) -> str:
        """处理用户输入，返回响应文本"""
        user_input = user_input.strip()

        # 全局命令处理
        if user_input.lower() in ["exit", "quit", "退出"]:
            self.state = "ended"
            return "实训结束。感谢参与！"
        if user_input.lower() in ["status", "状态"]:
            return self.guidance.get_status_bar()
        if user_input.lower() in ["help", "帮助"]:
            return self._get_help()
        if user_input.lower() in ["tools", "工具"]:
            return self._show_tools_text()

        # 状态路由
        if self.state == "role_select":
            return self._handle_role_select(user_input)

        # 检查是否询问原理（在任何状态都支持）
        if self.explanation.is_explanation_request(user_input):
            return self.explanation.get_explanation(user_input)

        if self.state == "decision":
            return self._handle_decision(user_input)
        elif self.state == "practice":
            return self._handle_practice(user_input)
        elif self.state == "level_complete":
            return self._handle_level_complete(user_input)
        elif self.state == "ended":
            return "实训已结束。输入任意内容重新开始？"
        else:
            return "系统就绪。请输入内容开始交互。"

    # ===================== 角色选择处理 =====================

    def _handle_role_select(self, user_input: str) -> str:
        """处理角色选择"""
        if user_input not in ROLES:
            return "❌ 无效选择，请输入 **1**、**2** 或 **3**。"

        self.role = ROLES[user_input]
        role_code = self.role["code"]
        self.guidance.set_role(role_code)
        self.simulation.set_role(role_code)
        self.simulation.set_level(1)

        lines = []
        lines.append(f"✅ 已选择「**{self.role['name']}」**")
        lines.append(f"   {self.role['view']}")
        lines.append("")

        # 展示工具
        if role_code == "blue_team":
            tools = self.role["tools"]["level1"]
        else:
            tools = self.role["tools"]
        lines.append("🔧 **初始可用工具清单**：")
        for t in tools:
            lines.append(f"   • `{t}`")
        lines.append("")

        # 进入决策状态
        self.state = "decision"
        lines.append(self._build_decision_prompt())

        return "\n".join(lines)

    # ===================== 决策处理 =====================

    def _build_decision_prompt(self) -> str:
        """构建决策提示"""
        lines = []
        lines.append("")
        lines.append(self.guidance.get_status_bar())
        lines.append("")

        # NPC 对话
        npc_key = f"level{self.guidance.level}_start"
        npc = self.guidance.get_npc_dialogue(npc_key)
        if npc:
            lines.append(npc)
            lines.append("")

        # 决策点
        decisions = self.guidance.level_config[self.guidance.level]["decisions"]
        remaining = {}
        for key, dec in decisions.items():
            if key not in self.guidance.completed_decisions:
                remaining[key] = dec

        self.decision_options = remaining
        self.decision_keys = list(remaining.keys())

        if not remaining:
            self.state = "level_complete"
            return self._handle_level_complete("")

        lines.append("【决策点】请选择处置方向：")
        lines.append("")
        for i, key in enumerate(self.decision_keys, 1):
            lines.append(f"  **{i}.** {remaining[key]['title']}")
        lines.append("")
        lines.append("输入数字选择，或输入「原理/为什么」查询知识点：")

        self.state = "decision"
        return "\n".join(lines)

    def _handle_decision(self, user_input: str) -> str:
        """处理决策选择"""
        if not user_input.isdigit() or int(user_input) < 1 or int(user_input) > len(self.decision_keys):
            return f"❌ 无效选择，请输入 1-{len(self.decision_keys)}。"

        choice_idx = int(user_input) - 1
        chosen_key = self.decision_keys[choice_idx]
        chosen = self.decision_options[chosen_key]

        findings, next_branch, steps = self.guidance.select_decision(choice_idx)

        if not steps:
            return "❌ 该决策分支暂无可用步骤。"

        self.current_steps = steps
        self.simulation.reset_step()
        self.current_decision_findings = findings

        lines = []
        lines.append(f"✅ **选择**：{chosen['title']}")
        lines.append(f"📋 **任务目标**：{next_branch}")
        lines.append("")

        # 显示任务指令
        task = f"按步骤完成 {chosen['title']} 的排查"
        tools = self._get_current_tools()
        lines.append(format_task_instruction(task, tools, f"完成 {next_branch}"))
        lines.append("")
        lines.append(f"💡 **第一步**：{steps[0].get('hint', '开始排查吧！')}")
        lines.append("")
        lines.append("---")
        lines.append("请输入排查命令开始操作：")

        self.state = "practice"
        self.simulation.set_level(self.guidance.level)
        return "\n".join(lines)

    # ===================== 实操处理 =====================

    def _handle_practice(self, user_input: str) -> str:
        """处理实操命令输入"""
        if not self.current_steps:
            self.state = "decision"
            return self._build_decision_prompt()

        if self.simulation.is_step_complete(self.current_steps):
            self.state = "decision"
            return self._build_decision_prompt()

        result = self.simulation.check_step(user_input, self.current_steps)
        lines = []

        if result["matched"]:
            lines.append(result["output"])

            if result.get("step_completed"):
                self.level_results["found_vulns"] += 1
                self.level_results["total_errors"] += result.get("error_count", 0)

                if self.simulation.is_step_complete(self.current_steps):
                    # 分支完成
                    lines.append("")
                    lines.append("✅ **当前分支所有步骤已完成！**")
                    lines.append("")
                    if self.current_decision_findings:
                        lines.append(f"🔍 **发现结果**：{self.current_decision_findings}")
                    lines.append("")
                    self.current_steps = []

                    npc_key = f"level{self.guidance.level}_complete"
                    npc = self.guidance.get_npc_dialogue(npc_key)
                    if npc:
                        lines.append(npc)
                        lines.append("")

                    if self.guidance.is_level_complete():
                        self.state = "level_complete"
                        lines.append(self._build_level_complete_prompt())
                    else:
                        lines.append(self._build_decision_prompt())
                else:
                    lines.append("")
                    hint = self.simulation.get_current_hint(self.current_steps)
                    lines.append(f"💡 **下一步**：{hint}")
            else:
                if result.get("message"):
                    lines.append("")
                    lines.append(f"  {result['message']}")
        else:
            lines.append(result["output"])
            if result.get("fail"):
                lines.append("")
                lines.append("⚠️ 连续错误次数过多，事件即将升级！")
                lines.append(self._fail_upgrade())

        return "\n".join(lines)

    # ===================== 等级完成处理 =====================

    def _build_level_complete_prompt(self) -> str:
        """构建等级完成提示"""
        level = self.guidance.level
        lines = []
        lines.append("")
        lines.append("=" * 56)
        lines.append(f"  ✅ 第 {['一', '二', '三'][level-1]} 级响应完成！")
        lines.append("=" * 56)
        lines.append("")

        # 生成报告
        report = self._generate_level_report(level)
        lines.append(report)
        lines.append("")

        if level < 3:
            lines.append("---")
            lines.append(f"是否进入第 {['一', '二', '三'][level]} 级响应？（输入 **y** 继续，**n** 结束）")
        else:
            lines.append("🏆 **全部通关！** 正在生成综合评估报告...")
            lines.append("")
            lines.append(self.report.generate_assesment_report(self.level_results))
            lines.append("")
            lines.append("=" * 56)
            lines.append("  实训结束。感谢参与！")
            lines.append("=" * 56)
            self.state = "ended"

        return "\n".join(lines)

    def _handle_level_complete(self, user_input: str) -> str:
        """处理等级完成后的选择"""
        level = self.guidance.level

        if level >= 3:
            self.state = "ended"
            return "实训已全部通关！感谢参与！"

        # 标记当前等级为通过
        if level == 1:
            self.level_results["level1_pass"] = True
        elif level == 2:
            self.level_results["level2_pass"] = True

        # 升级
        self.guidance.upgrade_level(failure=False)
        self.simulation.set_level(self.guidance.level)
        self.current_steps = []

        lines = []
        lines.append("")
        lines.append("=" * 56)
        lines.append(f"  进入第 {['一', '二', '三'][self.guidance.level-1]} 级响应")
        lines.append("=" * 56)
        lines.append("")

        # NPC 对话
        npc_key = f"level{self.guidance.level}_start"
        npc = self.guidance.get_npc_dialogue(npc_key)
        if npc:
            lines.append(npc)
            lines.append("")

        # 显示决策
        lines.append(self._build_decision_prompt())
        return "\n".join(lines)

    # ===================== 失败升级 =====================

    def _fail_upgrade(self) -> str:
        """处理失败升级"""
        if self.guidance.level < 3:
            msg = self.guidance.upgrade_level(failure=True)
            self.simulation.set_level(self.guidance.level)
            self.current_steps = []
            self.simulation.reset_step()
            self.state = "decision"
            return msg + "\n" + self._build_decision_prompt()
        else:
            self.state = "ended"
            return "💀 三级响应失败，实训结束。请从一级响应重新开始完整演练。"

    # ===================== 报告生成 =====================

    def _generate_level_report(self, level: int) -> str:
        """生成对应等级的报告"""
        handler = self.role["name"] if self.role else "应急值守人员"
        if level == 1:
            return self.report.generate_level1_report({"handler": handler})
        elif level == 2:
            return self.report.generate_level2_report({"handler": handler})
        elif level == 3:
            return self.report.generate_level3_report({"handler": handler})
        return ""

    # ===================== 辅助方法 =====================

    def _get_current_tools(self) -> list:
        """获取当前等级可用工具列表"""
        if not self.role:
            return []
        role_code = self.role["code"]
        if role_code == "blue_team":
            return self.role["tools"].get(f"level{self.guidance.level}", [])
        if role_code == "team_leader":
            return self.role["tools"]
        return self.role.get("tools", [])

    def _show_tools_text(self) -> str:
        """展示工具列表文本"""
        tools = self._get_current_tools()
        if not tools:
            return "暂无可用工具信息。"
        lines = ["🔧 **当前可用工具**："]
        for t in tools:
            lines.append(f"   • `{t}`")
        return "\n".join(lines)

    def _get_help(self) -> str:
        """获取帮助信息"""
        return """
📖 **帮助信息**

**基本操作**：
- 输入**排查命令**进行操作（如 `net user`、`tasklist`）
- 输入**数字**选择决策方向
- 输入「原理」「为什么」查询知识点
- 输入「status」或「状态」查看当前状态
- 输入「tools」或「工具」查看可用工具
- 输入「exit」或「退出」结束实训

**提示**：
- 每级有 3 个决策方向可选，全部完成即可通关
- 错误操作会获得引导提示，连续 3 次错误将触发事件升级
- 遇到不懂的概念随时问「原理」或「为什么」
"""


# ===================== 独立运行测试 =====================
if __name__ == "__main__":
    system = DialogueSystem()
    print(system.get_greeting())
    while True:
        user_input = input("\n> ")
        response = system.process_input(user_input)
        print(f"\n{response}")
        if system.state == "ended":
            break
"""
分级模拟实操模块 —— Simulation Module
负责模拟 Windows 命令执行、工具权限校验、命令正确性判定、输出模拟
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from 数据.scenario_data import (
    LEVEL1_SIMULATED_OUTPUTS,
    LEVEL2_SIMULATED_OUTPUTS,
    LEVEL3_SIMULATED_OUTPUTS,
    LEVEL1_DECISIONS,
    LEVEL2_DECISIONS,
    LEVEL3_DECISIONS,
    ROLES,
)
from 工具.utils import format_command_output, get_hint


class SimulationModule:
    """分级模拟实操模块：模拟 Windows 命令执行环境与工具权限管理"""

    def __init__(self):
        self.level = 1
        self.role_code = None
        self.role_config = None
        self.error_count = 0
        self.max_errors = 3
        self.current_decision_key = None
        self.current_step_index = 0

        # 输出数据映射
        self.output_map = {
            1: LEVEL1_SIMULATED_OUTPUTS,
            2: LEVEL2_SIMULATED_OUTPUTS,
            3: LEVEL3_SIMULATED_OUTPUTS,
        }

        # 决策数据映射
        self.decision_map = {
            1: LEVEL1_DECISIONS,
            2: LEVEL2_DECISIONS,
            3: LEVEL3_DECISIONS,
        }

    # ===================== 初始化 =====================

    def set_level(self, level: int):
        """设置当前等级"""
        self.level = level
        self.error_count = 0
        self.current_step_index = 0

    def set_role(self, role_code: str):
        """设置角色并加载权限"""
        self.role_code = role_code
        for key, role in ROLES.items():
            if role["code"] == role_code:
                self.role_config = role
                break

    # ===================== 工具权限校验 =====================

    def check_tool_permission(self, cmd: str) -> tuple:
        """
        检查命令在当前等级是否有权限使用
        返回 (是否允许, 错误信息)
        """
        cmd_lower = cmd.lower().strip()

        # 角色 1（运维工程师）和角色 3（应急组长）的权限处理
        if self.role_code == "ops_engineer" or self.role_code == "team_leader":
            # 一级和二级限制专业工具
            level1_tools = ["net user", "tasklist", "eventvwr", "services.msc", "netstat", "schtasks", "msconfig", "systeminfo", "ipconfig", "netsh", "wevtutil", "net localgroup", "net accounts", "secpol.msc"]
            level2_tools = ["d盾", "pchunter", "procexp", "process explorer", "autoruns", "wireshark"]
            level3_tools = ["全量", "日志溯源", "加固基线"]

            if self.level == 1:
                # 一级只能使用系统原生命令
                if any(t in cmd_lower for t in level2_tools + level3_tools):
                    return False, "❌ 当前响应级别（一级）仅限使用系统原生命令。专业工具（D盾/PCHunter 等）在二级响应中解锁。"
                return True, ""

            elif self.level == 2:
                # 二级可以使用系统命令 + 专业工具，但不能使用三级全量工具
                if any(t in cmd_lower for t in level3_tools):
                    return False, "❌ 当前响应级别（二级）尚未解锁全量应急工具包。"
                return True, ""

            elif self.level == 3:
                # 三级模拟受限环境，部分命令被病毒禁用
                if cmd_lower in ["shutdown", "restart", "format"]:
                    return False, "❌ 系统功能被病毒禁用：该命令无法执行。"
                return True, ""

        # 角色2（蓝队专员）的解锁式权限
        if self.role_code == "blue_team":
            if self.level == 1:
                allowed = ["net user", "tasklist", "eventvwr", "netstat", "schtasks", "systeminfo", "wevtutil", "net localgroup", "ipconfig", "services.msc", "msconfig"]
                if not any(cmd_lower.startswith(t) for t in allowed):
                    return False, f"❌ 一级响应权限：仅限系统原生命令。当前不可用 `{cmd.split()[0]}`。"
                return True, ""

            if self.level == 2:
                # 二级：系统命令 + 专业工具
                # 检查是否是三级专属工具
                return True, ""

            if self.level == 3:
                # 三级受限环境
                if cmd_lower in ["shutdown", "restart", "format", "diskpart"]:
                    return False, "❌ 系统功能被病毒禁用：该命令无法执行。"
                return True, ""

        return True, ""

    # ===================== 命令执行模拟 =====================

    def execute_command(self, cmd: str) -> str:
        """
        模拟执行命令，返回模拟输出
        如果命令不匹配任何已知命令，尝试给引导提示
        """
        cmd_lower = cmd.strip().lower()

        # 先检查工具权限
        allowed, err_msg = self.check_tool_permission(cmd)
        if not allowed:
            return err_msg

        # 在对应等级的输出映射中查找
        level_outputs = self.output_map.get(self.level, {})
        best_match = None
        best_score = 0

        for key, output in level_outputs.items():
            key_lower = key.lower()
            score = 0
            # 计算匹配度
            key_words = key_lower.replace("_", " ").split()
            for kw in key_words:
                if kw in cmd_lower:
                    score += 1
            if score > best_score:
                best_score = score
                best_match = (key, output)

        if best_match and best_score > 0:
            key, output = best_match
            return format_command_output(cmd, output)
        else:
            # 对不完全匹配的命令给出引导提示
            return self._get_guidance(cmd)

    def _get_guidance(self, cmd: str) -> str:
        """对不匹配的命令给出引导提示"""
        cmd_lower = cmd.strip().lower()

        # 检查是否包含危险命令
        dangerous = ["del", "rm", "format", "rd /s", "del /f"]
        for d in dangerous:
            if d in cmd_lower:
                return "⚠️ 请谨慎操作。当前阶段以排查为主，不要直接执行删除操作。"

        # 提取命令关键词
        first_word = cmd_lower.split()[0] if cmd_lower.split() else cmd_lower

        # 常见命令纠正
        suggestions = {
            "net": "试试 `net user` 查看用户列表，或者 `net localgroup administrators` 查看管理员组。",
            "task": "试试 `tasklist /svc` 查看所有进程及对应服务。",
            "sch": "试试 `schtasks` 查看计划任务列表。",
            "wevt": "试试 `wevtutil qe Security /q:\"*[System[EventID=4625]]\" /c:10 /f:text` 查看登录失败日志。",
            "ipc": "试试 `ipconfig` 查看网络配置。",
            "nets": "试试 `netsh advfirewall show allprofiles` 查看防火墙状态。",
            "d盾": "试试 `D盾扫描 wwwroot` 来扫描网站目录。",
            "pch": "试试 `PCHunter` 启动内核级检测工具。",
            "proc": "试试 `Process Explorer` 查看进程详情。",
            "auto": "试试 `Autoruns` 检查启动项。",
            "wire": "试试 `Wireshark` 抓包分析流量。",
        }

        for key, suggestion in suggestions.items():
            if first_word.startswith(key):
                return f"命令格式可能有误。{suggestion}"

        return f"命令 `{cmd}` 在当前环境下无法识别或没有返回结果。试试看其他排查方向。"

    # ===================== 步骤检查 =====================

    def check_step(self, cmd: str, steps: list) -> dict:
        """
        检查用户命令是否匹配当前步骤的预期命令
        返回 {"matched": bool, "output": str, "next_step": bool, "error_count": int}
        """
        cmd_lower = cmd.strip().lower()

        # 先检查是否有更详细的关键词匹配（针对当前步骤）
        if self.current_step_index < len(steps):
            step = steps[self.current_step_index]
            expected_cmds = step["cmd"]
            output_key = step["output"]

            # 检查是否匹配
            for expected in expected_cmds:
                if expected.lower() in cmd_lower or cmd_lower.startswith(expected.lower()):
                    # 匹配成功
                    level_outputs = self.output_map.get(self.level, {})
                    output = level_outputs.get(output_key, "")

                    if not output:
                        output = self.execute_command(cmd)

                    result = {
                        "matched": True,
                        "output": output,
                        "next_step": True,
                        "error_count": self.error_count,
                        "step_completed": True,
                    }
                    self.current_step_index += 1
                    return result

            # 如果不匹配当前步骤，检查是否匹配其他步骤
            for i, step in enumerate(steps):
                if i == self.current_step_index:
                    continue
                for expected in step["cmd"]:
                    if expected.lower() in cmd_lower or cmd_lower.startswith(expected.lower()):
                        result = {
                            "matched": True,
                            "output": self.execute_command(cmd),
                            "next_step": False,
                            "error_count": self.error_count,
                            "step_completed": False,
                            "message": f"这个命令属于后续步骤，请先完成当前步骤。当前步骤提示：{step.get('hint', '')}",
                        }
                        return result

        # 未匹配，给出当前步骤的提示
        self.error_count += 1
        hint = ""
        if self.current_step_index < len(steps):
            hint = steps[self.current_step_index].get("hint", "换个思路试试？")

        result = {
            "matched": False,
            "output": f"命令执行未返回预期结果。{hint}",
            "next_step": False,
            "error_count": self.error_count,
            "step_completed": False,
            "hint": hint,
        }

        # 检查是否达到最大错误次数
        if self.error_count >= self.max_errors:
            result["fail"] = True
            result["output"] += "\n\n⚠️ 已连续多次输入错误命令，事件即将升级！"

        return result

    def reset_step(self):
        """重置步骤索引"""
        self.current_step_index = 0
        self.error_count = 0

    def get_current_hint(self, steps: list) -> str:
        """获取当前步骤的提示"""
        if self.current_step_index < len(steps):
            return steps[self.current_step_index].get("hint", "继续排查。")
        return "当前分支所有步骤已完成。"

    def is_step_complete(self, steps: list) -> bool:
        """判断当前决策分支的所有步骤是否已完成"""
        return self.current_step_index >= len(steps)


# ===================== 独立运行测试 =====================
if __name__ == "__main__":
    sm = SimulationModule()
    sm.set_level(1)
    sm.set_role("ops_engineer")
    print("=== 分级模拟实操模块 独立测试 ===")
    print()
    # 测试命令执行
    print(sm.execute_command("net user"))
    print()
    print(sm.execute_command("tasklist"))
    print()
    # 测试权限限制
    print(sm.execute_command("D盾"))
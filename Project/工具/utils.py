"""
通用工具函数模块
提供格式化输出、状态条渲染、颜色标记等通用功能
"""


def format_status_bar(level: int, event_level: str, remain_min: int, done: int, total: int) -> str:
    """渲染顶部状态条"""
    level_map = {1: "一级", 2: "二级", 3: "三级"}
    bar = (
        "━" * 56 + "\n"
        f"【当前响应级别】{level_map.get(level, str(level))}"
        f" | 【事件等级】{event_level}"
        f" | 【剩余时间】{remain_min}分钟"
        f" | 【已完成任务】{done}/{total}\n"
        + "━" * 56
    )
    return bar


def format_npc(name: str, dialogue: str) -> str:
    """格式化 NPC 对话"""
    return f"> **{name}**：{dialogue}"


def format_decision_point(title: str, options: list) -> str:
    """格式化决策点"""
    lines = [f"【决策点】{title}"]
    for i, opt in enumerate(options, 1):
        lines.append(f"  **{i}.** {opt}")
    return "\n".join(lines)


def format_task_instruction(task: str, tools: list, goal: str) -> str:
    """格式化任务指令"""
    tool_str = "、".join(tools) if tools else "暂无"
    return (
        "📋 **当前任务**：" + task + "\n"
        "🔧 **可用工具**：" + tool_str + "\n"
        "🎯 **操作目标**：" + goal
    )


def format_command_output(cmd: str, output: str) -> str:
    """格式化命令输出，模拟终端界面"""
    return (
        f"> {cmd}\n\n"
        f"```\n{output}\n```"
    )


def format_alert(title: str, message: str) -> str:
    """格式化醒目告警"""
    return (
        "\n⚠️ **事件升级告警** ⚠️\n\n"
        f"> {message}"
    )


def format_scene(scene_text: str) -> str:
    """格式化场景描述（引用块）"""
    return f"> {scene_text}"


def format_report_section(title: str, content: dict) -> str:
    """格式化报告输出"""
    lines = [f"## {title}", ""]
    for key, value in content.items():
        lines.append(f"**{key}**：{value}")
    return "\n".join(lines)


def check_command_match(user_input: str, expected_cmds: list) -> bool:
    """检查用户输入是否匹配预期命令（宽松匹配）"""
    user_input = user_input.strip().lower()
    for cmd in expected_cmds:
        if user_input == cmd.lower():
            return True
        # 允许带参数的部分匹配
        if user_input.startswith(cmd.lower().split()[0]):
            return True
    return False


def get_hint(expected_cmds: list) -> str:
    """生成引导提示"""
    return f"💡 提示：试试 `{expected_cmds[0]}` 来查看相关信息"
"""
原理讲解模块 —— Explanation Module
负责按难度分级的知识讲解，覆盖 Windows 安全机制、攻击手法、检测方法和防御方案
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from 数据.scenario_data import EXPLANATIONS


class ExplanationModule:
    """原理讲解模块：按难度分级提供知识点讲解"""

    def __init__(self):
        self.level_labels = ["初级", "中级", "高级"]
        self.current_level = "初级"

        # 关键词触发映射
        self.trigger_keywords = {
            "初级": {
                "账号": ["账号", "用户", "账户", "隐藏账号", "SAM", "net user", "管理员组"],
                "进程": ["进程", "PID", "tasklist", "任务管理器", "线程"],
                "日志": ["日志", "event", "事件查看器", "4624", "4625", "evtx"],
                "启动项": ["启动项", "自启", "Run", "msconfig", "开机自启"],
            },
            "中级": {
                "Webshell": ["web", "webshell", "一句话木马", "eval", "后门", "上传"],
                "持久化": ["持久化", "后门", "远控", "注册表自启", "计划任务后门"],
                "远控通信": ["c2", "远控", "木马通信", "心跳包", "rat", "反向连接"],
            },
            "高级": {
                "勒索病毒": ["勒索", "ransom", "加密", "赎金", "病毒加密"],
                "SMB横向": ["smb", "横向", "445", "移动", "扩散"],
                "攻击链": ["攻击链", "kill chain", "溯源", "时间线"],
                "加固基线": ["加固", "基线", "安全策略", "补丁", "密码策略"],
            },
        }

    # ===================== 知识点检索 =====================

    def find_topic(self, user_input: str) -> tuple:
        """
        根据用户输入查找匹配的知识点
        返回 (等级, 主题, 知识点数据)
        """
        user_lower = user_input.lower()

        # 按难度等级逐级查找
        for level in self.level_labels:
            topics = self.trigger_keywords[level]
            for topic, keywords in topics.items():
                for kw in keywords:
                    if kw.lower() in user_lower:
                        explanation = EXPLANATIONS.get(level, {}).get(topic)
                        if explanation:
                            return level, topic, explanation

        return None, None, None

    # ===================== 讲解生成 =====================

    def get_explanation(self, user_input: str) -> str:
        """生成完整的知识讲解"""
        level, topic, data = self.find_topic(user_input)

        if not data:
            return self._get_fallback_message(user_input)

        self.current_level = level

        template = f"""
{'=' * 56}
📖 【{level}】{data['title']} — 原理讲解
{'=' * 56}

🔬 **原理机制**
{data['mechanism']}

⚔️ **攻击手法**
{data['attack']}

🔍 **检测方法**
{data['detect']}

🛡️ **防御方案**
{data['defense']}
{'=' * 56}
💡 提示：可以继续问"为什么"了解更多，或输入其他关键词查询相关知识点。
"""
        return template.strip()

    def get_short_explanation(self, user_input: str) -> str:
        """生成简短的知识讲解（用于快速查询）"""
        level, topic, data = self.find_topic(user_input)

        if not data:
            return "未找到相关知识点，试试换个关键词。"

        return f"📖 【{level}】{data['title']}\n{data['mechanism']}"

    def _get_fallback_message(self, user_input: str) -> str:
        """未知关键词的兜底提示"""
        return (
            "📖 未找到与「{}」精确匹配的知识点。\n\n"
            "你可以尝试以下关键词了解相关知识：\n\n"
            "**初级**：账号/用户、进程/PID、日志/事件查看器、启动项\n"
            "**中级**：Webshell、一句话木马、持久化、远控木马、C2通信\n"
            "**高级**：勒索病毒、SMB横向移动、攻击链溯源、系统加固基线\n\n"
            "直接输入关键词即可查询。"
        ).format(user_input)

    # ===================== 信息查询 =====================

    def get_available_topics(self) -> dict:
        """获取所有可讲的知识点列表"""
        return {
            "初级": list(self.trigger_keywords["初级"].keys()),
            "中级": list(self.trigger_keywords["中级"].keys()),
            "高级": list(self.trigger_keywords["高级"].keys()),
        }

    def is_explanation_request(self, user_input: str) -> bool:
        """判断用户是否在询问原理/知识"""
        triggers = ["原理", "为什么", "怎么回事", "什么是", "怎么检测", "怎么防御", "是什么", "如何检测"]
        return any(t in user_input for t in triggers)


# ===================== 独立运行测试 =====================
if __name__ == "__main__":
    em = ExplanationModule()
    print("=== 原理讲解模块 独立测试 ===")
    print()
    # 测试关键词匹配
    print(em.get_explanation("什么是隐藏账号？"))
    print()
    print(em.get_explanation("Webshell 的原理是什么？"))
    print()
    print(em.get_explanation("勒索病毒怎么防御？"))
    print()
    print(em.get_explanation("我随便问个不相关的"))
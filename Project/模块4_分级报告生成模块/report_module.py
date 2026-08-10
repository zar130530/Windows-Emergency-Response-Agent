"""
分级报告生成模块 —— Report Module
负责各级处置报告、攻击链还原报告、综合能力评估报告的生成
"""

import sys
import os
from datetime import datetime
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class ReportModule:
    """分级报告生成模块：四级报告类型生成"""

    def __init__(self):
        self.current_time = datetime.now().strftime("%Y-%m-%d %H:%M")

        # 评分权重（对应 System Prompt 要求）
        self.score_weights = {
            "vuln_find_rate": 0.30,      # 漏洞发现率 30%
            "handle_accuracy": 0.30,      # 处置正确率 30%
            "handle_speed": 0.20,         # 处置用时 20%
            "harden_completeness": 0.15,  # 加固完整性 15%
            "report_quality": 0.05,       # 报告质量 5%
        }

    # ===================== 一级报告 =====================

    def generate_level1_report(self, details: dict) -> str:
        """
        生成初级告警处置单
        details 包含：告警信息、排查过程、发现问题、处置结果、遗留风险
        """
        report = f"""
## 📋 初级告警处置单

**报告编号**：IR-{self.current_time.replace(":", "").replace(" ", "-")}-L1
**生成时间**：{self.current_time}
**响应等级**：一级响应
**事件等级**：一般安全事件（四级）

---

### 一、告警信息
- **告警来源**：安全监测系统
- **告警类型**：RDP 暴力破解告警
- **源 IP 段**：{details.get("source_ip", "185.220.101.0/24（境外）")}
- **目标服务器**：{details.get("target_servers", "政务外网 Windows 服务器 × 3 台")}
- **告警时间**：{details.get("alert_time", "2026-07-15 02:13")}

### 二、排查过程
{details.get("investigation", "1. 使用 net user 排查异常账号\n2. 使用 eventvwr 分析安全日志\n3. 使用 tasklist 排查可疑进程\n4. 使用 schtasks 检查计划任务")}

### 三、发现问题
| 序号 | 问题类型 | 具体描述 | 严重程度 |
|:---:|---------|---------|:-------:|
{details.get("findings_table", "| 1 | 隐藏账号 | 发现隐藏账号 sys_audit$ 在 Administrators 组 | 高 |\n| 2 | 弱口令爆破 | backup_op 账号被 RDP 爆破成功 | 高 |\n| 3 | 可疑计划任务 | WindowsUpdateService 计划任务指向非系统目录 | 中 |")}

### 四、处置结果
- **已处置项**：{details.get("handled", "异常账号已禁用、弱口令已修改、计划任务已删除")}
- **未处置项**：{details.get("unhandled", "需进入二级响应排查 Webshell 后门")}

### 五、遗留风险
{details.get("remaining_risks", "1. 可能存在 Webshell 后门，需进一步检测\n2. 攻击链不完整，需确认攻击者是否已获取更高权限\n3. 密码策略较弱，建议加固")}

---

**处置人**：{details.get("handler", "应急值守人员")}
**报告状态**：待确认（一级完成，建议进入二级响应）
"""
        return report.strip()

    # ===================== 二级报告 =====================

    def generate_level2_report(self, details: dict) -> str:
        """
        生成中级事件处置报告
        details 包含：事件概述、入侵检测结果、后门分析、清除措施、加固建议
        """
        report = f"""
## 📋 中级事件处置报告

**报告编号**：IR-{self.current_time.replace(":", "").replace(" ", "-")}-L2
**生成时间**：{self.current_time}
**响应等级**：二级响应
**事件等级**：较大安全事件（三级）

---

### 一、事件概述
- **事件类型**：Webshell 后门 + 远控木马植入
- **初始入侵入口**：RDP 弱口令爆破（账号：backup_op）
- **攻击者 IP**：{details.get("attacker_ip", "185.220.101.x, 103.235.46.x")}
- **受影响主机数**：{details.get("affected_hosts", "3 台")}
- **发现时间**：{details.get("discovery_time", "2026-07-15 03:12")}

### 二、入侵检测结果
{details.get("detection_results", "1. **Webshell 检测**：D盾扫描发现 wwwroot/upload/eval.php（一句话木马，密码 x）\n2. **恶意程序检测**：Process Explorer 发现 svch0st.exe 远控木马\n3. **隐藏账号检测**：发现 2 个隐藏账号（sys_audit$、backup_op）\n4. **计划任务检测**：发现 WindowsUpdateService 恶意计划任务")}

### 三、后门分析
{details.get("malware_analysis", "**Webshell 分析**：\n- 类型：PHP 一句话木马\n- 连接方式：POST 请求传递 eval 参数\n- 上传入口：头像上传功能未校验文件类型\n\n**远控木马分析**：\n- 文件名：svch0st.exe（字母 o 替换为数字 0）\n- 持久化方式：注册表 Run 键 + 计划任务\n- C2 地址：103.235.46.x:4444（境外）\n- 通信协议：TCP，XOR 加密")}

### 四、清除措施
{details.get("cleanup", "1. ✅ 删除 Webshell 文件 eval.php\n2. ✅ 清除远控木马 svch0st.exe 进程及文件\n3. ✅ 删除隐藏账号 sys_audit$\n4. ✅ 禁用弱口令账号 backup_op\n5. ✅ 删除恶意计划任务及注册表项\n6. ✅ 修改所有相关账号密码")}

### 五、加固建议
{details.get("harden_suggestions", "1. 配置密码策略（长度≥8、复杂度要求、定期更新）\n2. 启用帐户锁定策略（5 次失败锁定 30 分钟）\n3. 部署 WAF 防护 Web 应用\n4. 上传目录禁止执行权限\n5. 限制 RDP 仅允许堡垒机访问\n6. 部署终端安全防护软件")}

---

**处置人**：{details.get("handler", "应急值守人员")}
**报告状态**：已完成（建议进入三级响应排查勒索病毒风险）
"""
        return report.strip()

    # ===================== 三级报告 =====================

    def generate_level3_report(self, details: dict) -> str:
        """
        生成重大事件复盘报告
        details 包含：事件时间线、攻击链还原、影响范围评估、处置过程、经验总结、整改方案
        """
        report = f"""
## 📋 重大事件复盘报告

**报告编号**：IR-{self.current_time.replace(":", "").replace(" ", "-")}-L3
**生成时间**：{self.current_time}
**响应等级**：三级响应
**事件等级**：重大安全事件（二级）

---

### 一、事件概述
- **事件类型**：勒索病毒爆发事件
- **病毒类型**：{details.get("ransomware_type", "Sodinokibi 变种 / 文件加密型勒索病毒")}
- **初始入侵入口**：RDP 弱口令爆破 → Webshell → 远控木马 → 勒索投放
- **攻击者 IP**：{details.get("attacker_ip", "185.220.101.0/24, 103.235.46.x")}
- **感染范围**：{details.get("infection_scope", "5 台服务器被感染，核心业务区未受影响")}
- **数据损失**：{details.get("data_loss", "部分非核心业务数据被加密，有离线备份可恢复")}

### 二、事件时间线
```
{details.get("timeline", "① 2026-07-15 02:13  RDP 爆破开始\n② 2026-07-15 02:36  RDP 登录成功\n③ 2026-07-15 02:38  创建隐藏账号\n④ 2026-07-15 03:12  上传 Webshell\n⑤ 2026-07-15 03:15  植入远控木马\n⑥ 2026-07-16 01:30  投放勒索病毒\n⑦ 2026-07-16 01:32  开始 SMB 横向扩散\n⑧ 2026-07-16 01:45  发现告警，启动三级响应")}
```

### 三、攻击链还原
{details.get("attack_chain", "**完整攻击链**：\n  侦察（扫描 3389 端口）→ 武器化（字典准备）→ 交付（RDP 爆破）\n  → 利用（弱口令登录）→ 安装（创建后门/上传 Webshell）\n  → 指挥与控制（C2 通信）→ 目标达成（投放勒索病毒）\n\n**关键漏洞**：\n  1. RDP 暴露在互联网，无 VPN 保护\n  2. 密码策略薄弱，存在弱口令\n  3. 未配置帐户锁定策略\n  4. 缺少网络分段，SMB 横向扩散未受限制")}

### 四、影响范围评估
{details.get("impact_assessment", "| 资产类型 | 受影响 | 损失等级 |\n|---------|:------:|:-------:|\n| 政务外网服务器 | 5/12 台 | 高 |\n| 核心业务数据库 | 0/3 台 | 无 |\n| 终端办公设备 | 0/50 台 | 无 |\n| 备份系统 | 未受影响 | 无 |")}

### 五、处置过程
{details.get("response_process", "1. 立即断开受感染服务器网络，阻断横向扩散\n2. 隔离同网段可疑主机，保护核心业务区\n3. 终止勒索病毒进程 ransom.exe\n4. 删除远控木马和 Webshell 后门\n5. 清理隐藏账号和恶意计划任务\n6. 启用防火墙，配置端口封禁规则\n7. 从离线备份恢复被加密数据")}

### 六、经验总结
{details.get("lessons", "**做得好的**：\n- 及时发现并隔离，将感染范围控制在最小\n- 完整记录了攻击时间线，便于溯源\n- 有离线备份，数据可恢复\n\n**做得不足的**：\n- 一级响应时未发现隐藏计划任务，导致后门残留\n- 日常安全基线配置不达标\n- 缺乏网络隔离机制")}

### 七、整改方案
{details.get("improvement", "**短期（1 周内）**：\n- 所有服务器修改密码，启用密码策略\n- 配置帐户锁定策略\n- 关闭不必要的端口和服务\n\n**中期（1 个月内）**：\n- 部署 RDP 堡垒机，禁止直接远程登录\n- 实施网络分段，隔离关键业务区域\n- 部署终端安全检测与响应（EDR）系统\n\n**长期（3 个月内）**：\n- 建立安全基线配置标准\n- 定期渗透测试和应急演练\n- 完善备份策略，确保 3-2-1 备份原则")}

---

**处置人**：{details.get("handler", "应急值守人员")}
**报告状态**：已完成
"""
        return report.strip()

    # ===================== 综合评估报告 =====================

    def generate_assesment_report(self, level_results: dict) -> str:
        """
        生成应急响应能力评估报告
        level_results 包含各级别的用时、准确率、知识点掌握度等
        """
        # 计算综合评分
        scores = self._calculate_scores(level_results)
        total_score = sum(scores[k] * self.score_weights[k] for k in self.score_weights)
        total_score = round(total_score, 1)

        # 等级评定
        grade = self._get_grade(total_score)
        level_time = level_results.get("level_time", {})
        level_accuracy = level_results.get("level_accuracy", {})

        report = f"""
## 📋 应急响应能力评估报告

**报告编号**：IR-{self.current_time.replace(":", "").replace(" ", "-")}-FINAL
**生成时间**：{self.current_time}
**实训完成状态**：全部三级通关

---

### 一、综合评分

**总评分：{total_score}/100 分 · 等级：{grade}**

| 评分维度 | 权重 | 得分 | 加权得分 |
|---------|:---:|:---:|:--------:|
| 漏洞发现率 | 30% | {scores.get('vuln_find_rate', 0)} | {round(scores.get('vuln_find_rate', 0) * 0.3, 1)} |
| 处置正确率 | 30% | {scores.get('handle_accuracy', 0)} | {round(scores.get('handle_accuracy', 0) * 0.3, 1)} |
| 处置用时 | 20% | {scores.get('handle_speed', 0)} | {round(scores.get('handle_speed', 0) * 0.2, 1)} |
| 加固完整性 | 15% | {scores.get('harden_completeness', 0)} | {round(scores.get('harden_completeness', 0) * 0.15, 1)} |
| 报告质量 | 5% | {scores.get('report_quality', 0)} | {round(scores.get('report_quality', 0) * 0.05, 1)} |

### 二、各级别完成情况

| 级别 | 用时 | 操作准确率 | 状态 |
|:---:|:---:|:---------:|:----:|
| 一级响应 | {level_time.get('level1', 'N/A')} | {level_accuracy.get('level1', 'N/A')} | {'✅' if level_results.get('level1_pass') else '❌'} |
| 二级响应 | {level_time.get('level2', 'N/A')} | {level_accuracy.get('level2', 'N/A')} | {'✅' if level_results.get('level2_pass') else '❌'} |
| 三级响应 | {level_time.get('level3', 'N/A')} | {level_accuracy.get('level3', 'N/A')} | {'✅' if level_results.get('level3_pass') else '❌'} |

### 三、知识点掌握度评估

{level_results.get("knowledge_assessment", "**账号排查**：掌握账号查看、管理员组检查、隐藏账号识别\n**日志分析**：掌握事件查看器使用、4624/4625 筛选、登录时间线还原\n**进程排查**：掌握 tasklist、Process Explorer 使用\n**Webshell 检测**：掌握 D盾扫描、一句话木马识别\n**恶意程序分析**：掌握远控木马检测、注册表启动项排查\n**勒索病毒处置**：掌握隔离、溯源、加固全流程")}

### 四、能力提升建议

{level_results.get("improvement_suggestions", "1. **加强日志分析能力**：深入学习 wevtutil 高级筛选和 PowerShell 日志查询\n2. **补充工具链训练**：持续练习 PCHunter 内核级检测、Wireshark 流量分析\n3. **强化加固意识**：掌握安全基线配置标准，将防御前置\n4. **提升应急决策能力**：多参与红蓝对抗演练，培养事件定级和方案制定能力")}

---

**评估人**：应急响应等级智能体系统
**评估日期**：{self.current_time}
"""
        return report.strip()

    # ===================== 评分计算 =====================

    def _calculate_scores(self, level_results: dict) -> dict:
        """
        计算各维度评分（0-100）
        基于 level_results 中的数据进行计算
        """
        scores = {
            "vuln_find_rate": self._calc_vuln_find_rate(level_results),
            "handle_accuracy": self._calc_handle_accuracy(level_results),
            "handle_speed": self._calc_handle_speed(level_results),
            "harden_completeness": self._calc_harden_completeness(level_results),
            "report_quality": 85,  # 默认值，可根据实际情况调整
        }
        return scores

    def _calc_vuln_find_rate(self, results: dict) -> float:
        """计算漏洞发现率"""
        # 实现漏洞发现率计算逻辑
        if results.get("total_vulns") and results.get("found_vulns"):
            return min(100, (results["found_vulns"] / results["total_vulns"]) * 100)
        return 80  # 默认值

    def _calc_handle_accuracy(self, results: dict) -> float:
        """计算处置正确率"""
        # 基于错误次数和操作准确率
        errors = results.get("total_errors", 0)
        if errors <= 3:
            return 90 - errors * 5
        return max(60, 90 - errors * 5)

    def _calc_handle_speed(self, results: dict) -> float:
        """计算处置用时得分"""
        time_used = results.get("time_used_minutes", {})
        # 基于各级别用时
        scores = []
        for level in [1, 2, 3]:
            used = time_used.get(f"level{level}", 0)
            limit = {1: 60, 2: 45, 3: 30}.get(level, 30)
            if used > 0:
                ratio = used / limit
                if ratio <= 0.5:
                    scores.append(100)
                elif ratio <= 0.75:
                    scores.append(85)
                elif ratio <= 1.0:
                    scores.append(70)
                else:
                    scores.append(50)
        if scores:
            return sum(scores) / len(scores)
        return 80

    def _calc_harden_completeness(self, results: dict) -> float:
        """计算加固完整性"""
        harden_counts = results.get("harden_items", {})
        done = harden_counts.get("done", 0)
        total = harden_counts.get("total", 10)
        if total > 0:
            return min(100, (done / total) * 100)
        return 70

    def _get_grade(self, score: float) -> str:
        """根据分数评定等级"""
        if score >= 90:
            return "A（优秀）"
        elif score >= 80:
            return "B（良好）"
        elif score >= 70:
            return "C（合格）"
        elif score >= 60:
            return "D（待提升）"
        else:
            return "E（需重训）"


# ===================== 独立运行测试 =====================
if __name__ == "__main__":
    rm = ReportModule()
    print("=== 分级报告生成模块 独立测试 ===")
    print()
    # 一级报告
    print(rm.generate_level1_report({
        "handler": "测试学员",
        "source_ip": "185.220.101.0/24",
        "target_servers": "政务外网 Windows 服务器 × 2 台",
    }))
    print()
    # 综合评估报告
    print(rm.generate_assesment_report({
        "level1_pass": True,
        "level2_pass": True,
        "level3_pass": True,
        "level_time": {"level1": "35分钟", "level2": "28分钟", "level3": "20分钟"},
        "level_accuracy": {"level1": "85%", "level2": "90%", "level3": "88%"},
    }))
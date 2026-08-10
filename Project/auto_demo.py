#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Windows 应急响应等级智能体 · 自动演示脚本
自动完成全流程：三级响应 + 全部决策分支 + 通关报告
"""

import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import DialogueSystem


def show(title, text):
    """格式化输出一个步骤"""
    print()
    print("=" * 60)
    print(f"  {title}")
    print("=" * 60)
    print()
    print(text)
    print()


# 初始化系统
ds = DialogueSystem()

# ===================== 第 1 步：开场 =====================
show("第 1 步：开场故事 —— 应急指挥室场景", ds.get_greeting())

# ===================== 第 2 步：角色选择 =====================
resp = ds.process_input("1")
show("第 2 步：角色选择 —— 政务中心安全运维工程师", resp)

# ===================== 一级响应 =====================
show("===== 一级响应 · 一般安全事件（四级） =====", "")

# --- 决策 1：先排查账号异常 ---
resp = ds.process_input("1")
show("【决策 1】先排查账号异常", resp)

resp = ds.process_input("net user")
show(">> net user", resp)

resp = ds.process_input("net localgroup administrators")
show(">> net localgroup administrators", resp)

resp = ds.process_input("net user sys_audit$")
show(">> net user sys_audit$", resp)

# --- 决策 2：先分析系统日志 ---
resp = ds.process_input("1")
show("【决策 2】先分析系统日志", resp)

resp = ds.process_input("eventvwr")
show(">> eventvwr（打开事件查看器）", resp)

resp = ds.process_input("wevtutil qe Security /q:\"*[System[EventID=4625]]\" /c:10 /f:text")
show(">> 筛选事件 ID 4625（登录失败）", resp)

resp = ds.process_input("wevtutil qe Security /q:\"*[System[EventID=4624]]\" /c:20 /f:text")
show(">> 筛选事件 ID 4624（登录成功）", resp)

# --- 决策 3：先检查进程与启动项 ---
resp = ds.process_input("1")
show("【决策 3】先检查进程与启动项", resp)

resp = ds.process_input("tasklist /svc")
show(">> tasklist /svc", resp)

resp = ds.process_input("schtasks")
show(">> schtasks（检查计划任务）", resp)

resp = ds.process_input("services.msc")
show(">> services.msc（检查服务）", resp)

# ===================== 一级完成 → 进入二级 =====================
show("===== 一级完成 → 进入二级响应 =====", "")

resp = ds.process_input("y")
show("一级通关，进入二级响应", resp)

# ===================== 二级响应 =====================
show("===== 二级响应 · 较大安全事件（三级） =====", "")

# --- 决策 1：先检测 Webshell ---
resp = ds.process_input("1")
show("【决策 1】先检测 Webshell", resp)

resp = ds.process_input("D盾")
show(">> D盾", resp)

resp = ds.process_input("D盾 wwwroot")
show(">> D盾扫描 wwwroot 目录", resp)

# --- 决策 2：先分析恶意程序 ---
resp = ds.process_input("1")
show("【决策 2】先分析恶意程序", resp)

resp = ds.process_input("Process Explorer")
show(">> Process Explorer", resp)

resp = ds.process_input("Autoruns")
show(">> Autoruns（检查启动项）", resp)

# --- 决策 3：先用应急工具全量扫描 ---
resp = ds.process_input("1")
show("【决策 3】全量工具扫描", resp)

resp = ds.process_input("PCHunter")
show(">> PCHunter（内核级检测）", resp)

resp = ds.process_input("D盾扫描")
show(">> D盾全量扫描", resp)

resp = ds.process_input("Autoruns")
show(">> Autoruns（启动项检查）", resp)

resp = ds.process_input("Wireshark")
show(">> Wireshark（流量分析）", resp)

# ===================== 二级完成 → 进入三级 =====================
resp = ds.process_input("y")
show("===== 二级完成 → 进入三级响应 =====", resp)

# ===================== 三级响应 =====================
show("===== 三级响应 · 重大安全事件（勒索病毒） =====", "")

# --- 决策 1：先断网阻断扩散 ---
resp = ds.process_input("1")
show("【决策 1】先断网阻断扩散", resp)

resp = ds.process_input("ipconfig")
show(">> ipconfig", resp)

resp = ds.process_input("netstat -n")
show(">> netstat -n", resp)

resp = ds.process_input("netsh advfirewall set allprofiles state on")
show(">> netsh advfirewall（启用防火墙）", resp)

# --- 决策 2：先溯源攻击链路 ---
resp = ds.process_input("1")
show("【决策 2】先溯源攻击链路", resp)

resp = ds.process_input("wevtutil qe Security")
show(">> wevtutil（查看安全日志）", resp)

resp = ds.process_input("tasklist /svc")
show(">> tasklist /svc（查看勒索进程）", resp)

# --- 决策 3：先做系统加固恢复 ---
resp = ds.process_input("1")
show("【决策 3】先做系统加固恢复", resp)

resp = ds.process_input("net accounts")
show(">> net accounts（查看账号策略）", resp)

resp = ds.process_input("secpol.msc")
show(">> secpol.msc（本地安全策略）", resp)

resp = ds.process_input("netsh advfirewall firewall")
show(">> netsh advfirewall firewall（配置规则）", resp)

# ===================== 三级完成 → 最终报告 =====================
resp = ds.process_input("y")
show("🏆 全部通关！综合评估报告", resp)

print()
print("=" * 60)
print("          🎉 全流程自动演示完成！")
print("=" * 60)
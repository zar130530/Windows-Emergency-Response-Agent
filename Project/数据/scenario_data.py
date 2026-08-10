"""
场景数据模块
存储所有场景数据、NPC对话、模拟命令输出、角色配置等静态数据
"""

# ===================== 角色配置 =====================

ROLES = {
    "1": {
        "name": "政务中心安全运维工程师",
        "code": "ops_engineer",
        "tools": ["net user", "tasklist", "eventvwr", "services.msc", "netstat", "schtasks", "msconfig"],
        "view": "日常运维视角，侧重基础排查与账号清理",
        "suitable": "初学者，从运维侧入门",
    },
    "2": {
        "name": "蓝队应急响应专员",
        "code": "blue_team",
        "tools": {
            "level1": ["net user", "tasklist", "eventvwr", "netstat", "schtasks", "systeminfo"],
            "level2": ["D盾", "PCHunter", "Process Explorer", "Autoruns", "Wireshark"],
            "level3": ["全量应急工具包", "日志溯源平台", "加固基线工具"],
        },
        "view": "专业应急视角，侧重入侵检测与后门清除",
        "suitable": "有基础，系统学习应急响应流程",
    },
    "3": {
        "name": "应急响应组长",
        "code": "team_leader",
        "tools": ["全级别工具预览权限", "态势感知面板", "报告生成系统"],
        "view": "指挥决策视角，侧重等级研判与方案制定",
        "suitable": "进阶学员，培养应急指挥能力",
    },
}

# ===================== 场景数据 =====================

SCENE_OPENING = """**【某市政务服务中心 · 安全应急指挥室 · 上午 08:00】**

安全监测系统突然触发告警：政务外网多台 Windows 服务器出现异地 IP 暴力破解登录记录，部分服务器已出现登录成功日志。

技术总监快步走来："刚接到通知，监测平台扫到一批 RDP 爆破记录，来源 IP 都在境外。你是今天的应急值守，先按一般安全事件处置，查清楚到底有没有被打进来。"

事件等级：**一般安全事件（四级）** · 响应级别：**一级响应** · 限时：**60 分钟**

墙上的电子钟开始倒计时。指挥室大屏幕上，告警红点还在不断闪烁。"""

# ===================== 一级响应数据 =====================

LEVEL1_DECISIONS = {
    "1": {
        "title": "先排查账号异常",
        "steps": [
            {"cmd": ["net user"], "output": "net_user_output.txt", "hint": "试试 `net user` 查看所有账号"},
            {"cmd": ["net localgroup administrators"], "output": "net_localgroup_output.txt", "hint": "看看管理员组里有没有陌生账号"},
            {"cmd": ["net user sys_audit$"], "output": "net_user_sysaudit_output.txt", "hint": "试试 `net user sys_audit$` 查看隐藏账号详情"},
        ],
        "findings": "定位到爆破成功的弱口令账号 `backup_op`，已被加入管理员组，攻击者还创建了一个名为 `sys_audit$` 的隐藏账号",
        "next_branch": "日志分析",
    },
    "2": {
        "title": "先分析系统日志",
        "steps": [
            {"cmd": ["eventvwr", "eventvwr.msc"], "output": "eventvwr_output.txt", "hint": "打开事件查看器，查看 Windows 安全日志"},
            {"cmd": ["wevtutil qe Security /q:\"*[System[EventID=4625]]\" /c:10 /f:text"], "output": "event_4625_output.txt", "hint": "筛选事件 ID 4625（登录失败）查看爆破记录"},
            {"cmd": ["wevtutil qe Security /q:\"*[System[EventID=4624]]\" /c:20 /f:text"], "output": "event_4624_output.txt", "hint": "筛选事件 ID 4624（登录成功）查看成功登录记录"},
        ],
        "findings": "从安全日志还原完整爆破时间线，攻击者连续爆破 23 分钟后成功登录，登录后创建了隐藏账号并添加了计划任务",
        "next_branch": "进程与启动项排查",
    },
    "3": {
        "title": "先检查进程与启动项",
        "steps": [
            {"cmd": ["tasklist", "tasklist /svc"], "output": "tasklist_output.txt", "hint": "试试 `tasklist /svc` 查看所有进程及服务"},
            {"cmd": ["schtasks"], "output": "schtasks_output.txt", "hint": "试试 `schtasks` 查看计划任务"},
            {"cmd": ["services.msc"], "output": "services_msc_output.txt", "hint": "试试 `services.msc` 查看服务列表"},
        ],
        "findings": "发现一个名为 `WindowsUpdateService` 的可疑计划任务，每天凌晨 3 点执行，溯源到攻击者留下的持久化后门入口",
        "next_branch": "账号清理",
    },
}

LEVEL1_SIMULATED_OUTPUTS = {
    "net_user_output": """\\\\.\\ 上的用户帐户

Administrator            backup_op                DefaultAccount
Guest                    sys_audit$               WDAGUtilityAccount
命令已完成，但存在本地用户无法枚举的帐户。""",

    "net_localgroup_output": """\\\\.\\Administrators 组成员

Administrator
backup_op
sys_audit$
命令已完成。""",

    "net_user_sysaudit_output": """用户名                 sys_audit$
全名                   System Audit Account
帐户启用               Yes
帐户到期               从不

本地组成员             *Administrators
全局组成员             *None
--- 注意：该账号为隐藏账号，$ 结尾表示隐藏，net user 默认不显示""",

    "tasklist_output": """映像名称                       PID 会话名
System                           4   Services
svchost.exe                     456   Services
svchost.exe                     712   Services
svchost.exe                     896   Services
explorer.exe                   1232   Console
cmd.exe                        1456   Console
powershell.exe                 1588   Console
WindowsUpdate.exe              1724   Services    ← 可疑进程，非微软官方路径
--- 发现 C:\\Windows\\Temp\\WindowsUpdate.exe 可疑进程""",

    "schtasks_output": """文件夹           任务名          下次运行时间      状态
\\Microsoft\\Windows\\Update  WindowsUpdateService  每天 03:00      就绪
--- 注意：该计划任务路径为 C:\\Windows\\Temp\\update.ps1，非微软官方路径，十分可疑""",

    "services_msc_output": """服务名称             显示名称          状态    启动类型
WUpdateService       Windows Update Service  运行中    自动
--- 该服务描述为空，可执行文件路径指向 C:\\Windows\\Temp\\svchost.exe，非系统目录，高度可疑""",

    "event_4625_output": """事件 ID 4625（登录失败）- 最近 10 条：
时间：2026-07-15 02:13:22  源IP：185.220.101.x  账号：administrator
时间：2026-07-15 02:13:35  源IP：185.220.101.x  账号：admin
时间：2026-07-15 02:13:48  源IP：185.220.101.x  账号：backup_op
...（共 187 条爆破记录，持续 23 分钟）
爆破源 IP 段：185.220.101.0/24（境外）""",

    "event_4624_output": """事件 ID 4624（登录成功）- 异常记录：
时间：2026-07-15 02:36:15  源IP：185.220.101.x  账号：backup_op  登录类型：10（远程交互）
时间：2026-07-15 02:38:42  源IP：185.220.101.x  账号：backup_op  登录类型：10（远程交互）
--- 爆破成功！攻击者使用 backup_op 弱口令登录成功""",
}

# ===================== 二级响应数据 =====================

LEVEL2_DECISIONS = {
    "1": {
        "title": "先检测 Webshell",
        "steps": [
            {"cmd": ["D盾", "d盾", "d盾扫描"], "output": "d盾_output", "hint": "试试用 D 盾扫描网站目录"},
            {"cmd": ["D盾 wwwroot", "d盾扫描 wwwroot"], "output": "d盾_webshell_output", "hint": "指定扫描目标目录 wwwroot"},
        ],
        "findings": "在 `wwwroot/upload` 目录下扫描出一句话 `eval.php` Webshell，连接密码为 `x`，溯源到头像上传漏洞为入侵入口",
        "next_branch": "恶意程序分析",
    },
    "2": {
        "title": "先分析恶意程序",
        "steps": [
            {"cmd": ["procexp", "Process Explorer"], "output": "procexp_output", "hint": "使用 Process Explorer 查看可疑进程"},
            {"cmd": ["autoruns"], "output": "autoruns_output", "hint": "使用 Autoruns 检查注册表启动项"},
        ],
        "findings": "定位到远控木马 `svch0st.exe`（注意是数字 0 不是字母 o），通过注册表 Run 键实现开机自启，C2 地址为境外 IP，攻击者已实现长期权限维持",
        "next_branch": "流量溯源",
    },
    "3": {
        "title": "先用应急工具全量扫描",
        "steps": [
            {"cmd": ["PCHunter", "pchunter"], "output": "pchunter_output", "hint": "先用 PCHunter 查看内核级隐藏进程"},
            {"cmd": ["D盾扫描", "d盾扫描"], "output": "d盾全量_output", "hint": "再用 D 盾扫描检测 Webshell"},
            {"cmd": ["autoruns"], "output": "autoruns_output", "hint": "然后用 Autoruns 检查所有启动项"},
            {"cmd": ["wireshark"], "output": "wireshark_output", "hint": "最后用 Wireshark 抓包分析流量"},
        ],
        "findings": "使用工具链完成全量检测，定位 1 个 Webshell + 1 个远控木马 + 2 个隐藏账号 + 1 个计划任务，全部后门已清除",
        "next_branch": "直接生成报告",
    },
}

LEVEL2_SIMULATED_OUTPUTS = {
    "d盾_webshell_output": """D盾 WebShell 扫描结果：
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[高危] wwwroot/upload/eval.php
    类型：一句话木马（PHP）
    特征：eval($_POST['x'])
    连接密码：x
    文件大小：1.2KB
    创建时间：2026-07-15 03:12:44
    修改时间：2026-07-15 03:12:44
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
已扫描文件总数：12,847
发现可疑文件：1
发现恶意文件：1""",

    "procexp_output": """Process Explorer - 可疑进程分析：
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
进程：svch0st.exe  PID: 3842
路径：C:\\Windows\\System32\\svch0st.exe  ← 注意：数字0，非字母o
父进程：services.exe
创建时间：2026-07-15 03:15:22
TCP连接：192.168.1.101:4972 → 103.235.46.x:4444（ESTABLISHED）
数字签名：无
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
行为特征：
- 伪装成 svchost.exe（字母 o 替换为数字 0）
- 外连境外 IP 4444 端口
- 无数字签名
- 非系统正常路径""",

    "autoruns_output": """Autoruns - 启动项扫描结果：
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[可疑] HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Run
  名称：WindowsUpdateService
  路径：C:\\Windows\\Temp\\svch0st.exe
  签名：无
  描述：无

[可疑] 计划任务
  名称：WindowsUpdateService
  触发：每天 03:00
  操作：C:\\Windows\\Temp\\update.ps1

[可疑] 服务
  名称：WUpdateService
  路径：C:\\Windows\\Temp\\svch0st.exe
  启动：自动
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
共发现 3 个可疑启动项""",

    "pchunter_output": """PCHunter - 内核级检测结果：
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[隐藏进程] svch0st.exe  PID: 3842
  → 使用内核回调隐藏，普通 tasklist 可能无法发现

[隐藏注册表项] HKLM\\...\\Run\\WindowsUpdateService
  → 注册表回调隐藏

[网络连接] 103.235.46.x:4444
  → 连接状态：ESTABLISHED
  → 关联进程：svch0st.exe (PID: 3842)

[可疑驱动] 未发现可疑内核驱动
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━""",

    "d盾全量_output": """D盾 WebShell 扫描结果：
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[高危] wwwroot/upload/eval.php（一句话木马）
[高危] wwwroot/inc/config.php.bak（意外备份，含数据库明文密码）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━""",

    "wireshark_output": """Wireshark 流量分析结果：
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
通信对端：103.235.46.x:4444（境外）
协议：TCP
数据包特征：
- 心跳包：每 60 秒发送，长度 52 字节
- 加密通信：Payload 使用 XOR 加密
- 命令控制：包含远程 shell 指令
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━""",
}

# ===================== 三级响应数据 =====================

LEVEL3_DECISIONS = {
    "1": {
        "title": "先断网阻断扩散",
        "steps": [
            {"cmd": ["ipconfig"], "output": "ipconfig_output", "hint": "先查看当前服务器网络配置"},
            {"cmd": ["netstat -n"], "output": "netstat_ransom_output", "hint": "用 `netstat -n` 查看当前网络连接，确认横向扩散范围"},
            {"cmd": ["netsh advfirewall set allprofiles state on"], "output": "firewall_on_output", "hint": "启用防火墙，阻断进一步扩散"},
        ],
        "findings": "及时隔离 5 台受感染服务器，阻止了勒索病毒通过 SMB 横向扩散至业务核心区。通过 4625 登录日志溯源到 RDP 弱口令为初始入侵入口",
        "next_branch": "溯源分析",
    },
    "2": {
        "title": "先溯源攻击链路",
        "steps": [
            {"cmd": ["wevtutil qe Security"], "output": "ransom_evtx_output", "hint": "查看安全日志，追溯攻击链起点"},
            {"cmd": ["tasklist /svc"], "output": "ransom_tasklist_output", "hint": "查看勒索病毒进程"},
        ],
        "findings": "还原完整攻击链：RDP 弱口令爆破 → 上传 Webshell → 植入远控木马 → 投放勒索病毒 → 横向扩散。共定位 7 台失陷主机",
        "next_branch": "病毒清除与数据恢复",
    },
    "3": {
        "title": "先做系统加固恢复",
        "steps": [
            {"cmd": ["net accounts"], "output": "net_accounts_output", "hint": "查看当前账号策略"},
            {"cmd": ["secpol.msc"], "output": "secpol_output", "hint": "打开本地安全策略，配置密码策略"},
            {"cmd": ["netsh advfirewall firewall"], "output": "firewall_rule_output", "hint": "配置防火墙规则，限制端口"},
        ],
        "findings": "完成系统基线加固与补丁修复，制定数据恢复方案，未感染主机全部完成前置加固，杜绝二次感染",
        "next_branch": "生成复盘报告",
    },
}

LEVEL3_SIMULATED_OUTPUTS = {
    "ipconfig_output": """Windows IP 配置

以太网适配器 以太网:
   连接特定的 DNS 后缀 . . . . . . . : local
   IPv4 地址 . . . . . . . . . . . . : 192.168.1.101
   子网掩码 . . . . . . . . . . . . . : 255.255.255.0
   默认网关 . . . . . . . . . . . . . : 192.168.1.1
    （系统功能受限：部分网络命令响应缓慢）""",

    "netstat_ransom_output": """活动连接

  协议  本地地址          外部地址        状态
  TCP   192.168.1.101:445  192.168.1.105:49152  ESTABLISHED  ← SMB 横向扩散！
  TCP   192.168.1.101:445  192.168.1.107:49153  ESTABLISHED  ← SMB 横向扩散！
  TCP   192.168.1.101:4972 103.235.46.x:4444     ESTABLISHED  ← C2 通信
  TCP   192.168.1.101:3389 185.220.101.x:58912   TIME_WAIT    ← 爆破来源
--- 警告：发现 SMB 横向扩散连接，攻击者正在向同网段主机扩散勒索病毒""",

    "firewall_on_output": """重要：防火墙已成功启用，但部分规则被勒索病毒修改。
以下端口例外规则被恶意添加：
  - TCP 445（SMB）  → 已禁用
  - TCP 3389（RDP） → 已禁用
  - TCP 4444（C2）  → 已禁用
--- 已阻断横向扩散，当前感染范围已控制""",

    "ransom_evtx_output": """安全日志 - 攻击链回溯：
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
① 2026-07-15 02:13  RDP 爆破开始（4625 × 187 次）
② 2026-07-15 02:36  RDP 登录成功（4624）- backup_op
③ 2026-07-15 02:38  创建隐藏账号 sys_audit$（4720）
④ 2026-07-15 02:40  添加管理员组（4732）
⑤ 2026-07-15 03:12  上传 Webshell（eval.php）
⑥ 2026-07-15 03:15  植入远控木马 svch0st.exe
⑦ 2026-07-16 01:30  投放勒索病毒
⑧ 2026-07-16 01:32  开始 SMB 横向扩散
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━""",

    "ransom_tasklist_output": """映像名称                       PID 会话名
System                           4   Services
svchost.exe                     456   Services
svch0st.exe                    3842   Services    ← 远控木马
ransom.exe                     4012   Services    ← 勒索病毒进程！
explorer.exe                   1232   Console
--- 注意：ransom.exe 正在加密文件，请尽快终止该进程""",

    "net_accounts_output": """\\\\.\\ 的用户帐户策略

强制用户登录限制                 ？？？
帐户锁定阈值                     ？？？  ← 未设置！
帐户锁定时间                     ？？？  ← 未设置！
--- 系统未配置账户锁定策略，容易被暴力破解攻击""",

    "secpol_output": """本地安全策略 - 当前状态：
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
密码策略：
  密码必须符合复杂性要求：已禁用 ← 风险！
  密码长度最小值：0 个字符 ← 风险！
  密码最长使用期限：0 天 ← 风险！

帐户锁定策略：
  帐户锁定阈值：0 次无效登录 ← 风险！
  帐户锁定时间：不适用

建议配置：
  密码复杂性：启用
  密码长度最小值：8 个字符
  密码最长使用期限：90 天
  帐户锁定阈值：5 次无效登录
  帐户锁定时间：30 分钟
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━""",

    "firewall_rule_output": """防火墙规则配置：
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
当前规则：
  ✅ 入站 - 阻止所有端口 445（SMB）
  ✅ 入站 - 阻止所有端口 3389（RDP，仅允许 VPN 段）
  ✅ 入站 - 阻止所有端口 4444 及以上高危端口
  ✅ 出站 - 阻止连接至境外高危 IP 段
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
建议补充规则：
  - 限制管理端口仅允许运维堡垒机访问
  - 开启日志记录，审计防火墙丢弃事件""",
}

# ===================== NPC 对话数据 =====================

NPC_DIALOGUES = {
    "level1_start": "技术总监李工：小X，刚接到通报，监测平台扫到一批 RDP 爆破记录，来源 IP 都在境外。你先按一般安全事件处置，查清楚到底有没有被打进来。",
    "level1_account_done": "运维小王：我刚查了安全日志，确实看到有爆破成功的记录，你那边账号排查得怎么样了？",
    "level1_log_done": "技术总监李工：日志分析有结果了吗？爆破源 IP 定位到了没有？",
    "level1_process_done": "运维小王：服务器我帮你看了进程列表，有几个可疑的进程，你那边确认一下。",
    "level1_complete": "技术总监李工：干得不错！一级排查基本到位了，整理一下处置单，准备进入下一阶段。",
    "level2_start": "技术总监李工：情况不太妙，刚确认有 Webshell 后门，你那边后门查得怎么样了？",
    "level2_webshell_done": "安全分析师老张：Webshell 代码我看了，是典型的 eval 一句话木马，上传入口应该是头像上传功能。",
    "level2_malware_done": "安全分析师老张：远控木马通过注册表 Run 键自启，C2 是境外 IP，通信流量已经抓到了。",
    "level2_complete": "技术总监李工：后门清除得比较彻底。但攻击者可能已经留了其他暗桩，做好记录。",
    "level3_start": "技术总监李工：最坏的情况发生了——勒索病毒爆发！多台服务器数据被加密，桌面出现勒索信。立即启动最高级别响应！",
    "level3_isolate_done": "运维小王：已按你的要求隔离了 5 台服务器，核心业务区暂时安全。",
    "level3_trace_done": "安全分析师老张：攻击链已经还原清楚了，从 RDP 爆破到勒索投放，完整链路确认。",
    "level3_harden_done": "技术总监李工：加固方案我看过了，按这个执行。这次事件给我们敲响了警钟。",
    "level3_complete": "上级领导：应急处置总体得当，感染范围控制在最小。请提交完整的复盘报告。",
}

# ===================== 原理讲解数据 =====================

EXPLANATIONS = {
    "初级": {
        "账号": {
            "title": "Windows 账号体系",
            "mechanism": "Windows 使用 SAM（安全账号管理器）数据库存储本地用户账号信息，位置在 C:\\Windows\\System32\\config\\SAM。",
            "attack": "攻击者常用手法：创建隐藏账号（账号名以 $ 结尾）、将普通账号加入 Administrators 组、启用 Guest 账号。",
            "detect": "net user 查看所有账号、net localgroup administrators 检查管理员组成员、注册表 SAM 检查。",
            "defense": "定期审计账号、禁用不必要账号、启用日志审计（事件 ID 4720/4732/4733）。",
        },
        "进程": {
            "title": "Windows 进程管理机制",
            "mechanism": "Windows 通过进程和线程管理程序执行。每个进程有唯一 PID，通过 EPROCESS 结构体管理。",
            "attack": "攻击者通过进程注入、进程伪装（如 svch0st.exe 冒充 svchost.exe）、DLL 劫持等方式隐藏恶意进程。",
            "detect": "tasklist /svc 查看进程与服务对应关系、Process Explorer 查看进程树、对比 PID 与端口。",
            "defense": "启用 Windows Defender、配置进程审计、关注异常进程名称和路径。",
        },
        "日志": {
            "title": "Windows 事件日志结构",
            "mechanism": "Windows 事件日志分为系统、安全、应用程序三类。安全日志记录登录/注销（4624/4634）、账号操作（4720-4738）等。",
            "attack": "攻击者清除安全日志（事件 ID 1102）、禁用日志记录、只创建不删除关键日志以掩盖痕迹。",
            "detect": "eventvwr.msc 查看日志、wevtutil 命令行筛选、PowerShell Get-WinEvent 高级查询。",
            "defense": "配置日志大小和保留策略、将日志转发至 SIEM 平台、开启高级审计策略。",
        },
    },
    "中级": {
        "Webshell": {
            "title": "Webshell 执行原理",
            "mechanism": "Webshell 是一段恶意脚本代码，上传到 Web 服务器后通过 HTTP 请求远程执行系统命令。一句话木马通过 POST 参数传递命令。",
            "attack": "常见变形：eval 函数、preg_replace /e 修饰符、base64 编码、自定义加密函数绕过 WAF。",
            "detect": "D盾扫描文件特征、分析 Web 访问日志（异常 POST 请求、可疑参数）、检查文件修改时间。",
            "defense": "WAF 规则过滤、禁用高危函数（eval/system/exec）、上传目录禁止执行权限、文件完整性监控。",
        },
        "持久化": {
            "title": "恶意程序持久化手法",
            "mechanism": "持久化（Persistence）是攻击者在系统中留下后门以便长期访问的机制。常见方式：注册表 Run 键、计划任务、服务注入、WMI 事件订阅。",
            "attack": "注册表 Run 键（HKLM\\Software\\Microsoft\\Windows\\CurrentVersion\\Run）、计划任务每小时回连、DLL 劫持系统进程。",
            "detect": "Autoruns 全量扫描启动项、注册表排查 Run/RunOnce 键、计划任务列表检查。",
            "defense": "限制管理员权限、启用 AppLocker 白名单、监控注册表关键键值变更（事件 ID 4657）。",
        },
        "远控通信": {
            "title": "远控木马通信机制",
            "mechanism": "远控木马（RAT）通过建立 C2（命令与控制）通道接收攻击者指令。常见协议：TCP、HTTP、DNS、ICMP。",
            "attack": "心跳包保持连接、XOR/AES 加密通信内容、域名生成算法（DGA）绕过 IP 黑名单、使用云服务商 IP 伪装正常流量。",
            "detect": "netstat 查看异常连接、Wireshark 抓包分析流量特征、主机防火墙限制出站连接。",
            "defense": "在网络层部署 IPS/IDS、配置终端防火墙出站规则、DNS 威胁情报拦截 C2 域名。",
        },
    },
    "高级": {
        "勒索病毒": {
            "title": "勒索病毒加密机制",
            "mechanism": "勒索病毒（Ransomware）使用对称加密（AES）加密文件内容，再使用非对称加密（RSA）保护密钥。受害者需支付赎金获取私钥。",
            "attack": "通过 RDP 弱口令入侵、利用 SMB 漏洞（EternalBlue）横向扩散、使用 PowerShell 脚本下载加密载荷。",
            "detect": "监控大量文件修改事件（事件 ID 4663）、检测文件扩展名批量变更、进程行为分析。",
            "defense": "3-2-1 备份策略（3份副本/2种介质/1份异地）、离线备份、网络分段、最小权限原则。",
        },
        "SMB横向": {
            "title": "SMB 横向移动原理",
            "mechanism": "SMB（服务器消息块协议）用于 Windows 网络中的文件共享和打印服务。攻击者利用 SMB 协议在域内主机间横向移动。",
            "attack": "PsExec 远程执行、WMI 远程调用、SMB 共享传播恶意文件、利用 SMB 漏洞（CVE-2017-0144）无需认证执行代码。",
            "detect": "netstat -n 查看大量 445 端口连接、安全日志 5140（文件共享事件）、NetFlow 流量分析。",
            "defense": "关闭不必要的 SMB 共享、部署 SMB 签名、网络分段隔离、打补丁修复已知漏洞。",
        },
        "攻击链": {
            "title": "RDP 爆破攻击链分析",
            "mechanism": "攻击链（Kill Chain）描述攻击者从侦察到目标达成的完整路径。RDP 爆破攻击链：侦察→爆破→登录→持久化→横向→勒索。",
            "attack": "完整链路：互联网扫描开放 3389 端口 → 字典爆破弱口令 → 登录创建后门 → 上传工具 → 横向移动 → 投放勒索病毒。",
            "detect": "逐级倒推溯源：从勒索信→加密进程→父进程→计划任务→Webshell→RDP 登录，还原攻击时间线。",
            "defense": "RDP 不直接暴露在互联网、使用 VPN/堡垒机、启用 NLA 认证、配置帐户锁定策略、多因素认证。",
        },
        "加固基线": {
            "title": "Windows 加固基线体系",
            "mechanism": "安全基线是系统最小安全配置标准，覆盖账号策略、审核策略、服务管理、端口管理、补丁管理等多个维度。",
            "attack": "脆弱配置：弱密码策略（无复杂性要求）、未配置锁定策略、不必要的服务开放（SMB/RDP）、未打补丁的系统。",
            "detect": "使用安全基线扫描工具（Microsoft Security Compliance Toolkit）、检查策略配置与基线差异。",
            "defense": "密码策略（长度≥8/复杂度/90天更新）、帐户锁定（5次/30分钟）、关闭高危端口（445/3389/135-139）、及时补丁更新。",
        },
    },
}
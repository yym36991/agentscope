# 软件全生命周期管控平台 需求规格说明书

| 项目 | 内容 |
| --- | --- |
| 文档名称 | 《软件全生命周期管控平台》需求规格说明书 |
| 版本 | v1.0（逆向工程版，基于已实现代码事实编写） |
| 编制日期 | 2026-11-10 |
| 素材来源 | `platform/backend`（业务编排层）、`platform/frontend`（门户交互层）、`examples/platform_agent_service`（智能引擎层运行时）、`platform-design/`（架构设计文档） |
| 编写方式 | 逆向需求工程：从已交付代码、数据库模型、路由定义、前端页面与设计文档反向抽取功能点、页面、接口与用户管理策略 |

---

## 目录

1. [引言](#1-引言)
2. [平台总体概述](#2-平台总体概述)
3. [用户与权限管理策略](#3-用户与权限管理策略)
4. [核心业务流程与规则](#4-核心业务流程与规则)
5. [功能需求（功能点清单）](#5-功能需求功能点清单)
6. [页面清单与交互规格](#6-页面清单与交互规格)
7. [接口清单](#7-接口清单)
8. [数据模型](#8-数据模型)
9. [非功能需求](#9-非功能需求)
10. [附录](#10-附录)

---

# 1. 引言

## 1.1 编写目的

本文档对《软件全生命周期管控平台》（下称"平台"或"本平台"）已实现的功能进行逆向需求工程，完整描述：

- 平台的全部**功能点**（按模块编号，可追溯）；
- 平台的**全部页面**（路由、布局、组件、交互、异常态）；
- 平台的**全部接口**（REST API 与 MCP 工具接口，含方法、路径、请求、响应、权限、错误码）；
- 平台的**全部用户管理策略**（账号、认证、组织、角色、权限矩阵、数据可见性、账号治理）；
- 平台的**数据模型**（17 张业务表结构）与**非功能需求**。

预期读者：产品经理、需求分析师、开发工程师、测试工程师、实施与运维人员，以及需要了解平台全貌的项目干系人。

## 1.2 系统边界与范围

**范围内**（本文档覆盖）：

| 子系统 | 代码位置 | 说明 |
| --- | --- | --- |
| 业务编排层（L1） | `platform/backend` | 自研 FastAPI 服务（端口 8100）：认证、组织、项目、阶段流程、审批、知识库、价格基准、Hub 中继、统计、追溯、导出 |
| 门户交互层 | `platform/frontend` | React 19 单页应用：登录、项目、工作台、审批、统计、组织、资源中心等 13 个页面 |
| 智能引擎层（L2） | `examples/platform_agent_service` | AgentScope 运行时服务（端口 8000）：智能体会话、工具确认、工作区、知识库向量化检索 |
| 结构化价格数据 | `platform/backend/app/mcp_server.py` | fastmcp 价格基准工具服务（挂载于 `/api/mcp/price/`） |

**范围外**（仅作依赖提及，不展开）：

- AgentScope 框架本体（智能体框架底座）；
- 智谱 GLM 大模型服务（`glm-5.3` 对话模型、`embedding-3` 向量模型，Anthropic 兼容端点）；
- PostgreSQL / Redis / Qdrant 等基础设施软件自身。

## 1.3 术语与缩略语

| 术语 | 定义 |
| --- | --- |
| L1 | 业务编排层，即 platform-backend（8100 端口），自研 FastAPI 服务 |
| L2 / 运行时 | 智能引擎层，即 platform_agent_service（8000 端口），AgentScope 运行时 |
| 阶段（Stage） | 项目生命周期的六个工作环节之一：需求生成 → 原型设计 → 工时预算 → 测试用例 → 测试 → 验收审计 |
| 阶段运行（Stage Run） | 一个阶段的一次尝试执行记录，含轮次、会话与工作区绑定；退回后重做产生同阶段的新运行（round+1） |
| 产物（Artifact） | 阶段运行的交付物（PRD、原型、预算表等），以不可变版本链保存 |
| 侧表（Side Table） | 智能体在产出人读文档同时写入工作区的机器可读结构化 JSON（req/fp/tc/budget-table.json），审批通过后收割入库 |
| HITL | Human-In-The-Loop 人机协同。本平台分两层：微观（对话内工具调用确认）与宏观（阶段产物人工审批） |
| kickoff | 阶段会话首条消息注入的上下文协议，由 L1 确定性组装 |
| NESMA | 软件造价估算功能点法；估算权重 ILF=7 / EIF=5 / EI=4 / EO=5 / EQ=4，由平台（L1）定价，智能体仅负责分类 |
| UFP | 未调整功能点（Unadjusted Function Points），全部功能点权重之和 |
| RBAC | 基于角色的访问控制 |
| KB | 知识库（Knowledge Base），组授权的共享资料库，检索经运行时向量化 |
| MCP | Model Context Protocol，智能体外部工具接入协议 |
| 6+1 智能体 | 六个阶段智能体 + 一个知识沉淀智能体（非阶段，验收后触发） |
| 防腐层 | L1 内的 `runtime_client` 模块，是 L1 访问 L2 的唯一出口，隔离运行时协议变更 |
| 停泊 | 会话处于 `awaiting_permission` 状态，等待用户对工具调用做允许/拒绝决定 |

## 1.4 参考资料

| 资料 | 说明 |
| --- | --- |
| `platform-design/architecture.md` | 总体架构设计 v0.6（四层架构、核心表、状态机、决策记录 D1–D13） |
| `platform-design/platform-share.md` | 平台分享文档 v2.0（M1–M5 交付内容与创新点） |
| 本文档 | 逆向自实际代码，与上述设计文档冲突时以代码实际行为为准 |

---

# 2. 平台总体概述

## 2.1 背景与建设目标

软件造价评估与全生命周期管理业务中，需求分析、原型设计、工时预算、测试用例编写、测试执行、验收审计等环节传统上高度依赖资深专家，产出质量参差、过程数据难以沉淀、跨环节追溯困难。本平台的建设目标是：

1. **AI 主产、人工把关**：六个阶段由六个专职智能体主产交付物，每个阶段出口设人工审批闸门，AI 产出必须经人批准才能流入下一阶段；
2. **全链路可追溯**：需求（FR-xx）→ 功能点（FP-xx）→ 测试用例（TC-xx）→ 工时报价逐级贯通，结构化侧表随审批自动入库形成追溯矩阵；
3. **造价可解释**：采用 NESMA 估算功能点法，"智能体只分类、平台定权重"，杜绝提示词虚增功能点；价格基准走结构化数据表 + 工具实时查询，不进向量库，保证报价可审计；
4. **知识可复用**：行业规范、价格基准、历史案例按小组授权共享；项目验收后知识沉淀智能体提炼脱敏经验，经人工审批进入小组沉淀库；
5. **过程可管理**：审批意见全量留痕形成意见台账；统计看板度量各阶段耗时、轮次与退回率，支撑交付复盘与过程改进。

## 2.2 总体架构（四层）

```
┌─────────────────────────────────────────────────────────────────┐
│ ① 门户交互层                                                      │
│    React 19 SPA（platform/frontend，Vite 构建）                    │
│    TanStack Query 数据层 · Tailwind + shadcn/ui 组件库            │
├─────────────────────────────────────────────────────────────────┤
│ ② 网关中枢层 + ③ 业务编排层（合并部署为一个 FastAPI 服务）           │
│    platform-backend（端口 8100，仅 9 个运行依赖，不 import agentscope）│
│    · 认证 JWT · RBAC · 两级状态机 · kickoff 组装 · 审批 · 追溯收割    │
│    · 防腐层 runtime_client（L1→L2 唯一出口，凭证安全投影）            │
│    · 内嵌 fastmcp 价格基准工具服务（/api/mcp/price/）                │
├─────────────────────────────────────────────────────────────────┤
│ ④ 智能引擎层                                                       │
│    platform_agent_service（端口 8000，AgentScope 运行时）           │
│    唯一调用主体 sys:runtime · 会话/工作区/记忆/知识库/HITL/MCP        │
├─────────────────────────────────────────────────────────────────┤
│ 基础设施：PostgreSQL（业务库 platform + 引擎库 agentscope 双库）      │
│          Redis（消息总线 / 分布式锁）· Qdrant（内嵌向量库，本地落盘）    │
│          智谱 GLM（glm-5.3 对话 / embedding-3 向量，Anthropic 兼容端点）│
└─────────────────────────────────────────────────────────────────┘
```

**层间契约**：

- 前端 → L1：统一 `/api` 前缀（开发环境 Vite 代理转发至 8100），Bearer JWT 认证；
- L1 → L2：仅经防腐层 `runtime_client`，请求头固定 `X-User-ID: sys:runtime`；多副本地址轮询、连接级故障转移（`trust_env=False` 绕过系统代理）；
- L1 → 价格数据：结构化表 `price_items` + fastmcp 工具 `query_price_baseline` / `list_price_types`（预算智能体经 L2 的 default MCP `price-baseline` 调用，回环地址 `http://127.0.0.1:8100/mcp/price/`）。

## 2.3 技术栈清单

| 层 | 技术 | 版本/说明 |
| --- | --- | --- |
| 前端框架 | React | 19 |
| 前端构建 | Vite | 开发服务器代理 `/api` → 8100 |
| 前端数据层 | TanStack Query | 轮询/缓存/失效驱动 UI |
| UI 体系 | Tailwind CSS + shadcn/ui + lucide-react | 组件化；sonner 提示 |
| 后端框架 | FastAPI + SQLAlchemy 2.x（async）+ Alembic | 应用工厂模式，挂载 8 个业务 router + MCP 子应用 |
| 口令与令牌 | hashlib.scrypt（n=2^14, r=8, p=1）+ JWT HS256 | 有效期 720 分钟（12 小时） |
| 运行时 | AgentScope | 会话/工作区/记忆/知识库/HITL |
| 消息总线 | RedisMessageBus | 运行时事件通道 + 分布式锁 |
| 向量库 | Qdrant 内嵌模式 | 本地目录落盘（AS_QDRANT_PATH） |
| 对话模型 | 智谱 GLM `glm-5.3` | Anthropic 兼容端点；可按阶段覆盖（runtime_stage_models） |
| 向量模型 | 智谱 `embedding-3` | 2048 维 |
| 文档导出 | python-docx（微软雅黑 CJK）/ openpyxl | Markdown → Word / Excel |
| 文件解析 | docx/xlsx → Markdown 管道表（xlsx 每表 500 行截断） | 上传附件转写 |

## 2.4 部署形态与运行环境

| 进程 | 端口 | 启动方式 | 说明 |
| --- | --- | --- | --- |
| platform-backend（L1） | 8100 | `platform/backend` 启动脚本（start.sh / stop.sh） | 业务编排 + BFF |
| platform_agent_service（L2） | 8000 | 运行时启动脚本 | 唯一主体 `sys:runtime` |
| 前端 | Vite dev server | 开发模式 | 生产可静态化后由 L1 或网关承载 |
| PostgreSQL | — | 外部/本地 | 双 database：`platform`（业务）、`agentscope`（引擎） |
| Redis | — | 外部/本地 | AS_REDIS_HOST/PORT |

初始化：`scripts/seed.py` 幂等播种 6+1 智能体定义（缺失创建、提示词漂移自动 PATCH 对齐），保证提示词契约与平台代码一致。

## 2.5 核心设计原则

| # | 原则 | 落地 |
| --- | --- | --- |
| 1 | 文档先行、人机分工 | 智能体产文档 + 写侧表；平台管状态与定价 |
| 2 | agents classify, platform prices | NESMA 权重由 L1 入库时确定（ILF=7/EIF=5/EI=4/EO=5/EQ=4），提示词无法虚增 |
| 3 | 两级 HITL | 微观：对话内工具调用停泊确认；宏观：阶段产物人工审批闸门 |
| 4 | 状态机唯一实现 | 全部状态流转收敛在 `services/flow.py`，API 层只做参数校验与调用 |
| 5 | 防腐层隔离 | `runtime_client` 是 L1→L2 唯一出口；凭证安全投影（剥 api_key） |
| 6 | 先过滤后检索 | 知识库授权过滤在检索之前完成（authorization-aware RAG） |
| 7 | 档案链不可断 | 项目档案摘要为确定性规则摘要（非 LLM 生成），模型缺失/超时不影响下一阶段上下文 |
| 8 | best-effort 收割 | 侧表 JSON 损坏只告警不阻断审批通过 |
| 9 | 自愈式会话管理 | chat 时按需 PATCH 会话模型与 KB 挂载，容忍 409（已一致） |

---

# 3. 用户与权限管理策略

## 3.1 用户账号模型

用户（`users` 表）字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| id | BigInteger PK | 用户 ID |
| username | String 唯一 | 登录名，正则 `^[A-Za-z0-9_.-]+$`，2–64 字符 |
| display_name | String 可空 | 显示名；工作台对话中以 speaker 名义展示，缺省用 username |
| password_hash | String 可空 | scrypt 口令哈希；**为空表示无口令账号（开发引导态）** |
| role | Enum | 平台角色：`ADMIN`（管理员）/ `MEMBER`（成员） |
| is_active | Boolean | 启用状态；停用账号不可登录 |
| created_at | DateTime | 创建时间 |

## 3.2 注册与认证策略

### 3.2.1 自助注册

- **入口**：登录页"注册"模式（无需邀请码，开放注册）。
- **用户名规则**：正则 `^[A-Za-z0-9_.-]+$`，长度 2–64；不合法返回 422。
- **口令规则**：长度 8–128，**允许为空**；为空即创建"无口令账号"。
- **重名**：用户名已存在返回 409。
- **默认归属**：注册成功自动加入内置 `default` 小组。
- **默认角色**：`MEMBER`。
- **返回**：201 + JWT 令牌 + 用户信息，注册即登录。

### 3.2.2 登录与令牌

- **有口令账号**：用户名 + 口令登录，口令错误返回 401。
- **无口令账号（开发引导态）**：仅凭用户名直接登录（用于内网试点/演示期降低使用门槛；生产环境应为所有账号补设口令）。
- **令牌**：JWT HS256，有效期 **720 分钟（12 小时）**，声明含用户 ID；签发密钥经 `PLATFORM_JWT_SECRET` 环境变量注入。
- **令牌传递**：前端所有请求带 `Authorization: Bearer <token>`；令牌存于浏览器 `localStorage`（键 `platform_token`），刷新页面保持会话。
- **令牌失效**：解析失败/过期返回 401；前端拦截 401 自动清除令牌并跳转登录页。
- **停用账号**：`is_active=false` 的账号登录被拒。

### 3.2.3 口令安全存储

- 算法：`hashlib.scrypt`，参数 N=2^14、r=8、p=1，随机盐；
- 存储：仅哈希；校验为常数时间比较；
- 口令从不出现在任何 API 响应、日志或前端状态中。

### 3.2.4 认证接口行为汇总

| 场景 | 结果 |
| --- | --- |
| 未带 token 访问受保护接口 | 401 |
| token 过期/伪造 | 401（前端跳登录） |
| 注册用户名格式非法 | 422 |
| 注册用户名重复 | 409 |
| 有口令账号口令错误 | 401 |
| 账号被停用 | 401 |

### 3.2.5 扩展预留

账号模型预留 SSO / LDAP 对接空间（显示名可编辑、平台角色独立于认证源），本期不实现。

## 3.3 组织小组（部门）

- 小组（`groups` 表）：`id`、`name`（唯一）、`created_at`；成员关系经 `group_members`（user_id × group_id）多对多。
- **小组是知识库授权的载体**：知识库不直接授权给用户，而是授权给小组；"调整成员所在小组 = 调整其可见的知识库范围"。
- 内置 `default` 组：注册用户自动加入，保证新用户至少能看到 default 组被授权的库。
- 小组管理为**管理员专属**能力（见 3.6 权限矩阵）。
- 删除保护：小组**有成员**或**挂有知识库授权**时不可删除（409），须先移走成员/解除授权。

## 3.4 项目角色

项目成员（`project_members` 表）以项目为界赋予五种角色：

| 角色 | 代码 | 赋予方式 | 能力 |
| --- | --- | --- | --- |
| 发起人 | `initiator` | 创建项目时自动赋予创建者 | 即项目成员身份 + 发起标记 |
| 项目经理 | `manager` | owner 添加 | 查看项目全量信息、参与工作台 |
| 成员 | `member` | owner 添加 | 查看项目、参与工作台对话 |
| 审批人 | `approver` | owner 添加 | 在"审批人优先"规则下承接审批任务 |
| 观察者 | `observer` | owner 添加 | 只读查看项目 |

**owner（负责人）**：即项目创建者（projects.owner_id），拥有项目内的最高管理权（成员管理、知识库绑定），且在无 APPROVER 成员时兜底承接审批。owner 同时天然是项目成员（创建即写入 initiator 记录）。

**审批人解析规则**（`resolve_approver`）：提交产物生成审批任务时，取项目成员中**第一个 APPROVER 角色者**；若无，则由 **owner** 兜底。

**成员移除的审批改道**：owner 移除成员时，若该成员名下有在途 PENDING 审批任务，任务自动改道给 owner 承接，接口返回改道任务数 `reassigned_tasks`，前端提示。

## 3.5 权限层级总览

平台权限由三层叠加决定：

```
第 1 层 平台角色（ADMIN / MEMBER）      → 决定管理面能力（组织管理、资源管理）
第 2 层 项目角色（initiator/manager/member/approver/observer）
                                        → 决定项目内能力（成员管理、绑定、审批承接）
第 3 层 小组授权（kb_grants read/write）→ 决定知识库可见与读写范围
```

- **平台 ADMIN 不自动拥有每个项目的 owner 权**，但拥有全平台数据的**可见权**（项目列表全见、统计/台账全量）与资源管理权（知识库、价格基准、Hub 库管理）。
- 项目内管理动作（加删成员、绑定知识库、开启阶段）按 **owner** 判定（admin 可做知识库绑定）。
- 知识库按**小组授权**过滤：非授权组的成员看不到库；写授权蕴含读授权。

## 3.6 完整权限矩阵

### 3.6.1 页面级权限（前端路由守卫）

| 页面 | 路由 | ADMIN | MEMBER（普通登录用户） | 未登录 |
| --- | --- | --- | --- | --- |
| 登录/注册 | `/login` | ✅ | ✅ | ✅ |
| 我的项目 | `/projects` | ✅（全平台项目） | ✅（自己 owner ∪ 成员的项目） | 401 跳登录 |
| 项目详情 | `/projects/:id` | ✅ | ✅（仅可见项目） | 401 |
| 工作台 | `/projects/:id/workbench/:runId` | ✅ | ✅（仅可见项目的运行） | 401 |
| 审批中心 | `/approvals` | ✅（分配给自己的） | ✅（分配给自己的） | 401 |
| 统计看板 | `/stats` | ✅（全平台口径） | ✅（可见项目口径） | 401 |
| 意见台账 | `/feedback` | ✅（全平台） | ✅（可见项目） | 401 |
| 组织管理 | `/org` | ✅ | ❌（页面提示"仅管理员可见"） | 401 |
| 知识库 | `/resources/kb` | ✅（全见+管理） | ✅（组授权范围） | 401 |
| MCP Hub | `/resources/mcp` | ✅（浏览+安装+管理） | ✅（仅浏览） | 401 |
| 技能 Hub | `/resources/skills` | ✅（浏览+安装+管理） | ✅（仅浏览） | 401 |
| 价格基准 | `/resources/price` | ✅（查看+导入） | ✅（仅查看） | 401 |

### 3.6.2 接口级权限（后端守卫）

| 能力域 | 守卫 | 明细 |
| --- | --- | --- |
| 全部 `/api/*` 业务接口 | 登录（Bearer JWT） | 401 未认证 |
| 组织管理 `/admin/users*`、`/groups`（POST/PATCH/DELETE） | `require_admin` | 403 非管理员 |
| 知识库创建/删除/组授权 | `require_admin` | 403 |
| 价格基准导入 `/admin/price-items/import` | `require_admin` | 403 |
| Hub 安装与库管理（install / PATCH / DELETE） | `require_admin` | 403 |
| Hub 浏览（GET hubs/cards/library） | 登录即可 | — |
| 项目读取 | `require_member`（成员或 owner） | 404/403 不可见 |
| 项目成员增删 | **owner 专属**（admin 不自动获得） | 403 |
| 项目知识库绑定/解绑 | owner 或 admin | 403 |
| 阶段开启 / 对话 / 提交产物 | 项目成员（require_member） | 403 |
| 审批决定 | **仅该任务 assignee** | 403 |
| 知识库文档上传 | 该库 write 授权组成员 | 403 |
| 知识库文档列表/检索 | 该库 read 授权组成员 | 403 |

### 3.6.3 项目角色 × 动作矩阵

| 动作 | owner | approver | manager | member | observer | 平台 admin |
| --- | --- | --- | --- | --- | --- | --- |
| 查看项目及详情 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅（全平台） |
| 开启阶段运行 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 工作台对话/上传/确认 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 提交产物送审 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 添加/移除项目成员 | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| 绑定/解绑项目知识库 | ✅ | ❌ | ❌ | ❌ | ❌ | ✅ |
| 承接审批任务 | 兜底✅ | 优先✅ | ❌ | ❌ | ❌ | 仅当被指定 |
| 查看项目审批意见 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅（全平台） |

> 说明：开启阶段与工作台操作未按项目角色细分——平台将"是否推进"的把关交给审批闸门而非前置角色拦截；observer 亦可在工作台查看对话（对话发送受运行状态约束，见 4.5）。

## 3.7 数据可见性规则

| 数据 | 可见范围 |
| --- | --- |
| 项目列表 / 项目详情 | 自己创建（owner）∪ 自己是成员；**admin 全平台可见** |
| 阶段运行 / 产物 / 消息 | 随项目可见性 |
| 审批收件箱（待办） | 仅分配给自己的任务（assignee = 当前用户） |
| 审批意见台账 | 可见项目的全部已决定意见；admin 全平台 |
| 统计看板 | 可见项目口径聚合；admin 全平台口径 |
| 知识库列表 | 所在小组被授权（read 或 write）的库；admin 全见（附授权投影） |
| 知识库文档/检索 | 同上（先过滤后检索） |
| 价格基准 | 全员可读（业务数据，非敏感） |
| 组织管理（用户/小组） | 仅 admin |

## 3.8 账号治理与自我保护规则

| 规则 | 行为 |
| --- | --- |
| 不能自我降级 | admin 不可将自己的平台角色改为 MEMBER（400） |
| 不能自我停用 | admin 不可停用自己的账号（400） |
| 小组删除保护 | 有成员或有知识库授权的小组不可删（409） |
| 成员移除改道 | 移除项目成员时其在途 PENDING 审批改道 owner，返回改道数 |
| 停用账号效果 | 登录被拒；历史数据保留（不做级联清理） |
| 用户编辑一次提交 | 显示名 / 角色 / 启用 / 所属小组在"调整用户"对话框一次保存（PATCH 用户 + PUT 小组两接口） |

---

# 4. 核心业务流程与规则

## 4.1 六阶段流水线总览

项目按固定顺序经过六个阶段，每阶段由一个专职智能体承载：

| 顺序 | 阶段代码 | 名称 | 智能体 | 主产物 | 结构化侧表 | 默认工作区 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | requirement | 需求生成 | 需求生成 | 软件需求规格说明书（PRD，含 FR-xx 编号） | req-table.json | proj-{project_id} |
| 2 | prototype | 原型设计 | 原型设计 | 交互原型（HTML）+ 功能点清单 | fp-table.json | proj-{project_id} |
| 3 | budget | 工时预算 | 工时预算罗盘 | 功能点工时预算表（含报价） | budget-table.json | proj-{project_id} |
| 4 | testcases | 测试用例 | 测试用例 | 测试用例文档（TC-xx） | tc-table.json | proj-{project_id} |
| 5 | testing | 测试 | 测试 | 测试记录（评审级） | — | **test-run-{run_id}**（每轮沙箱） |
| 6 | acceptance | 验收审计 | 验收审计 | 验收审计报告 | — | proj-{project_id} |
| 附 | （非阶段） | 知识沉淀 | 知识沉淀 | 脱敏经验沉淀稿（≈1500 字） | — | —（验收通过后异步触发） |

六阶段智能体提示词关键契约（由 seed.py 幂等播种）：

- **需求生成**：PRD 需求编号 FR-xx；同时写 req-table.json 侧表；
- **原型设计**：功能点按 ILF/EIF/EI/EO/EQ 五类分类；写 fp-table.json；功能点明细 CSV 带 BOM；
- **工时预算**：**必须调用 query_price_baseline 工具**取价格基准，不得凭空报价；写 budget-table.json；
- **测试用例**：用例编号 TC-xx，追溯 FP；写 tc-table.json；条数 ≤40；
- **测试**：当前定位为评审级（人工评审测试记录）；
- **验收审计**：验收报告 ≤4000 字；
- **知识沉淀**：脱敏经验稿 ≈1500 字。

## 4.2 两级状态机

### 4.2.1 项目级状态（ProjectStatus）

```
draft ──→ active ──→ accepted ──→ archived
             │
             ├──→ suspended（挂起，可恢复）
             └──→ cancelled（终止）
```

| 状态 | 含义 | 进入条件 |
| --- | --- | --- |
| draft | 草稿 | 项目创建（当前实现创建即默认进入，首个阶段开启后进入活跃） |
| active | 进行中 | 存在已开启的阶段运行 |
| accepted | 已验收 | 验收审计阶段（acceptance）审批通过 |
| archived | 已归档 | 验收后的终态归档 |
| suspended | 已挂起 | 过程挂起（保留态） |
| cancelled | 已终止 | 中途终止（保留态） |

项目级推进指示器：`current_stage`（StageKey，含 `none` 初值）。**审批通过只推进 `current_stage` 指针**，项目状态由 flow.py 在关键节点同步（验收通过 → accepted）。

### 4.2.2 阶段运行级状态（StageRunStatus）

```
in_progress ──提交──→ under_review ──批准──→ approved（终态，本轮通过）
                          │
                          └退回──→ returned（终态，保留为历史）
                                       └──→ 同阶段开启新 run：round + 1，in_progress
```

| 状态 | 含义 |
| --- | --- |
| in_progress | 运行中（工作台可对话） |
| under_review | 待审批（产物已提交，工作台只读） |
| approved | 已通过（进入下一站解锁条件） |
| returned | 已退回（保留审计历史；返工产生新一轮 run） |

**轮次规则**：`round` 从 1 起，每次退回后重新开启同阶段 +1。审计链完整保留所有轮次运行与其产物版本。

### 4.2.3 阶段可见状态推导（前端时间线）

由项目 + 全部运行推导每阶段展示态（StageStepper.computeStageStates）：

| 展示态 | 推导 |
| --- | --- |
| approved 已通过 | 该阶段存在 approved 运行 |
| in_progress 进行中 | 存在 in_progress 运行 |
| under_review 待审批 | 存在 under_review 运行 |
| available 可开启 | 无运行且等于 current_stage（或 current_stage=none 时的 requirement），项目未 accepted |
| locked 未解锁 | 其余（顺序未到） |

## 4.3 阶段运行三段式

阶段推进拆为三段，职责清晰、可恢复：

| 段 | 动作 | 实现 |
| --- | --- | --- |
| ① 开启 | `POST /projects/{id}/stages/{stage}/start` | **纯数据库操作**：创建 stage_run（in_progress, round 续算），不触碰运行时 |
| ② 开始（首条消息） | 用户在工作台发送首条消息（或点「开始」按钮发固定语"请开始本阶段工作。"） | L1 懒创建运行时会话 + 组装 kickoff 注入 |
| ③ 决定（审批） | `POST /approvals/{task_id}/decide` | flow.py 推进 current_stage / 退回意见回写 |

**开启的三重守卫**（违反返回 409）：

1. **顺序守卫**：只能开启 current_stage 指示的下一站（或 none 时的 requirement）；
2. **活跃运行守卫**：同阶段存在 in_progress/under_review 运行时不可再开；
3. **已通过守卫**：该阶段已有 approved 运行（终态）不可重开。

## 4.4 会话与 kickoff 上下文协议

### 4.4.1 会话粒度 = 阶段运行

每个 stage_run 独占一个运行时会话（`ensure_stage_session` 懒创建）：

- 会话名：`project{project_id}-{stage}-run{run_id}`；
- 绑定工作区：文档阶段 `proj-{project_id}`（同项目各阶段**共享**，上游产物可读）；测试阶段 `test-run-{run_id}`（**每轮独立沙箱**，避免测试产物污染）；
- 绑定模型：`runtime_stage_models` 按阶段覆盖，缺省 `runtime_model`（glm-5.3）；
- 绑定知识库：项目知识库绑定中**该阶段生效**（stage 为空 = 全阶段）的库；
- 绑定技能：仅 testcases 阶段预装 7 个测试设计技能目录（STAGE_SKILL_DIRS）。

### 4.4.2 kickoff 组装（首条消息注入）

会话首条用户消息前，L1 确定性组装 kickoff 上下文：

```
【阶段启动】当前阶段职责与产物要求
【项目档案摘要】项目档案（≤200 字确定性摘要，非 LLM 生成）
【上游已批准产物】全部前置阶段的最新批准产物全文
                （每份截断至 30,000 字符，防上下文爆炸）
【上一轮退回意见】若 round > 1，注入上一轮审批人的退回意见原文
【用户开场补充】用户首条消息原文
```

- 档案摘要由规则引擎从已批准产物生成（`update_project_archive`），**模型不可用也绝不阻断**下一阶段取上下文；
- 退回意见保证返工轮直接对齐审批人诉求。

### 4.4.3 对话中的自愈机制

每次 chat 前后 L1 做两项幂等 PATCH（容忍 409 = 已一致）：

1. **模型自愈**：会话模型与配置不符（如被外部修改）时 PATCH 回平台配置；
2. **知识库挂载自愈**：项目新增绑定后，存量会话 PATCH 补挂 KB。

## 4.5 对话循环与微观 HITL

### 4.5.1 对话流程

1. 用户在工作台输入消息（1–20000 字符）或上传附件 → `POST /stage-runs/{id}/chat` / `chat-upload`；
2. 仅 `in_progress` 状态可发送；**会话处于 `awaiting_permission` 停泊时发送返回 409**（必须先处理确认条）；
3. L1 以 `speaker = 用户显示名` 转发消息至运行时；
4. 前端轮询 `GET /stage-runs/{id}/messages`（智能轮询：is_running 或 asking 时 1500ms，否则 4000ms）拉取增量消息；
5. 智能体回复中可含工具调用请求 → 停泊。

### 4.5.2 停泊与确认（微观 HITL）

- 会话状态 `awaiting_permission`：智能体发起需确认的工具调用（如文件编辑、浏览器操作）；
- 前端在消息流中渲染**确认条**：逐个「允许 / 拒绝」+「全部允许」+「中止本轮」；
- `POST /stage-runs/{id}/confirm`：`{confirmed: bool, tool_call_ids?: string[], allow_all?: bool}`；
  - tool_call_ids 为空 = 对全部待确认调用生效；
  - allow_all=true 时后续同类编辑自动放行（对应运行时 accept_edits 策略）；
  - 后端预检：会话确处于 awaiting_permission，否则 409；向后扫描 asking 块确定待确认清单；
- `POST /stage-runs/{id}/interrupt`：中止本轮，运行时中断并以停泊回复收尾。

### 4.5.3 附件上传转写

`POST /stage-runs/{id}/chat-upload`（multipart 文件）：

| 文件类型 | 处理 | 限制 |
| --- | --- | --- |
| 文本类（txt/md/csv 等） | 内联为消息文本 | ≤ 512 KB |
| docx | 提取为 Markdown | ≤ 8 MB |
| xlsx | 提取为 Markdown 管道表（每工作表 500 行截断） | ≤ 8 MB |
| 图片 / PDF | base64 DataBlock（多模态输入） | ≤ 8 MB |
| 不支持类型 | 415 | — |
| 超限 | 413 | — |

## 4.6 产物提交与版本链

三种提交方式（均产生新的不可变产物版本）：

| 方式 | 接口 | 输入 | 适用 |
| --- | --- | --- | --- |
| 手写提交 | `POST /stage-runs/{id}/submit` | `{title, content}` | 用户直接粘贴/编写产物 |
| 提交最新回答 | `POST /stage-runs/{id}/submit-latest` | 无（取最后一条 assistant 文本消息） | 智能体最终回答即产物 |
| 提交工作区文件 | `POST /stage-runs/{id}/submit-file` | `{path}` | 智能体已把产物写到工作区 |

**工作区文件提交安全校验**：拒绝 `../` 穿越、绝对路径、反斜杠路径；扩展名白名单 `.md / .html / .txt / .csv`。

**版本链规则**：同一 run 内 version_no 递增（uq(stage_run_id, version_no)）；产物落盘路径 `{artifact_dir}/{project_id}/{stage}/run{id}-v{n}.{fmt}`；格式枚举 md/docx/html（当前以 md 为主）。提交后 run 状态 → `under_review`，并生成审批任务（kind=stage）。

## 4.7 宏观审批（阶段闸门）

1. 提交产物后，审批任务生成：assignee = 首个 APPROVER 成员，否则 owner；
2. 审批人在「审批中心」看到任务（含项目名与草稿开头）；
3. 决定 `POST /approvals/{task_id}/decide`：
   - `approve`：run → approved；**推进 current_stage 至下一阶段**；若是验收阶段则项目 → accepted；刷新项目档案摘要；触发追溯侧表收割；accepted 后异步触发知识沉淀；
   - `return`：**意见必填**（空意见 400）；run → returned；意见注入下一轮 kickoff。
4. 仅 assignee 可决定（403）；审批对话框中可预览产物 + 跳转只读完整对话；退回必须填写意见。

## 4.8 知识沉淀（验收后）

验收审计通过（项目 accepted）后：

1. L1 异步调用「知识沉淀」智能体（10 分钟超时）提炼脱敏经验稿（≈1500 字）；
2. 失败回退：直接以项目档案摘要作为沉淀稿（**档案链兜底**）；
3. 生成 kind=consolidation 的审批任务，owner 组审批；
4. 通过后写入 **owner 所在组的 distill 沉淀库**（`_publish_distill`）；无凭证/无运行时能力时降级存盘并告警；
5. 全程 best-effort：沉淀失败不影响项目已验收状态。

## 4.9 追溯矩阵收割（审批通过的副产物）

阶段审批通过时（ingest_trace_tables）：

| 阶段 | 工作区侧表文件 | 入库表 |
| --- | --- | --- |
| requirement | req-table.json | trace_requirements（req_id, title, summary） |
| prototype | fp-table.json | function_points（fp_id, name, category, complexity, fr_refs, **weight 由 L1 按 NESMA 定**） |
| testcases | tc-table.json | trace_test_cases（tc_id, title, fp_refs） |
| budget | budget-table.json | trace_budget_rows（fp_id, hours） |

- 只收割**已批准**运行的数据；每表行数上限 500；
- 坏 JSON / 缺字段：warning 日志，**不阻断审批通过**（best-effort）；
- 读取口径：每阶段**最新已批准轮**；历史轮数据保留可查。

## 4.10 Workspace 规则

- 命名受运行时正则**钉死**：`^(proj-\d+|test-run-\d+)$`，物理目录 `workspaces/{workspace_id}`；
- 文档阶段共享项目工作区 → 智能体可读上游产物文件；
- 测试阶段每轮独立沙箱 → 测试可安全执行/生成中间文件；
- 工作区文件浏览（L1 视角）：根目录 + 一级子目录，条目上限 100；支持按 path 预览。

## 4.11 防腐层与运行时调用（L1→L2）

runtime_client 是唯一出口，能力面：

| 能力 | 说明 |
| --- | --- |
| 多副本轮询 | `runtime_base_urls` 逗号分隔多副本，轮询选择；连接级故障转移（trust_env=False） |
| 会话创建/更新 | create_session(agent/name/model/workspace/kb_ids) + PATCH |
| 消息 | send_message（speaker=显示名）、增量拉取 |
| HITL | confirm_tool_calls（USER_CONFIRM_RESULT）、interrupt |
| 状态 | get_session_status（running / idle / awaiting_permission / awaiting_external_result） |
| 工作区 | 文件列表 / 读取 |
| 知识库 | KB CRUD / 文档 / 语义检索（先过滤后检索） |
| 凭证安全投影 | 透传凭证仅放行 id/name/type 字段，**剥除 api_key 等敏感字段** |
| 错误映射 | 运行时 503/502 → 统一网关错误语义 |

---

# 5. 功能需求（功能点清单）

功能点编号规则：`FR-<模块>-<序号>`。优先级：P0=核心必选，P1=重要，P2=增强。

## 5.1 FR-A 认证与账号（Auth）

| 编号 | 功能点 | 描述 | 权限 | 优先级 |
| --- | --- | --- | --- | --- |
| FR-A-01 | 自助注册 | 用户名（正则 `^[A-Za-z0-9_.-]+$`，2–64）+ 口令（8–128，可空）+ 显示名（可选）；自动入 default 组；重名 409；成功 201 即登录 | 公开 | P0 |
| FR-A-02 | 账号登录 | 有口令账号校验口令（错 401）；无口令账号用户名直登；停用账号拒绝 | 公开 | P0 |
| FR-A-03 | 令牌签发与校验 | JWT HS256，12h 有效；前端 localStorage 持久化；401 全局拦截跳登录 | 全部 | P0 |
| FR-A-04 | 当前用户信息 | 返回 id/username/display_name/role/groups（含所在小组） | 登录 | P0 |
| FR-A-05 | 登录/注册双模式切换 | 登录页单卡片切换两种表单，注册成功自动进入工作台 | 公开 | P1 |

## 5.2 FR-B 组织管理（Org，管理员专属）

| 编号 | 功能点 | 描述 | 权限 | 优先级 |
| --- | --- | --- | --- | --- |
| FR-B-01 | 用户列表 | 全量用户：显示名/用户名/平台角色/所属小组/启用状态 | admin | P0 |
| FR-B-02 | 调整用户 | 编辑显示名、平台角色（admin↔member）、启用开关；不能降级/停用自己（400） | admin | P0 |
| FR-B-03 | 调整所属小组 | 勾选式整体替换用户的小组归属（PUT 全量语义）；小组变动即时影响知识库可见性 | admin | P0 |
| FR-B-04 | 新建小组 | 名称唯一（409 重名） | admin | P0 |
| FR-B-05 | 小组改名 | 修改小组名称，授权关系保持 | admin | P1 |
| FR-B-06 | 删除小组 | 有成员或有知识库授权时 409 拒绝 | admin | P0 |
| FR-B-07 | 小组成员计数 | 小组列表实时显示成员数（前端聚合） | admin | P2 |

## 5.3 FR-C 项目管理（Projects）

| 编号 | 功能点 | 描述 | 权限 | 优先级 |
| --- | --- | --- | --- | --- |
| FR-C-01 | 创建项目 | 名称（2–200 字符，唯一必填项，无描述字段）；创建者成为 owner 并自动写入 initiator 成员记录 | 登录 | P0 |
| FR-C-02 | 项目列表 | 我可见的项目（owner ∪ 成员）；admin 全平台；卡片含六阶段迷你进度点（近似态推导） | 登录 | P0 |
| FR-C-03 | 项目详情 | 基本信息、状态、current_stage、owner | 项目成员 | P0 |
| FR-C-04 | 成员列表 | 项目全部成员及角色 | 项目成员 | P0 |
| FR-C-05 | 添加成员 | **按用户名**添加 + 项目角色四选一（manager/member/approver/observer；initiator 保留给 owner，不可选）；用户不存在 404、已在项目 409 | owner | P0 |
| FR-C-06 | 移除成员 | 在途 PENDING 审批自动改道 owner；返回改道任务数供提示 | owner | P0 |
| FR-C-07 | 阶段运行列表 | 项目全部运行（含轮次、状态、创建/决定时间），供时间线与甘特 | 项目成员 | P0 |

## 5.4 FR-D 阶段生命周期

| 编号 | 功能点 | 描述 | 权限 | 优先级 |
| --- | --- | --- | --- | --- |
| FR-D-01 | 阶段时间线 | 六站交互式时间线：approved/in_progress/under_review/available 可点选聚焦，locked 禁用；当前聚焦阶段高亮 | 项目成员 | P0 |
| FR-D-02 | 默认聚焦 | 进入详情自动聚焦：进行中 → 可开启下一站 → 最近运行 | 项目成员 | P1 |
| FR-D-03 | 开启阶段 | 三重守卫（顺序/活跃/已通过，409）；纯 DB 建 run | 项目成员 | P0 |
| FR-D-04 | 阶段轮次列表 | 聚焦阶段的全部轮次运行：轮次号、状态徽章、进工作台/只读查看入口 | 项目成员 | P0 |
| FR-D-05 | 进度甘特 | 每阶段一条横条：首轮创建 → 审批决定（未收尾画到当前时间浅色），标注轮次与退回数 | 项目成员 | P1 |
| FR-D-06 | 迷你进度点 | 项目卡片上的六点进度（近似态：current_stage 之前全部视为已通过） | 登录 | P2 |

## 5.5 FR-E 智能体工作台（对话）

| 编号 | 功能点 | 描述 | 权限 | 优先级 |
| --- | --- | --- | --- | --- |
| FR-E-01 | 三栏工作台 | 左：阶段上下文（项目名/阶段/轮次/状态/进度点/本阶段 KB chips）；中：消息流 + 输入区；右：提交与文件面板；栏宽可拖拽 | 项目成员 | P0 |
| FR-E-02 | 发送消息 | 1–20000 字符；仅 in_progress；awaiting_permission 停泊时 409 提示先处理确认条 | 项目成员 | P0 |
| FR-E-03 | 一键开始 | run 尚无消息时显示「开始」按钮，发送固定语"请开始本阶段工作。"触发 kickoff | 项目成员 | P0 |
| FR-E-04 | 消息轮询 | 智能轮询：运行中或待确认 1500ms，空闲 4000ms；支持增量游标 | 项目成员 | P0 |
| FR-E-05 | 附件上传 | 文本内联（≤512KB）/docx/xlsx 转 Markdown（xlsx 每表 500 行截断）/图片与 PDF 转 base64 DataBlock（≤8MB）；415/413 错误反馈 | 项目成员 | P1 |
| FR-E-06 | 工具确认条（微观 HITL） | awaiting 时渲染确认条：逐个允许/拒绝、全部允许（accept_edits）、中止本轮 | 项目成员 | P0 |
| FR-E-07 | 中止本轮 | interrupt，运行时中断并以停泊回复收尾 | 项目成员 | P1 |
| FR-E-08 | 只读模式 | 非 in_progress 状态显示只读横幅，输入区禁用（历史对话仍可完整查看） | 项目成员 | P0 |
| FR-E-09 | 工作区文件浏览 | 根 + 一级子目录（≤100 条）；按 path 预览（Markdown 渲染 / HTML iframe sandbox） | 项目成员 | P1 |
| FR-E-10 | 发言者署名 | 智能体侧消息以用户显示名（speaker）区分多用户协作对话 | 项目成员 | P2 |

## 5.6 FR-F 产物提交、版本与导出

| 编号 | 功能点 | 描述 | 权限 | 优先级 |
| --- | --- | --- | --- | --- |
| FR-F-01 | 手写提交 | 标题 + 正文内容提交为产物版本 | 项目成员 | P0 |
| FR-F-02 | 提交最新回答 | 兜底：取最后一条 assistant 文本消息为产物 | 项目成员 | P0 |
| FR-F-03 | 提交工作区文件 | 从工作区文件下拉选择（含预览）；路径安全校验 + 扩展名白名单 | 项目成员 | P0 |
| FR-F-04 | 版本列表 | 本 run 的全部产物版本（版本号/标题/时间） | 项目成员 | P0 |
| FR-F-05 | 产物预览 | 按 artifact_id 取内容，Markdown 渲染 | 项目成员 | P0 |
| FR-F-06 | 导出 Word | `?fmt=docx`：python-docx，微软雅黑 CJK，支持标题/加粗/行内码/链接/列表/表格/代码块/引用/分割线 | 项目成员 | P1 |
| FR-F-07 | 导出 Excel | `?fmt=xlsx`：openpyxl，每表一工作表（按就近标题命名）、说明页、冻结首行、CJK 列宽 | 项目成员 | P1 |
| FR-F-08 | 导出约束 | 仅 Markdown 产物可导出（docx/xlsx 流式响应 StreamingResponse） | 项目成员 | P1 |

## 5.7 FR-G 审批中心

| 编号 | 功能点 | 描述 | 权限 | 优先级 |
| --- | --- | --- | --- | --- |
| FR-G-01 | 待办收件箱 | 跨项目聚合分配给我的 PENDING 任务；含项目名、阶段、轮次（沉淀审阅任务附草稿开头 draft_head）；5s 轮询 + 导航角标 | assignee | P0 |
| FR-G-02 | 产物预览 | 审批对话框内优先预览产物内容 | assignee | P0 |
| FR-G-03 | 查看完整对话 | 从审批跳转工作台只读模式查看上下文 | assignee | P1 |
| FR-G-04 | 批准 | approve：推进阶段 / 项目验收；触发档案刷新 + 追溯收割 +（验收后）沉淀 | assignee | P0 |
| FR-G-05 | 退回 | return：**意见必填**（400）；意见进入下轮 kickoff | assignee | P0 |
| FR-G-06 | 沉淀审阅 | kind=consolidation 任务：审阅知识沉淀稿（通过入组沉淀库 / 退回附意见） | assignee | P1 |

## 5.8 FR-H 知识库（资源中心）

| 编号 | 功能点 | 描述 | 权限 | 优先级 |
| --- | --- | --- | --- | --- |
| FR-H-01 | 库列表 | 按小组授权过滤；admin 全见 + 授权投影；显示类型徽章；未接入运行时向量库（agentscope_kb_id 为空）标记"未接入" | 登录 | P0 |
| FR-H-02 | 新建库 | 名称 + 类型（spec 行业规范/price 价格基准/case 案例/template 模板/distill 沉淀）+ 描述；**先建运行时库，成功才落业务库**（失败 503，零残留） | admin | P0 |
| FR-H-03 | 删除库 | 级联删除授权与项目绑定；运行时侧文档与向量一并删除；二次确认 | admin | P0 |
| FR-H-04 | 组授权 | 按小组授予 read/write（整体替换式保存）；写蕴含读；未授权组不可见 | admin | P0 |
| FR-H-05 | 文档上传 | ≤50MB；上传后向量化异步处理（状态 pending/processing/ready/failed）；15s 轮询刷新 | 该库 write 组 | P0 |
| FR-H-06 | 文档列表 | 库内全部文档 + 处理状态徽章 | 该库 read 组 | P0 |
| FR-H-07 | 语义检索 | 自然语言检索库内片段；top_k 1–20（默认 5）；结果为片段内容列表 | 该库 read 组 | P0 |
| FR-H-08 | 项目绑定 | 项目 owner/admin 将库绑定到项目，可指定生效阶段（空=全阶段）；重复绑定 409；工作台左栏展示本阶段生效 KB chips | owner/admin | P0 |
| FR-H-09 | 解绑 | 删除绑定记录 | owner/admin | P0 |
| FR-H-10 | 未接入降级提示 | 无向量化凭证（sys:runtime 名下缺 openai 类型凭证）时：可维护授权与绑定，上传/检索关闭并给出引导提示 | 登录 | P1 |

## 5.9 FR-I 价格基准（资源中心，结构化轨道）

| 编号 | 功能点 | 描述 | 权限 | 优先级 |
| --- | --- | --- | --- | --- |
| FR-I-01 | 基准列表 | 地区 / 类型 / 名称关键字筛选；分页上限 200 条；类型输入带提示（人月费率/调整因子/生产率基准） | 登录 | P0 |
| FR-I-02 | CSV/XLSX 导入 | 表头 `region,item_type,name,value,unit,effective_year,source,notes`；**按（地区 × 生效年份）整表替换**（避免新旧基准混用）；返回导入数与被替换地区列表 | admin | P0 |
| FR-I-03 | 工具化消费 | 预算智能体经 MCP 工具 `query_price_baseline`（region/item_type/keyword/limit=50，空结果引导放宽条件）与 `list_price_types` 实时读取；**不进向量库** | 智能体（经 L2） | P0 |

## 5.10 FR-J MCP / 技能 Hub（资源中心）

| 编号 | 功能点 | 描述 | 权限 | 优先级 |
| --- | --- | --- | --- | --- |
| FR-J-01 | Hub 列表 | 浏览运行时注册的全部 MCP hub / 技能 hub | 登录 | P0 |
| FR-J-02 | 卡片浏览 | 关键字搜索 + 游标分页（每页 20）；卡片含名称/作者/描述/标签（前 3）/安装数/是否需配置（auth=inputs） | 登录 | P0 |
| FR-J-03 | 卡片详情 | 单卡片完整信息 | 登录 | P1 |
| FR-J-04 | 安装 MCP | 可自定义安装名 + 按 inputs_schema 动态生成配置表单（如 API Key）；**敏感值只存服务端配置，不出现在任何列表/详情**；安装进 sys:runtime 名下共享库，六阶段智能体均可调用 | admin | P0 |
| FR-J-05 | 安装技能 | 可自定义安装名，装入共享库 | admin | P0 |
| FR-J-06 | 共享库管理 | 已安装列表（启用状态徽章）；MCP 可启用/停用（PATCH enabled）；可移除（DELETE） | admin | P0 |
| FR-J-07 | 浏览/管理分权 | 浏览对所有登录用户开放；安装与管理仅 admin（L1 中继层做权限门） | 分权 | P0 |

## 5.11 FR-K 统计看板

| 编号 | 功能点 | 描述 | 权限 | 优先级 |
| --- | --- | --- | --- | --- |
| FR-K-01 | 总览指标卡 | 项目总数 / 进行中 / 审批通过率（通过÷已决定，附通过/退回/待审明细）/ 价格基准条目数（附地区数）/ 累计功能点阶段通过 | 登录（可见口径） | P0 |
| FR-K-02 | 项目状态分布 | 横向条形图（按状态计数） | 同上 | P1 |
| FR-K-03 | 阶段平均耗时 | 首轮运行创建 → 审批决定的平均小时数（分阶段条形） | 同上 | P1 |
| FR-K-04 | 阶段退回率 | returned/runs 百分比（分阶段条形） | 同上 | P1 |
| FR-K-05 | 阶段明细表 | 运行数/通过/退回/平均耗时/平均轮次/退回率完整数据 | 同上 | P0 |
| FR-K-06 | 口径分权 | admin 全平台；成员按可见项目 | 分权 | P0 |

## 5.12 FR-L 意见台账

| 编号 | 功能点 | 描述 | 权限 | 优先级 |
| --- | --- | --- | --- | --- |
| FR-L-01 | 意见聚合 | 全部可见项目的已决定审批意见（通过+退回），时间倒序，上限 200 条 | 登录（可见口径） | P0 |
| FR-L-02 | 三维筛选 | 项目 / 动作（通过/退回）/ 意见关键字 | 同上 | P0 |
| FR-L-03 | 台账字段 | 时间、项目、环节（阶段·第 N 轮 或"知识沉淀审阅"）、动作徽章、意见（两行截断）、审批人 | 同上 | P0 |

## 5.13 FR-M 追溯矩阵

| 编号 | 功能点 | 描述 | 权限 | 优先级 |
| --- | --- | --- | --- | --- |
| FR-M-01 | 汇总头 | UFP 总分、功能点工时合计、覆盖情况（N 条需求 · N 个功能点 · N 条用例） | 项目成员 | P0 |
| FR-M-02 | 功能点主表 | 编号/功能点/类别/复杂度/权重/工时/追溯需求（FR）/覆盖用例（TC，悬停见用例名） | 项目成员 | P0 |
| FR-M-03 | 需求清单 | 可折叠的 FR-xx 列表（编号+标题+摘要） | 项目成员 | P1 |
| FR-M-04 | 空态引导 | 无结构化数据时说明侧表机制与"跑一轮并审批通过即可看到" | 项目成员 | P2 |
| FR-M-05 | 数据口径 | 每阶段最新已批准轮；权重由平台按 NESMA 定（ILF=7/EIF=5/EI=4/EO=5/EQ=4） | — | P0 |

## 5.14 FR-N 项目档案与知识沉淀

| 编号 | 功能点 | 描述 | 权限 | 优先级 |
| --- | --- | --- | --- | --- |
| FR-N-01 | 项目档案查询 | 200 字内确定性摘要（规则生成，非 LLM），随每次审批通过刷新 | 项目成员 | P0 |
| FR-N-02 | 档案注入 | 档案作为每阶段 kickoff 的固定段（模型不可用不断链） | 系统内部 | P0 |
| FR-N-03 | 沉淀草稿生成 | 验收后异步调知识沉淀智能体（10 分钟超时；失败回退档案摘要） | 系统内部 | P1 |
| FR-N-04 | 沉淀审阅流 | consolidation 审批任务：通过 → 写入 owner 组 distill 库（无凭证降级存盘）；退回 → 附意见 | assignee | P1 |
| FR-N-05 | 沉淀列表 | 项目详情查看历史沉淀草稿 | 项目成员 | P2 |

## 5.15 FR-O 智能引擎层能力（运行时）

| 编号 | 功能点 | 描述 | 权限 | 优先级 |
| --- | --- | --- | --- | --- |
| FR-O-01 | 6+1 智能体托管 | 六个阶段智能体 + 知识沉淀智能体；定义由 seed.py 幂等播种（提示词漂移自动对齐） | 系统内部 | P0 |
| FR-O-02 | 会话生命周期 | 按需创建/查询/更新；会话与 stage_run 一一对应 | L1 经防腐层 | P0 |
| FR-O-03 | 工作区管理 | 目录正则钉死 `^(proj-\d+|test-run-\d+)$`；物理隔离 | 系统内部 | P0 |
| FR-O-04 | 记忆中间件 | AgenticMemoryMiddleware 智能体记忆；项目档案为跨阶段权威上下文 | 系统内部 | P1 |
| FR-O-05 | 默认 MCP 集 | playwright（npx stdio 浏览器自动化）、amap（可选，需 AMAP_API_KEY）、price-baseline（http://127.0.0.1:8100/mcp/price/） | 系统内部 | P0 |
| FR-O-06 | 技能目录 | testcases 阶段预装 7 个测试设计技能：等价类划分/边界值分析/判定表/错误推测/场景法/状态迁移/两两组合（pairwise） | 系统内部 | P1 |
| FR-O-07 | 子智能体模板 | explorer 子智能体（探索辅助） | 系统内部 | P2 |
| FR-O-08 | 三渠道接入 | 运行时暴露三渠道（API/…由 AgentScope 底座提供） | 系统内部 | P1 |
| FR-O-09 | 消息总线与锁 | RedisMessageBus 事件通道 + 分布式锁（多副本安全） | 系统内部 | P0 |
| FR-O-10 | 向量库 | Qdrant 内嵌，本地目录落盘（AS_QDRANT_PATH）；KB 检索走 embedding-3（2048 维） | 系统内部 | P0 |
| FR-O-11 | 唯一调用主体 | 运行时所有资源归属 `sys:runtime`；L1 以 X-User-ID: sys:runtime 调用 | 系统内部 | P0 |

---

# 6. 页面清单与交互规格

页面编号 P-01 ~ P-13。路由均相对前端应用根路径。

## P-01 登录 / 注册页（`/login`）

| 项 | 规格 |
| --- | --- |
| 权限 | 公开；已登录访问自动跳 `/projects` |
| 布局 | 居中单卡片，平台名 + 副标题 |
| 模式 | 登录 / 注册双模式切换（同一卡片内切换表单） |
| 登录表单 | 用户名 + 口令；无口令账号仅填用户名即可提交 |
| 注册表单 | 用户名（正则即时提示）+ 口令（8–128，可空 = 无口令账号）+ 显示名（可选） |
| 成功行为 | 保存 token 到 localStorage（`platform_token`），跳转 `/projects` |
| 失败反馈 | 401 口令错误 / 409 用户名重复 / 422 格式非法，行内/Toast 提示 |

## P-02 全局布局（PlatformLayout，`/` 下所有业务路由共用）

| 项 | 规格 |
| --- | --- |
| 权限 | RequireAuth 守卫，未认证跳 `/login` |
| 结构 | 左侧固定导航 + 右侧内容区（内容区独立滚动） |
| 导航分组 1 工作台区 | 我的项目、审批中心（**5 秒轮询角标**显示待办数）、统计看板、意见台账、组织管理（仅 admin 渲染） |
| 导航分组 2 资源中心区 | 知识库、MCP Hub、技能 Hub、价格基准 |
| 用户卡片 | 底部显示当前用户（显示名/角色），「退出」清除 token 回登录 |
| 数据层 | TanStack Query 全局 401 拦截 → 清 token → 跳登录 |

## P-03 我的项目（`/projects`）

| 项 | 规格 |
| --- | --- |
| 权限 | 登录；admin 见全平台，成员见 owner ∪ 成员 |
| 布局 | 标题行 + 「新建项目」按钮 + 项目卡片网格 |
| 卡片内容 | 项目名、状态徽章、创建时间、六阶段**迷你进度点**（近似态：current_stage 前全绿）、进入详情 |
| 新建对话框 | 名称（2–200 字符，唯一必填项）；成功后列表刷新并可直接进入 |
| 空态 | 无项目时引导新建 |
| 交互 | 点卡片 → `/projects/:id` |

## P-04 项目详情（`/projects/:projectId`，六卡片纵排）

| 卡片 | 内容与交互 |
| --- | --- |
| ① 项目生命周期 | 六站 **StageTimeline**：approved（实心✓）/ in_progress（旋转圈）/ under_review（琥珀圈）/ available（Play 图标，可点选聚焦，开启按钮仅对聚焦的 available 阶段显示）/ locked（禁用）；下方为聚焦阶段的**各轮运行列表**（轮次号、状态徽章、「工作台」或「查看」链接——in_progress 进工作台，其余只读查看）；默认聚焦逻辑：进行中 → 可开启下一站 → 最近运行 |
| ② 进度甘特 | StageGantt：每阶段一条横条（首轮创建 → 审批决定；进行中浅色画到当前时刻），4 条等距日期刻度细网格，条尾标"N 轮 · 退回 M · 进行中"；悬停见完整起止时间 |
| ③ 功能点与追溯 | TraceMatrix 组件（见 FR-M）：UFP/工时合计/覆盖数 + 功能点主表（悬停覆盖用例看用例名）+ 可折叠需求清单；空态说明侧表机制 |
| ④ 知识库绑定 | owner/admin 可操作：选库 + 生效阶段（可选空 = 全阶段）→ 绑定；已绑定列表可解绑；409 重复提示。非 owner 只读展示 |
| ⑤ 项目成员 | 成员列表（用户名/显示名/角色徽章）；owner 可添加（选已注册用户 + 五种项目角色）与移除（移除时提示"N 个在途审批已改道给负责人"）；用户不存在 404 / 已是成员 409 |
| ⑥ 待我审批 | 当前用户名下该项目的 PENDING 任务快捷列表，点击进审批对话框 |

## P-05 智能体工作台（`/projects/:projectId/workbench/:runId`）

三栏布局，栏宽可拖拽调整：

**左栏（阶段上下文，窄）**
- 返回项目详情链接；
- 项目名、阶段名、第 N 轮、run 状态徽章；
- 六阶段进度点（本 run 所属阶段高亮）；
- 本阶段生效的知识库 chips（来自项目绑定 × 阶段匹配）。

**中栏（对话流）**
- 消息列表：用户/智能体消息分侧渲染，工具调用与产物卡片内联展示；
- **确认条（微观 HITL）**：会话 awaiting_permission 时在流内渲染——逐个工具「允许 / 拒绝」+「全部允许」（后续编辑自动放行）+「中止本轮」；
- **只读横幅**：run 非 in_progress（待审/已通过/已退回）时置顶提示，输入区禁用；
- 输入区：附件按钮（chat-upload）+ 多行文本（Enter 发送）+ 发送按钮；
- run 无历史消息时显示醒目「**开始**」按钮（发送固定语"请开始本阶段工作。"触发 kickoff）；
- 停泊中发送 → 409，提示先处理确认条。

**右栏（产物与文件）**
- **提交产物送审卡**：产物标题输入 + 工作区文件下拉（选中即预览）；三个提交入口——「提交选中文件」（submit-file）/「提交最新回答」（submit-latest 兜底）/ 手写内容提交（submit）；
- **工作区文件预览**：文件列表点击预览，Markdown 渲染或 HTML iframe（sandbox 隔离）；
- **产物版本列表**：本 run 全部版本，点击进预览卡；
- **预览卡**：Markdown 渲染；「导出 Word / 导出 Excel」按钮（服务端转换下载）。

**轮询策略**：is_running 或存在 asking 工具调用 → 1500ms；否则 4000ms。

## P-06 审批中心（`/approvals`）

| 项 | 规格 |
| --- | --- |
| 权限 | 登录；仅显示 assignee=当前用户的任务 |
| 布局 | 收件箱列表（5s 轮询保持新鲜） |
| 条目 | 项目名、环节（阶段 · 第 N 轮 / 知识沉淀审阅）、状态、提交时间；沉淀审阅任务附草稿开头预览（draft_head） |
| 审批对话框（ApprovalDecideDialog） | ① 产物内容预览（优先）；②「查看完整对话」只读链接（跳工作台只读）；③ 通过 → 确认提交；④ 退回 → **意见必填**（空则禁用提交按钮） |
| 决定后 | 列表刷新；通过方触发流程推进（用户无感，回到项目详情可见新状态） |

## P-07 统计看板（`/stats`）

| 项 | 规格 |
| --- | --- |
| 权限 | 登录；admin 全平台口径，成员可见项目口径（页头注明） |
| 指标卡行 | 项目总数 / 进行中 / 审批通过率（附 通过/退回/待审）/ 价格基准条目（附地区数）/ 累计功能点阶段通过 |
| 图表 1 | 项目状态分布横向条形（单一主色，值标条尾） |
| 图表 2 | 各阶段平均耗时条形 + 阶段退回率条形（同卡上下两段） |
| 阶段明细表 | 阶段/运行数/通过/退回/平均耗时/平均轮次/退回率（与图表同源） |
| 空态 | 无项目 / 无已通过运行时给出说明文案 |

## P-08 意见台账（`/feedback`）

| 项 | 规格 |
| --- | --- |
| 权限 | 登录；可见口径同统计 |
| 筛选栏 | 项目下拉（全部/指定）+ 动作下拉（全部/通过/退回）+ 意见关键字 → 「筛选」；有条件时显示「清除」 |
| 台账表 | 时间（MM-DD HH:mm）、项目（截断+悬停全文）、环节（阶段 · 第 N 轮 / 知识沉淀审阅）、动作徽章（通过=主色 / 退回=红）、意见（两行截断保留换行）、审批人 |
| 排序与上限 | 时间倒序，最多 200 条 |
| 空态 | "还没有已决定并留下意见的审批。" |

## P-09 组织管理（`/org`，仅 admin）

| 区块 | 内容与交互 |
| --- | --- |
| 用户表 | 显示名（@用户名）、角色徽章（管理员/成员）、所属小组（顿号连接/未分组）、状态（正常/已停用红徽章）、「调整」按钮 |
| 调整用户对话框 | 显示名输入 + 平台角色下拉 + 启用开关 + 小组勾选（整体替换）；对话框内注明"不能降级或停用自己的账号"；保存 = PATCH 用户 + PUT 小组两次接口 |
| 小组卡 | 新建表单（名称唯一）；小组行：名称 + 成员数（前端聚合）+ 改名（对话框）+ 删除（有成员/有授权时 409 错误提示） |
| 非管理员 | 页面渲染"组织管理仅管理员可见"提示 |

## P-10 知识库（`/resources/kb`）

| 项 | 规格 |
| --- | --- |
| 布局 | 左（272px 库列表）+ 右（库详情）双栏 |
| 库列表 | 名称 + 类型徽章（行业规范库/价格基准库/案例库/模板库/沉淀库）+ 未接入标记；admin 有「新建」按钮；成员空态提示"你所在的小组还没有被授权任何知识库" |
| 库详情头 | 名称 + 类型徽章 + 描述；admin 操作：组授权 / 删除（红色，二次确认对话框注明"运行时侧文档与向量一并删除，不可撤销"） |
| 未接入提示条 | 琥珀色：说明缺向量化凭证，可维护授权与绑定，上传与检索待管理员注册 openai 类型凭证后开放 |
| 语义检索卡 | 查询输入 + 检索按钮；命中片段卡片列表；无命中文案 |
| 文档卡 | 文档数 + 「上传文档」；文档行：文件名 + 状态徽章（已就绪/排队中/处理中/处理失败红）；15s 轮询刷新状态 |
| 新建库对话框 | 名称（≥2 字）+ 类型下拉（五类）+ 描述（可选）；说明"创建后由管理员在组授权里把库授权给部门小组，项目再按阶段绑定使用" |
| 组授权对话框 | 每小组一行 + 权限下拉（无权限/只读/读写）；整体替换式保存；注明"写自动包含读；未授权的小组及其成员看不到该库" |

## P-11 MCP Hub（`/resources/mcp`）

| 项 | 规格 |
| --- | --- |
| 布局 | 顶部说明 + 「已安装」共享库区 + hub 浏览区 |
| 已安装区 | 每行：名称 + 启用徽章 + 描述/标签；admin 操作：启用/停用切换（PATCH enabled）+ 移除（DELETE）；成员只读 |
| hub 浏览区 | 多 hub 时胶囊切换；关键字搜索；卡片网格（名称/作者/描述 3 行/标签前 3/安装数/"需配置"徽章）；「加载更多」游标分页（每页 20） |
| 安装对话框 | 安装名（可选，默认卡片名）+ 按 inputs_schema 动态渲染的配置项表单；注明"填写的内容（如 API Key）只保存在服务端配置里，不会出现在任何列表或详情中" |
| 权限 | 安装按钮仅 admin 可见 |

## P-12 技能 Hub（`/resources/skills`）

与 P-11 同构（HubBrowser kind=skill），差异：安装对话框仅需可选安装名（无 inputs 表单）；共享库无启用/停用切换（技能直接移除）。

## P-13 价格基准（`/resources/price`）

| 项 | 规格 |
| --- | --- |
| 布局 | 标题 + admin「导入 CSV / XLSX」按钮 + 筛选栏 + 数据表 |
| 筛选 | 地区（如"北京"）/ 类型（datalist 提示：人月费率/调整因子/生产率基准）/ 名称关键字 → 筛选/清除 |
| 数据表 | 地区/类型/名称（附备注）/ 基准值（千分位 + 单位）/ 生效年份/来源（截断悬停全文）；上限 200 条 |
| 导入 | 选择文件即传；成功 Toast："导入 N 条基准（整表替换：地区 1、地区 2）" |
| 页脚说明 | 表头要求 `region,item_type,name,value,unit,effective_year,source,notes`；同（地区，生效年份）旧数据整组替换 |

---

# 7. 接口清单

## 7.1 通用约定

| 项 | 约定 |
| --- | --- |
| 基础前缀 | `/api`（前端经 Vite 代理转发至 L1 `http://<host>:8100`） |
| 认证 | `Authorization: Bearer <JWT>`；除 `/api/auth/register`、`/api/auth/login`、`/api/health` 外全部要求 |
| 数据格式 | JSON（上传类接口 multipart/form-data；导出类返回二进制流） |
| 错误响应 | FastAPI 标准结构 `{"detail": "..."}`；校验错误 422 |
| 通用错误码 | 401 未认证/令牌失效；403 无权限；404 资源不存在或不可见；409 业务冲突；413/415 上传超限/类型不支持；422 参数校验失败；503 上游运行时不可用 |

## 7.2 接口总表（65 个 REST 路由 + 2 个 MCP 工具 + 1 组内部运行时调用）

| # | 方法 | 路径 | 权限 | 摘要 |
| --- | --- | --- | --- | --- |
| 1 | POST | /api/auth/register | 公开 | 自助注册 |
| 2 | POST | /api/auth/login | 公开 | 登录换令牌 |
| 3 | GET | /api/users/me | 登录 | 当前用户信息 |
| 4 | GET | /api/admin/users | admin | 用户列表 |
| 5 | PATCH | /api/admin/users/{user_id} | admin | 调整用户（显示名/角色/启用） |
| 6 | PUT | /api/admin/users/{user_id}/groups | admin | 整体替换用户所属小组 |
| 7 | POST | /api/groups | admin | 新建小组 |
| 8 | PATCH | /api/groups/{group_id} | admin | 小组改名 |
| 9 | DELETE | /api/groups/{group_id} | admin | 删除小组 |
| 10 | GET | /api/groups | admin | 小组列表（含成员投影） |
| 11 | POST | /api/projects | 登录 | 创建项目 |
| 12 | GET | /api/projects | 登录 | 项目列表（可见性过滤） |
| 13 | GET | /api/projects/{project_id} | 项目成员 | 项目详情 |
| 14 | GET | /api/projects/{project_id}/members | 项目成员 | 成员列表 |
| 15 | POST | /api/projects/{project_id}/members | owner | 添加成员 |
| 16 | DELETE | /api/projects/{project_id}/members/{user_id} | owner | 移除成员（审批改道） |
| 17 | GET | /api/projects/{project_id}/stage-runs | 项目成员 | 全部阶段运行 |
| 18 | POST | /api/projects/{project_id}/stages/{stage}/start | 项目成员 | 开启阶段运行 |
| 19 | GET | /api/projects/{project_id}/archive | 项目成员 | 项目档案摘要 |
| 20 | GET | /api/projects/{project_id}/consolidations | 项目成员 | 沉淀草稿列表 |
| 21 | POST | /api/stage-runs/{run_id}/submit | 项目成员 | 手写提交产物 |
| 22 | POST | /api/stage-runs/{run_id}/submit-latest | 项目成员 | 提交最新回答 |
| 23 | POST | /api/stage-runs/{run_id}/submit-file | 项目成员 | 提交工作区文件 |
| 24 | GET | /api/stage-runs/{run_id}/artifacts | 项目成员 | 产物版本列表 |
| 25 | GET | /api/stage-runs/{run_id}/artifacts/{artifact_id} | 项目成员 | 产物预览 |
| 26 | GET | /api/stage-runs/{run_id}/artifacts/{artifact_id}/export | 项目成员 | 导出 docx/xlsx |
| 27 | POST | /api/stage-runs/{run_id}/chat | 项目成员 | 发送对话消息 |
| 28 | POST | /api/stage-runs/{run_id}/chat-upload | 项目成员 | 附件上传对话 |
| 29 | POST | /api/stage-runs/{run_id}/confirm | 项目成员 | 工具调用确认 |
| 30 | POST | /api/stage-runs/{run_id}/interrupt | 项目成员 | 中止本轮 |
| 31 | GET | /api/stage-runs/{run_id}/messages | 项目成员 | 消息轮询 |
| 32 | GET | /api/stage-runs/{run_id}/workspace-files | 项目成员 | 工作区文件列表 |
| 33 | GET | /api/stage-runs/{run_id}/workspace-file | 项目成员 | 工作区文件预览 |
| 34 | GET | /api/approvals/pending | 登录 | 我的待办审批 |
| 35 | POST | /api/approvals/{task_id}/decide | assignee | 审批决定 |
| 36 | GET | /api/kbs | 登录（组过滤） | 知识库列表 |
| 37 | POST | /api/kbs | admin | 新建知识库 |
| 38 | DELETE | /api/kbs/{kb_id} | admin | 删除知识库 |
| 39 | PUT | /api/kbs/{kb_id}/grants | admin | 组授权整体替换 |
| 40 | GET | /api/kbs/{kb_id}/documents | 库 read 组 | 文档列表 |
| 41 | POST | /api/kbs/{kb_id}/documents | 库 write 组 | 上传文档 |
| 42 | POST | /api/kbs/{kb_id}/search | 库 read 组 | 语义检索 |
| 43 | GET | /api/projects/{project_id}/kb-links | owner/admin | 项目绑定列表 |
| 44 | POST | /api/projects/{project_id}/kb-links | owner/admin | 绑定知识库 |
| 45 | DELETE | /api/projects/{project_id}/kb-links/{link_id} | owner/admin | 解绑 |
| 46 | GET | /api/price-items | 登录 | 价格基准列表 |
| 47 | POST | /api/admin/price-items/import | admin | 导入 CSV/XLSX |
| 48 | GET | /api/hubs/mcp | 登录 | MCP hub 列表 |
| 49 | GET | /api/hubs/mcp/{hub_id}/cards | 登录 | MCP 卡片分页 |
| 50 | GET | /api/hubs/mcp/{hub_id}/cards/{card_id} | 登录 | MCP 卡片详情 |
| 51 | POST | /api/hubs/mcp/{hub_id}/cards/{card_id}/install | admin | 安装 MCP |
| 52 | GET | /api/hubs/skill | 登录 | 技能 hub 列表 |
| 53 | GET | /api/hubs/skill/{hub_id}/cards | 登录 | 技能卡片分页 |
| 54 | GET | /api/hubs/skill/{hub_id}/cards/{card_id} | 登录 | 技能卡片详情 |
| 55 | POST | /api/hubs/skill/{hub_id}/cards/{card_id}/install | admin | 安装技能 |
| 56 | GET | /api/mcp-library | 登录 | 已安装 MCP 共享库 |
| 57 | PATCH | /api/mcp-library/{mcp_id} | admin | 启用/停用 MCP |
| 58 | DELETE | /api/mcp-library/{mcp_id} | admin | 移除 MCP |
| 59 | GET | /api/skill-library | 登录 | 已安装技能共享库 |
| 60 | GET | /api/skill-library/{skill_id} | 登录 | 技能库条目详情 |
| 61 | DELETE | /api/skill-library/{skill_id} | admin | 移除技能 |
| 62 | GET | /api/stats | 登录 | 统计看板数据 |
| 63 | GET | /api/feedback | 登录 | 意见台账 |
| 64 | GET | /api/projects/{project_id}/trace | 项目成员 | 追溯矩阵 |
| 65 | GET | /api/health | 公开 | 健康检查 |
| 工具 | MCP | /api/mcp/price/（query_price_baseline / list_price_types） | 智能体（经 L2） | 价格基准工具服务 |
| 内部 | — | L1→L2 运行时调用（见 7.13） | sys:runtime | 会话/消息/HITL/工作区/KB |

## 7.3 认证与账号（#1–#3）

### #1 POST /api/auth/register — 自助注册

- **请求**：`{ "username": "zhang.san", "password": "string|null", "display_name": "string|null" }`
  - username：必填，正则 `^[A-Za-z0-9_.-]+$`，2–64 字符；
  - password：8–128 字符，**可空**（空 = 无口令账号）；
  - display_name：可空。
- **响应** 201：`{ "token": "<JWT>", "user": UserOut }`（UserOut = `{id, username, display_name, role, groups:[{id,name}]}`）
- **错误**：409 用户名已存在；422 用户名/口令格式非法。
- **规则**：自动加入 `default` 组；默认角色 MEMBER；注册即登录。

### #2 POST /api/auth/login — 登录

- **请求**：`{ "username": "string", "password": "string|null" }`
- **响应** 200：`{ "token": "<JWT>", "user": UserOut }`
- **错误**：401 口令错误或账号停用。
- **规则**：password_hash 为空的账号凭用户名直登；JWT 有效期 720 分钟。

### #3 GET /api/users/me — 当前用户

- **请求**：Bearer 头。
- **响应** 200：UserOut（含 groups，驱动前端 admin 判定与 KB 可见性）。
- **错误**：401。

## 7.4 组织管理（#4–#10）

### #4 GET /api/admin/users — 用户列表（admin）

- **响应** 200：`AdminUserOut[] = [{id, username, display_name, role, is_active, groups:[{id,name}]}]`
- **错误**：403 非 admin。

### #5 PATCH /api/admin/users/{user_id} — 调整用户（admin）

- **请求**：`{ "display_name"?: "string", "role"?: "admin|member", "is_active"?: bool }`（均可选，部分更新）
- **响应** 200：AdminUserOut。
- **错误**：400 对自己降级角色或停用自己；404 用户不存在；403 非 admin。
- **规则**：仅此三字段可改；用户名不可改。

### #6 PUT /api/admin/users/{user_id}/groups — 替换所属小组（admin）

- **请求**：`{ "group_ids": [1, 2] }`（全量替换语义）
- **响应** 200：AdminUserOut（groups 已更新）。
- **错误**：404 用户/小组不存在；403。
- **规则**：替换后即时生效于知识库可见性（前端同步失效 kbs 查询缓存）。

### #7 POST /api/groups — 新建小组（admin）

- **请求**：`{ "name": "string" }`
- **响应** 201：`{id, name, created_at}`。
- **错误**：409 重名。

### #8 PATCH /api/groups/{group_id} — 小组改名（admin）

- **请求**：`{ "name": "string" }`
- **响应** 200：GroupOut。**错误**：404；409 重名。

### #9 DELETE /api/groups/{group_id} — 删除小组（admin）

- **响应** 204。**错误**：409 小组仍有成员或仍挂有知识库授权。

### #10 GET /api/groups — 小组列表（admin）

- **响应** 200：`GroupOut[]`（含成员投影，供授权对话框与组织管理页使用）。

## 7.5 项目管理（#11–#20）

### #11 POST /api/projects — 创建项目

- **请求**：`{ "name": "string(2–200)" }`（仅名称，无描述字段）
- **响应** 201：ProjectOut `{id, name, status, current_stage, owner_user_id, created_at}`。
- **规则**：创建者 = owner；自动写入 initiator 成员记录；current_stage 初始 `none`；项目初始 draft。

### #12 GET /api/projects — 项目列表

- **响应** 200：ProjectOut[]。
- **规则**：成员可见自己 owner ∪ 成员的项目；admin 返回全平台。

### #13 GET /api/projects/{project_id} — 项目详情

- **响应** 200：ProjectOut。**错误**：404 不存在或不可见。

### #14 GET /api/projects/{project_id}/members — 成员列表

- **响应** 200：MemberOut[]（用户标识 + 项目角色）。

### #15 POST /api/projects/{project_id}/members — 添加成员（owner）

- **请求**：`{ "username": "string(2–64)", "role": "manager|member|approver|observer" }`（**按用户名**添加；initiator 保留给 owner，不可选）
- **响应** 201：MemberOut `{id, user_id, username, display_name, role, created_at}`。
- **错误**：403 非 owner；404 用户未注册；409 已是成员。

### #16 DELETE /api/projects/{project_id}/members/{user_id} — 移除成员（owner）

- **响应** 200：`{ "reassigned_tasks": int }`（该成员在途 PENDING 审批改道给 owner 的数量）。
- **错误**：403 非 owner；404。
- **规则**：审批改道保证流程不因成员离开而卡死；前端以改道数做提示。

### #17 GET /api/projects/{project_id}/stage-runs — 阶段运行列表

- **响应** 200：StageRunOut[] `{id, project_id, stage, round, status, session_id, created_at, decided_at, warning?}`（workspace_id 不外露）。
- **规则**：含全部轮次；decided_at 供甘特图与统计口径（首轮创建 → 决定）。

### #18 POST /api/projects/{project_id}/stages/{stage}/start — 开启阶段

- **请求**：路径参数 stage ∈ `requirement|prototype|budget|testcases|testing|acceptance`。
- **响应** 201：StageRunOut（in_progress，round = 同阶段历史运行数 + 1）。
- **错误**：409 三重守卫任一命中（① 非当前应开启阶段；② 同阶段已有活跃运行；③ 该阶段已 approved）。
- **规则**：纯数据库操作，不触碰运行时；会话在首条消息时懒创建。

### #19 GET /api/projects/{project_id}/archive — 项目档案

- **响应** 200：`{ "summary": "string(≤200字)", "generated_at": "datetime" }`。
- **规则**：确定性规则摘要；随每次阶段审批通过刷新。

### #20 GET /api/projects/{project_id}/consolidations — 沉淀草稿列表

- **响应** 200：ConsolidationOut[]（草稿内容 + 关联审批任务状态 + 时间）。

---

## 7.6 阶段运行：提交与产物（#21–#26）

### #21 POST /api/stage-runs/{run_id}/submit — 手写提交

- **请求**：`{ "title": "string(≤200)", "content": "string" }`（Markdown）。
- **响应** 201：ArtifactOut `{id, version_no, title, format, storage_path}`。
- **错误**：403 非项目成员；404 run 不存在；409 run 非 in_progress。
- **规则**：产物落盘 `{artifact_dir}/{project_id}/{stage}/run{id}-v{n}.md`；version_no 同 run 递增；run → under_review；生成 kind=stage 审批任务。

### #22 POST /api/stage-runs/{run_id}/submit-latest — 提交最新回答

- **请求**：无 body。
- **响应** 201：ArtifactOut。
- **规则**：取运行时会话最后一条 assistant 文本消息为产物内容（标题自动生成）；同样走版本链与状态流转。

### #23 POST /api/stage-runs/{run_id}/submit-file — 提交工作区文件

- **请求**：`{ "path": "reports/prd.md" }`（相对工作区根）。
- **响应** 201：ArtifactOut。
- **错误**：400 路径非法（含 `../`、绝对路径、反斜杠）或扩展名不在白名单 `.md/.html/.txt/.csv`；404 文件不存在。
- **规则**：内容复制入产物版本链。

### #24 GET /api/stage-runs/{run_id}/artifacts — 版本列表

- **响应** 200：ArtifactOut[]（按 version_no 排序）。

### #25 GET /api/stage-runs/{run_id}/artifacts/{artifact_id} — 产物预览

- **响应** 200：ArtifactOut + `content`（Markdown 文本）。

### #26 GET /api/stage-runs/{run_id}/artifacts/{artifact_id}/export — 导出

- **请求**：查询参数 `fmt=docx|xlsx`。
- **响应** 200：`StreamingResponse` 二进制（Content-Type 对应 Word/Excel；文件名含产物标题）。
- **错误**：400 fmt 非法或产物格式非 md。
- **规则**：docx——python-docx 渲染标题层级/加粗/行内码/链接/列表/表格/代码块/引用/分割线，正文微软雅黑；xlsx——每个 Markdown 表格一个工作表（按就近标题命名），附说明页，冻结首行，CJK 列宽自适应。

## 7.7 阶段运行：对话与 HITL（#27–#33）

### #27 POST /api/stage-runs/{run_id}/chat — 发送消息

- **请求**：`{ "content": "string(1–20000)" }`。
- **响应** 200：`{ "message": {...}, "is_running": bool }`（语义：消息已受理）。
- **错误**：403 非项目成员；404；409 run 非 in_progress **或会话处于 awaiting_permission 停泊**；422 长度越界；503 运行时不可达（多副本轮询后仍失败）。
- **内部流程**（`_relay_chat` 共用尾）：
  1. 会话懒创建（ensure_stage_session：绑 workspace + 模型 + KB + 阶段技能）；
  2. 状态检查（awaiting → 409）；
  3. **首条消息注入 kickoff**（见 4.4.2）；
  4. 模型配置 PATCH 自愈（409 容忍）；
  5. KB 挂载 PATCH 自愈（409 容忍）；
  6. `send_message(speaker=当前用户 display_name)` 转发运行时。

### #28 POST /api/stage-runs/{run_id}/chat-upload — 附件对话

- **请求**：multipart `file`。
- **响应** 200：同 #27。
- **转写规则**（按类型）：
  - 文本类 → 内联文本（≤512KB，超限 413）；
  - docx → Markdown；
  - xlsx → Markdown 管道表（每工作表 500 行截断）；
  - 图片/PDF → base64 DataBlock 多模态块；
  - 总上限 8MB（413）；不支持类型 415。
- **错误**：同 #27。

### #29 POST /api/stage-runs/{run_id}/confirm — 工具确认

- **请求**：`{ "confirmed": bool, "tool_call_ids"?: [string], "allow_all"?: bool }`
  - confirmed=false → 拒绝；
  - tool_call_ids 缺省/空数组 → 对全部待确认调用生效；
  - allow_all=true → 本次放行并升级为 accept_edits 策略（后续编辑自动放行）。
- **响应** 200：受理结果。
- **错误**：409 会话不处于 awaiting_permission（预检）；404；403。
- **内部**：向后扫描消息中 asking 块确定待确认清单 → `confirm_tool_calls`（USER_CONFIRM_RESULT）。

### #30 POST /api/stage-runs/{run_id}/interrupt — 中止本轮

- **请求**：无 body。
- **响应** 200：受理结果（运行时 interrupt，智能体以停泊回复收尾）。

### #31 GET /api/stage-runs/{run_id}/messages — 消息轮询

- **请求**：查询参数 `cursor`（增量游标，可空）。
- **响应** 200：`{ "messages": Msg[], "is_running": bool, "has_more": bool, "event_cursor": "string|null" }`
  - is_running 驱动前端轮询节奏（1500ms/4000ms）。
- **规则**：Msg 含角色、文本、工具调用/结果块、时间戳；游标支持增量拉取。

### #32 GET /api/stage-runs/{run_id}/workspace-files — 工作区文件列表

- **响应** 200：WorkspaceFileOut[] `{path, name, size_bytes}`。
- **规则**：仅根目录 + 一级子目录；条目上限 100。

### #33 GET /api/stage-runs/{run_id}/workspace-file — 工作区文件预览

- **请求**：查询参数 `path`。
- **响应** 200：文件内容（文本；前端 Markdown 渲染或 HTML iframe sandbox）。
- **错误**：400 非法路径；404 不存在。

## 7.8 审批（#34–#35）

### #34 GET /api/approvals/pending — 待办收件箱

- **响应** 200：ApprovalOut[] `{id, kind: "stage"|"consolidation", stage_run_id?, project_id, project_name, stage?, run_round?, run_status?, status, comment?, draft_head?}`
  - draft_head = 沉淀审阅任务的草稿开头预览（仅 kind=consolidation 携带）。
- **规则**：仅 assignee = 当前用户的 PENDING 任务；跨项目聚合；前端 5s 轮询。

### #35 POST /api/approvals/{task_id}/decide — 审批决定

- **请求**：`{ "action": "approve|return", "comment"?: "string" }`
- **响应** 200：决定结果（含新阶段/新状态提示信息）。
- **错误**：403 非该任务 assignee；400 action=return 而 comment 为空；404 任务不存在或已决定。
- **内部（flow.decide）**：
  - approve（kind=stage）：run → approved；推进 current_stage（acceptance 通过 → 项目 accepted）；刷新项目档案；ingest_trace_tables 收割侧表；accepted 后异步触发知识沉淀（生成 kind=consolidation 任务）；
  - approve（kind=consolidation）：沉淀稿写入 owner 组 distill 库（无凭证降级存盘）；
  - return：run → returned（保留历史）；comment 必填并注入下轮 kickoff。

## 7.9 知识库（#36–#45）

### #36 GET /api/kbs — 库列表

- **响应** 200：KbOut[] `{id, name, kb_type, description, agentscope_kb_id|null, owner_group_id, grants:[{group_id, group_name, level}]}`。
- **规则**：普通用户 = 所在小组被授权的库；admin = 全部库 + 授权完整投影。

### #37 POST /api/kbs — 新建库（admin）

- **请求**：`{ "name": "string", "kb_type": "spec|price|case|template|distill", "description"?: "string" }`
- **响应** 201：KbOut（agentscope_kb_id 已回填）。
- **错误**：503 运行时建库失败（**零业务库落盘**，不留孤儿记录）。
- **规则**：先经运行时创建向量库，成功后落业务库。

### #38 DELETE /api/kbs/{kb_id} — 删除库（admin）

- **响应** 204。
- **规则**：级联删除 kb_grants 与 project_kb_links；运行时侧文档与向量一并删除。

### #39 PUT /api/kbs/{kb_id}/grants — 组授权（admin）

- **请求**：`{ "grants": [{ "group_id": int, "level": "read|write" }] }`（整体替换）
- **响应** 200：KbOut（新授权投影）。
- **规则**：write 蕴含 read；空数组 = 清空授权（仅 admin 可见）。

### #40 GET /api/kbs/{kb_id}/documents — 文档列表（read 组）

- **响应** 200：KbDocOut[] `{document_id, filename, status: "pending|processing|ready|failed"}`。

### #41 POST /api/kbs/{kb_id}/documents — 上传文档（write 组）

- **请求**：multipart `file`（≤50MB）。
- **响应** 201：KbDocOut（status 初始 pending/processing，向量化异步）。
- **错误**：403 无 write 授权；413 超限；503 运行时不可用。

### #42 POST /api/kbs/{kb_id}/search — 语义检索（read 组）

- **请求**：`{ "query": "string", "top_k"?: int(1–20, 默认 5) }`
- **响应** 200：`{ "results": [{ "content"|"text": "string" }] }`（命中片段列表）。
- **规则**：先授权过滤后检索（authorization-aware RAG）；embedding-3 2048 维。

### #43 GET /api/projects/{project_id}/kb-links — 绑定列表（owner/admin）

- **响应** 200：LinkOut[] `{id, project_id, kb_id, kb_name, stage|null}`。

### #44 POST /api/projects/{project_id}/kb-links — 绑定（owner/admin）

- **请求**：`{ "kb_id": int, "stage"?: "requirement|...|acceptance" }`（stage 空 = 全阶段生效）
- **响应** 201：LinkOut。**错误**：409 重复绑定；403。

### #45 DELETE /api/projects/{project_id}/kb-links/{link_id} — 解绑（owner/admin）

- **响应** 204。**规则**：即时影响工作台 KB chips 与会话挂载（自愈 PATCH 会移除）。

## 7.10 价格基准（#46–#47）

### #46 GET /api/price-items — 基准列表

- **请求**：查询参数 `region?`、`item_type?`、`keyword?`、`limit`（默认/上限 200）。
- **响应** 200：PriceItemOut[] `{id, region, item_type, name, value, unit, effective_year, source, notes}`。

### #47 POST /api/admin/price-items/import — 导入（admin）

- **请求**：multipart `file`（.csv 或 .xlsx）。
  - 表头（CSV 首行）：`region,item_type,name,value,unit,effective_year,source,notes`。
- **响应** 200：`{ "imported": int, "replaced_regions": [string] }`。
- **规则**：按（region × effective_year）**整表替换**（防新旧基准混用）；替换地区列表回传前端提示。

## 7.11 MCP / 技能 Hub（#48–#61）

全部路由经 L1 中继至运行时（防腐层转发，凭证投影）。

### 浏览（登录即可）

| # | 接口 | 请求 | 响应 |
| --- | --- | --- | --- |
| 48 | GET /api/hubs/mcp | — | hub 列表 `[{hub_id, display_name, description}]` |
| 49 | GET /api/hubs/mcp/{hub_id}/cards | `q?`、`cursor?`、`limit`(20) | `{cards: [{id, name, author, description, tags, installs, auth: "inputs"|…, inputs_schema}], next_cursor}` |
| 50 | GET /api/hubs/mcp/{hub_id}/cards/{card_id} | — | 单卡片完整信息 |
| 52 | GET /api/hubs/skill | — | 技能 hub 列表 |
| 53 | GET /api/hubs/skill/{hub_id}/cards | 同 49 | 同构 |
| 54 | GET /api/hubs/skill/{hub_id}/cards/{card_id} | — | 单卡片 |
| 56 | GET /api/mcp-library | — | `[{id, name, display_name, description, tags, enabled}]` |
| 59 | GET /api/skill-library | — | 已安装技能列表（同构） |
| 60 | GET /api/skill-library/{skill_id} | — | 技能条目详情 |

### 管理与安装（admin）

| # | 接口 | 请求 | 响应 | 规则 |
| --- | --- | --- | --- | --- |
| 51 | POST /api/hubs/mcp/{hub_id}/cards/{card_id}/install | `{ "name"?: string, "inputs"?: {key: value} }` | 安装后的库条目 | inputs 按 inputs_schema 填写（如 API Key）；敏感值仅存服务端配置，任何列表/详情不回显；装进 sys:runtime 共享库 |
| 55 | POST /api/hubs/skill/{hub_id}/cards/{card_id}/install | `{ "name"?: string }` | 库条目 | 同上（无 inputs） |
| 57 | PATCH /api/mcp-library/{mcp_id} | `{ "enabled": bool }` | 库条目 | 启用/停用（停用后智能体不可见） |
| 58 | DELETE /api/mcp-library/{mcp_id} | — | 204 | 从共享库移除 |
| 61 | DELETE /api/skill-library/{skill_id} | — | 204 | 移除技能 |

- **错误**：403 非 admin（浏览类无此错误）；404 hub/卡片不存在；503 运行时不可用。

## 7.12 统计 / 台账 / 追溯 / 健康（#62–#65）

### #62 GET /api/stats — 统计看板

- **响应** 200：
```json
{
  "projects_total": 12,
  "projects_by_status": { "draft": 1, "active": 7, "accepted": 3, "archived": 1 },
  "stages": [
    { "stage": "requirement", "runs": 9, "approved": 8, "returned": 1,
      "avg_hours": 5.2, "avg_rounds": 1.1, "return_rate": 0.111 }
  ],
  "approvals": { "approved": 40, "returned": 6, "pending": 2 },
  "price": { "items": 320, "regions": 8, "by_type": { "人月费率": 24 } }
}
```
- **口径**：可见项目（admin 全平台）；avg_hours = 首轮运行创建 → 审批决定的平均小时（无已通过运行为 null）。

### #63 GET /api/feedback — 意见台账

- **请求**：查询参数 `project_id?`、`action?`（approved|returned）、`q?`（意见关键字）。
- **响应** 200：FeedbackOut[]（时间倒序，≤200 条）`{id, project_id, project_name, kind, stage, run_round, action, comment, approver, decided_at}`。

### #64 GET /api/projects/{project_id}/trace — 追溯矩阵

- **响应** 200：
```json
{
  "requirements": [{ "req_id": "FR-01", "title": "…", "summary": "…" }],
  "function_points": [{ "fp_id": "FP-03", "name": "…", "category": "EI",
      "complexity": "中", "weight": 4, "hours": 12.5, "fr_refs": ["FR-01"] }],
  "test_cases": [{ "tc_id": "TC-07", "title": "…", "fp_refs": ["FP-03"] }],
  "ufp": 187,
  "hours_total": 412.5,
  "produced_at": "2026-11-01T10:00:00"
}
```
- **口径**：每阶段最新已批准轮；权重为平台按 NESMA 定值。

### #65 GET /api/health — 健康检查

- **响应** 200：`{ "status": "ok" }`（含数据库连通验证）。

## 7.13 MCP 工具服务（/api/mcp/price/）

L1 内嵌 fastmcp 子应用，挂载路径 `/mcp/price/`（对外经 `/api` 前缀代理）。运行时 default MCP `price-baseline` 以 `http://127.0.0.1:8100/mcp/price/` 接入，预算智能体调用：

| 工具 | 参数 | 返回 | 行为规则 |
| --- | --- | --- | --- |
| query_price_baseline | region（必填）、item_type?、keyword?、limit（默认 50） | 价格基准条目列表 | 命中 price_items 结构化表；**空结果返回引导语**（提示放宽 region/类型/关键字条件） |
| list_price_types | — | 全部 item_type 去重列表 | 供智能体枚举可选类型 |

**设计规则**：价格数据走结构化表 + 工具实时查询，**不进向量库**——保证报价取数可审计、可复现。

## 7.14 L1→L2 内部运行时接口（防腐层封装，不对前端暴露）

| 能力 | runtime_client 方法 | 说明 |
| --- | --- | --- |
| 多副本选择 | — | runtime_base_urls 轮询 + 连接级故障转移（trust_env=False） |
| 会话创建 | create_session(agent_id, name, chat_model_config, workspace_id, kb_ids) | 懒创建；KB 以 knowledge_config 挂载 |
| 会话更新 | PATCH session | 模型自愈 / KB 挂载自愈（409 容忍） |
| 消息发送 | send_message(text, speaker) | speaker = 用户显示名 |
| 消息增量 | — | messages 接口经防腐层拉取 + 游标 |
| 状态查询 | get_session_status | running / idle / awaiting_permission / awaiting_external_result |
| 工具确认 | confirm_tool_calls(ids, result) | USER_CONFIRM_RESULT |
| 中止 | interrupt | 中断本轮 |
| 工作区 | list / read | 文件列表与内容（路径安全） |
| 知识库 | KB CRUD / 文档上传 / 检索 | 先过滤后检索 |
| 凭证投影 | — | 透传凭证仅放行 id/name/type；api_key 等字段剥除 |
| 错误映射 | — | 运行时 503/502 → 网关错误语义；统一 X-User-ID: sys:runtime |

---

# 8. 数据模型

## 8.1 概览（18 张表，PostgreSQL `platform` 库）

```
组织域          项目域                  资源域                追溯/记忆域
users ──┐      projects ──┐           kbs ──┐               trace_requirements
groups ─┼─┐    project_members         kb_grants             function_points
group_members┘ stage_runs              project_kb_links      trace_test_cases
              artifact_versions       price_items           trace_budget_rows
              approval_tasks                                project_archives
                                                           consolidation_drafts
```

迁移管理：Alembic（模型与迁移一一对应；运行时引擎数据在独立 `agentscope` 库，由 AgentScope 存储 schema 自管）。

## 8.2 表结构明细

### 8.2.1 users — 用户

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| id | BigInteger | PK 自增 | |
| username | String(64) | UNIQUE, INDEX | 正则 `^[A-Za-z0-9_.-]+$` |
| display_name | String(128) | NOT NULL | 显示名 |
| role | Enum(platform_role) | 默认 member | admin / member |
| is_active | Boolean | 默认 true | 停用即拒登 |
| password_hash | String(256) | NULL | scrypt；NULL = 无口令/SSO 托管账号 |
| created_at | DateTime | server now | |

### 8.2.2 groups — 小组（部门）

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| id | BigInteger | PK | |
| name | String(128) | UNIQUE, INDEX | |
| parent_id | BigInteger | FK→groups.id, NULL | 层级预留（子部门指向父部门） |
| created_at | DateTime | server now | |

### 8.2.3 group_members — 组成员关系

| 字段 | 类型 | 约束 |
| --- | --- | --- |
| user_id | BigInteger | PK, FK→users.id |
| group_id | BigInteger | PK, FK→groups.id |

### 8.2.4 projects — 项目

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| id | BigInteger | PK | |
| name | String(200) | INDEX | 2–200 字符 |
| status | Enum(project_status) | 默认 draft | draft/active/accepted/archived/suspended/cancelled |
| current_stage | Enum(stage_key) | 默认 none | none/requirement/prototype/budget/testcases/testing/acceptance |
| owner_user_id | BigInteger | FK→users.id, NOT NULL | 负责人 = 创建者 |
| owner_group_id | BigInteger | FK→groups.id, NULL | 归属组（沉淀库落点参考） |
| created_at / updated_at | DateTime | server now / onupdate | |

### 8.2.5 project_members — 项目成员

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| id | BigInteger | PK | |
| project_id | BigInteger | FK→projects.id, INDEX | |
| user_id | BigInteger | FK→users.id, INDEX | |
| role | Enum(project_role) | 默认 member | initiator/manager/member/approver/observer |
| created_at | DateTime | server now | |
| — | — | **UQ(project_id, user_id)** | 一人一角色 |

### 8.2.6 stage_runs — 阶段运行

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| id | BigInteger | PK | |
| project_id | BigInteger | FK→projects.id, INDEX | |
| stage | Enum(stage_key) | NOT NULL | |
| status | Enum(stage_run_status) | 默认 in_progress | in_progress/under_review/approved/returned |
| round | Integer | 默认 1 | 退回重开 +1 |
| session_id | String(64) | NULL | 运行时会话 ID（懒创建） |
| workspace_id | String(64) | NULL | `proj-{id}` / `test-run-{id}` |
| started_by_user_id | BigInteger | FK→users.id | 开启人 |
| created_at / updated_at | DateTime | server now / onupdate | |

### 8.2.7 artifact_versions — 产物版本（不可变链）

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| id | BigInteger | PK | |
| stage_run_id | BigInteger | FK→stage_runs.id, INDEX | |
| version_no | Integer | NOT NULL | 同 run 递增 |
| title | String(200) | | |
| format | Enum(artifact_format) | 默认 md | md/docx/html |
| storage_path | String(500) | NOT NULL | `{artifact_dir}/{project_id}/{stage}/run{id}-v{n}.{fmt}` |
| created_at | DateTime | server now | |
| — | — | **UQ(stage_run_id, version_no)** | |

### 8.2.8 approval_tasks — 审批任务

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| id | BigInteger | PK | |
| kind | Enum(approval_kind) | 默认 stage | stage / consolidation |
| stage_run_id | BigInteger | FK, NULL, INDEX | consolidation 任务为空 |
| project_id | BigInteger | FK, NULL, INDEX | |
| approver_user_id | BigInteger | FK→users.id, INDEX | assignee（解析规则见 3.4） |
| status | Enum(approval_status) | 默认 pending | pending/approved/returned |
| comment | Text | NULL | 审批/退回意见 |
| created_at | DateTime | server now | |
| decided_at | DateTime | NULL | 决定时间（统计口径右端点） |

### 8.2.9 kbs — 知识库

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| id | BigInteger | PK | |
| name | String(200) | UNIQUE, INDEX | |
| kb_type | Enum(kb_type) | NOT NULL | spec/price/case/template/distill |
| description | Text | 默认 "" | |
| agentscope_kb_id | String(64) | NULL | 运行时向量库 ID；NULL = 未接入 |
| owner_group_id | BigInteger | FK→groups.id, NULL | 归属组 |
| created_at | DateTime | server now | |

### 8.2.10 kb_grants — 组授权

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| id | BigInteger | PK | |
| kb_id | BigInteger | FK→kbs.id, INDEX | |
| group_id | BigInteger | FK→groups.id, INDEX | |
| level | Enum(grant_level) | 默认 read | read / write（写蕴含读） |
| — | — | **UQ(kb_id, group_id)** | |

### 8.2.11 project_kb_links — 项目-库绑定

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| id | BigInteger | PK | |
| project_id | BigInteger | FK→projects.id, INDEX | |
| kb_id | BigInteger | FK→kbs.id, INDEX | |
| stage | Enum(stage_key) | NULL | NULL = 全阶段生效 |
| created_at | DateTime | server now | |

### 8.2.12 price_items — 价格基准

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| id | BigInteger | PK | |
| region | String(64) | INDEX | 如 "全国" / "北京" |
| item_type | String(64) | INDEX | 人月费率 / 调整因子 / 生产率基准 |
| name | String(200) | | 条目名 |
| value | Float | NOT NULL | 基准值 |
| unit | String(64) | | 单位（元/人月、倍…），报价必须引用 |
| effective_year | Integer | NOT NULL | 生效年份 |
| source | String(200) | 默认 "" | 来源（审计留痕） |
| notes | Text | 默认 "" | 备注 |
| imported_by_user_id | BigInteger | FK→users.id | 导入人 |
| created_at | DateTime | server now | |
| — | — | **UQ(region, item_type, name, effective_year)** | 导入按（region × year）整组替换 |

### 8.2.13 project_archives — 项目档案（一项目一行）

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| id | BigInteger | PK | |
| project_id | BigInteger | FK, INDEX, **UQ** | |
| summary | Text | NOT NULL | ≤200 字确定性摘要（非 LLM） |
| generated_at | DateTime | server now / onupdate | 每次审批通过刷新 |

### 8.2.14 consolidation_drafts — 知识沉淀草稿

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| id | BigInteger | PK | |
| project_id | BigInteger | FK→projects.id, INDEX | |
| content | Text | NOT NULL | 沉淀稿（≈1500 字，脱敏） |
| approval_task_id | BigInteger | FK→approval_tasks.id, NULL | 关联审阅任务 |
| created_at | DateTime | server now | |

### 8.2.15–8.2.18 追溯四表

**trace_requirements**（需求侧表）：id；project_id FK INDEX；stage_run_id FK INDEX；req_id String(32)（FR-xx）；title String(200)；summary Text；created_at；**UQ(stage_run_id, req_id)**。

**function_points**（功能点侧表）：id；project_id；stage_run_id；fp_id String(32)（FP-xx）；category Enum(fp_category)（ILF/EIF/EI/EO/EQ）NOT NULL；complexity String(16) NULL（低/中/高，仅详细法使用）；name String(200)；fr_refs JSON（追溯的 FR 编号数组）；weight Integer NOT NULL（**入库时由 L1 按 NESMA 定：ILF=7/EIF=5/EI=4/EO=5/EQ=4**）；created_at；**UQ(stage_run_id, fp_id)**。

**trace_test_cases**（用例侧表）：id；project_id；stage_run_id；tc_id String(32)（TC-xx）；title String(200)；fp_refs JSON（覆盖的 FP 编号数组）；created_at；**UQ(stage_run_id, tc_id)**。

**trace_budget_rows**（预算侧表）：id；project_id；stage_run_id；fp_id String(32)；hours Float NOT NULL；created_at；**UQ(stage_run_id, fp_id)**。

---

# 9. 非功能需求

## 9.1 性能

| 指标 | 要求 |
| --- | --- |
| 工作台消息轮询 | 运行中/待确认 1500ms；空闲 4000ms（前端自适应） |
| 审批收件箱轮询 | 5000ms（含导航角标） |
| 知识库文档状态轮询 | 15000ms |
| 列表规模上限 | 价格基准 200 条/次；意见台账 200 条；工作区文件 100 条；侧表收割每表 500 行 |
| 单条消息长度 | 1–20000 字符（chat） |
| 上下文预算 | kickoff 每份上游产物截断 30,000 字符；档案摘要 ≤200 字 |
| 产物规模约束 | 验收报告 ≤4000 字；沉淀稿 ≈1500 字；测试用例 ≤40 条；xlsx 转写每表 ≤500 行 |
| 上传限额 | 对话附件 8MB（文本内联 512KB）；知识库文档 50MB |
| 沉淀异步超时 | 10 分钟（超时回退档案摘要） |

## 9.2 安全

| 项 | 策略 |
| --- | --- |
| 口令存储 | scrypt（N=2^14, r=8, p=1）+ 随机盐；仅哈希落库 |
| 会话令牌 | JWT HS256，密钥经环境变量注入，12 小时有效 |
| 令牌存储 | 前端 localStorage（同源隔离；生产可升级 httpOnly cookie） |
| 凭证安全投影 | L1→L2 透传凭证仅放行 id/name/type；api_key 等敏感字段剥除，永不回显 |
| MCP 配置保密 | Hub 安装填写的 API Key 只存服务端配置，不出现在任何列表/详情 |
| 路径安全 | 工作区文件读写拒绝 `../`、绝对路径、反斜杠；工作区目录正则钉死 |
| 上传安全 | 类型/大小双重校验（415/413）；HTML 预览走 iframe sandbox 隔离 |
| 权限最小化 | 管理动作全部 admin 门禁；审批仅 assignee；项目成员校验；KB 组授权过滤先于检索 |
| 越权防护 | 不可见资源一律 404（不泄露存在性）；他人审批 403 |
| 自我保护 | 不可自我降级/停用 |
| 内部调用标识 | L1→L2 固定 X-User-ID: sys:runtime；运行时资源全部归属该主体 |

## 9.3 可靠性与容错

| 场景 | 策略 |
| --- | --- |
| 运行时多副本 | runtime_base_urls 轮询 + 连接级故障转移（trust_env=False） |
| 会话漂移 | chat 前模型/KB 挂载幂等 PATCH 自愈（409 容忍） |
| 侧表损坏 | best-effort 收割：坏 JSON 仅 warning，不阻断审批 |
| 档案链 | 确定性摘要（非 LLM），模型故障不断链 |
| 沉淀失败 | 回退档案摘要；发布无凭证降级存盘 |
| KB 创建失败 | 运行时先建，成功才落业务库（503 零残留） |
| 成员离开 | 在途审批自动改道 owner，流程不卡死 |
| 初始化 | seed.py 幂等（缺建/漂移修），重启安全 |

## 9.4 可配置性（环境变量）

**L1（PLATFORM_ 前缀）**：

| 变量 | 默认 | 说明 |
| --- | --- | --- |
| PLATFORM_DATABASE_URL | — | 业务库 PG 连接串 |
| PLATFORM_JWT_SECRET | — | JWT 签发密钥 |
| PLATFORM_JWT_EXPIRE_MINUTES | 720 | 令牌有效期 |
| PLATFORM_RUNTIME_BASE_URL | http://127.0.0.1:8000 | 运行时地址 |
| PLATFORM_RUNTIME_BASE_URLS | — | 多副本（逗号分隔，优先） |
| PLATFORM_RUNTIME_MODEL | glm-5.3 | 缺省对话模型 |
| PLATFORM_RUNTIME_STAGE_MODELS | — | 按阶段覆盖模型（JSON dict） |
| PLATFORM_RUNTIME_EMBEDDING_MODEL | embedding-3 | 向量模型（2048 维） |
| PLATFORM_RUNTIME_SKILL_DIR | — | 技能目录 |
| PLATFORM_ARTIFACT_DIR | — | 产物落盘根目录 |

**L2（AS_ 前缀）**：AS_PORT=8000；AS_STORAGE_URL（引擎库 PG）；AS_REDIS_HOST/PORT（总线+锁）；AS_QDRANT_PATH（向量本地落盘）；AMAP_API_KEY（可选高德 MCP）；download_secret（固定下载密钥）。

## 9.5 部署与运维

- 端口规划：L1=8100，L2=8000，前端 Vite 开发服务器（`/api` 代理 → 8100）；
- 启停：各服务独立 start.sh / stop.sh；
- 数据库：PG 双库（platform / agentscope）；L1 结构变更走 Alembic 迁移；
- 初始化顺序：数据库迁移 → seed.py 播种智能体 → 启动 L2 → 启动 L1 → 前端；
- 健康检查：GET /api/health（含 DB 连通）。

## 9.6 扩展性预留

| 预留点 | 说明 |
| --- | --- |
| SSO / LDAP | password_hash 可空即为其设计（无口令账号 = 外部认证托管） |
| 小组层级 | groups.parent_id 已建模（子部门→父部门） |
| 阶段模型差异化 | runtime_stage_models 按阶段指定不同模型 |
| 新阶段/新智能体 | seed.py 播种即可扩展（不改代码结构） |
| 新价格地区/年份 | 结构化导入即生效，无代码变更 |
| MCP/技能生态 | Hub 安装即扩展智能体能力面 |

---

# 10. 附录

## 附录 A 六智能体提示词契约要点（seed.py 播种）

| 智能体 | 关键契约 |
| --- | --- |
| 需求生成 | PRD 需求编号 FR-xx；同步写 req-table.json 侧表 |
| 原型设计 | 功能点五类分类（ILF/EIF/EI/EO/EQ）；写 fp-table.json；功能点明细 CSV 带 BOM |
| 工时预算罗盘 | **必须调用 query_price_baseline 工具**取价；引用单位与来源；写 budget-table.json |
| 测试用例 | 用例编号 TC-xx 并追溯 FP；条数 ≤40；写 tc-table.json |
| 测试 | 评审级定位（测试记录供人工评审） |
| 验收审计 | 验收报告 ≤4000 字 |
| 知识沉淀 | 脱敏经验稿 ≈1500 字（非阶段，验收后触发） |

## 附录 B 枚举与状态汇总

| 枚举 | 取值 |
| --- | --- |
| PlatformRole | admin / member |
| ProjectRole | initiator / manager / member / approver / observer |
| ProjectStatus | draft / active / accepted / archived / suspended / cancelled |
| StageKey | none / requirement / prototype / budget / testcases / testing / acceptance |
| StageRunStatus | in_progress / under_review / approved / returned |
| ApprovalKind | stage / consolidation |
| ApprovalStatus | pending / approved / returned |
| ArtifactFormat | md / docx / html |
| KbType | spec / price / case / template / distill |
| GrantLevel | read / write |
| FpCategory | ILF / EIF / EI / EO / EQ |
| 会话状态（运行时） | running / idle / awaiting_permission / awaiting_external_result |
| HTTP 错误码 | 400 业务规则 / 401 未认证 / 403 无权限 / 404 不存在或不可见 / 409 冲突 / 413 超限 / 415 类型 / 422 校验 / 503 上游不可用 |

## 附录 C 测试设计技能清单（testcases 阶段预装）

| 技能 | 方法 |
| --- | --- |
| equivalence-partitioning | 等价类划分 |
| boundary-value-analysis | 边界值分析 |
| decision-table | 判定表 |
| error-guessing | 错误推测 |
| scenario-testing | 场景法 |
| state-transition | 状态迁移 |
| pairwise-testing | 两两组合（pairwise） |

## 附录 D 功能点统计

| 模块 | 功能点数 |
| --- | --- |
| FR-A 认证与账号 | 5 |
| FR-B 组织管理 | 7 |
| FR-C 项目管理 | 7 |
| FR-D 阶段生命周期 | 6 |
| FR-E 智能体工作台 | 10 |
| FR-F 产物提交/版本/导出 | 8 |
| FR-G 审批中心 | 6 |
| FR-H 知识库 | 10 |
| FR-I 价格基准 | 3 |
| FR-J MCP/技能 Hub | 7 |
| FR-K 统计看板 | 6 |
| FR-L 意见台账 | 3 |
| FR-M 追溯矩阵 | 5 |
| FR-N 档案与沉淀 | 5 |
| FR-O 运行时能力 | 11 |
| **合计** | **99** |

页面 13 个；REST 路由 65 个；MCP 工具 2 个；数据表 18 张。

## 附录 E 修订记录

| 版本 | 日期 | 说明 |
| --- | --- | --- |
| v1.0 | 2026-11-10 | 首版：逆向自代码的完整需求规格（功能点 / 页面 / 接口 / 用户管理策略 / 数据模型 / 非功能需求） |


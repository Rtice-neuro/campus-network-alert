# 校园网设备告警监控中心 — 技术规格说明书

## 1. 项目概述

### 1.1 项目定位

面向校园无线网络智能运维场景的实训项目，以 **Prometheus + Grafana + DeepSeek LLM** 为核心技术栈，模拟 10 台校园 AP 的实时指标采集、异常检测、可视化监控和 AI 告警分析。

### 1.2 核心目标

构建端到端的校园无线网络智能运维原型系统，实现：

- **数据采集与存储** — Python 模拟器生成 AP 指标，Prometheus 定时拉取
- **异常检测与监控** — Prometheus 告警规则评估，5 类异常自动检测
- **可视化 Dashboard** — 单页前端展示总览、AP 列表、拓扑图、AI 分析
- **AI 辅助运维** — DeepSeek LLM 驱动的故障原因分析和修复建议

### 1.3 场景定义

| 场景 | 网络类型 | 监控范围 | 模拟设备数 |
|------|----------|----------|------------|
| 校园无线网 | Wi-Fi (WLAN) | AP 状态、用户数、信道利用率、接收错误、内存 | 10 台 AP |

### 1.4 监控指标

| 指标 | 含义 | 正常范围 | 告警阈值 |
|------|------|----------|----------|
| `ap_status` | AP 在线状态 | 1（在线） | = 0 离线 |
| `client_count` | 连接用户数 | 20-100 | > 150 |
| `channel_utilization` | 信道利用率 | 20-60% | > 80% |
| `rx_errors_total` | 接收错误计数 | 持续增长 | rate > 5/s |
| `ap_memory_usage_percent` | 内存使用率 | 30-70% | > 85% |

---

## 2. 系统架构

```
┌──────────────────────────────────────────────────┐
│              前端展示层                           │
│  ┌─────────────────┐  ┌──────────────────────┐  │
│  │  Grafana        │  │  自定义 HTML Dashboard │  │
│  │  (localhost:3000)│  │  (5页单页应用 + AI)  │  │
│  └────────┬────────┘  └──────────┬───────────┘  │
└───────────┼──────────────────────┼──────────────┘
            │  PromQL              │ REST API
┌───────────┼──────────────────────┼──────────────┐
│           ▼                      ▼              │
│  ┌────────────────────────────────────────┐     │
│  │  Prometheus (localhost:9090)           │     │
│  │  指标存储 / 告警引擎 / 规则评估         │     │
│  └──────────────────┬─────────────────────┘     │
│                     │ HTTP scrape (15s)          │
│  ┌──────────────────▼─────────────────────┐     │
│  │  Python 数据模拟器 (localhost:8000)     │     │
│  │  10 台 AP 状态 / 用户数 / 信道 / 内存   │     │
│  │  上课/下课流量模型 + 随机异常注入        │     │
│  └──────────────────┬─────────────────────┘     │
│                     │ POST /api/analyze          │
│  ┌──────────────────▼─────────────────────┐     │
│  │  DeepSeek LLM API                      │     │
│  │  告警原因分析 / 修复建议生成             │     │
│  └────────────────────────────────────────┘     │
└──────────────────────────────────────────────────┘
```

### 2.1 分层职责

| 层次 | 技术选型 | 职责 |
|------|----------|------|
| 数据模拟层 | Python (http.server) | 模拟 10 台 AP 实时指标，注入随机异常 |
| 指标存储层 | Prometheus | 15s 拉取指标，存储时序数据，评估告警规则 |
| AI 服务层 | DeepSeek Chat API | 告警根因分析、修复建议生成 |
| 前端展示层 | Vanilla JS + D3.js + Canvas 2D + Grafana | 总览/AP列表/拓扑图/AI分析/粒子动效 |

### 2.2 技术选型

| 组件 | 选择 | 理由 |
|------|------|------|
| 指标存储 | Prometheus | 云原生监控标准，Pull 模式免 agent，自带告警引擎 |
| 可视化 | Grafana | 社区版免费，面板丰富，Prometheus 原生集成 |
| 数据生成 | Python | 零第三方依赖，标准库完成 HTTP 服务 |
| AI 模型 | DeepSeek Chat | 中文理解强，API 价格低，OpenAI 兼容格式 |
| 拓扑图 | D3.js v7 | 力导向交互式拓扑，CDN 加载无需构建 |
| 粒子动效 | Canvas 2D | 文字粒子汇聚 + 鼠标排斥交互 |
| 部署 | Docker Compose | 一键启动，环境隔离，可复现 |

---

## 3. 数据规格

### 3.1 AP 列表

| AP 名称 | IP | 位置 | 特点 |
|---------|----|------|------|
| AP-教学楼-01 | 10.10.1.11 | 教学楼A-3F | 上课高峰时段用户密集 |
| AP-教学楼-02 | 10.10.1.12 | 教学楼A-5F | 同上 |
| AP-图书馆-01 | 10.10.2.11 | 图书馆-1F | 全天均衡负载 |
| AP-图书馆-02 | 10.10.2.12 | 图书馆-3F | 同上 |
| AP-食堂-01 | 10.10.3.11 | 食堂-1F | 用餐高峰极端拥塞 |
| AP-宿舍区-01 | 10.10.4.11 | 宿舍楼3栋-2F | 晚间高峰 |
| AP-宿舍区-02 | 10.10.4.12 | 宿舍楼7栋-1F | 同上 |
| AP-行政楼-01 | 10.10.5.11 | 行政楼-2F | 办公时间负载 |
| AP-体育场-01 | 10.10.6.11 | 体育场看台 | 体育活动时段 |
| AP-实验楼-01 | 10.10.7.11 | 实验楼C-4F | 实验课集中时段 |

### 3.2 指标格式

Prometheus 文本格式，每条指标附带 `ap_name`、`ap_ip`、`location` 标签。

```
ap_status{ap_name="AP-教学楼-01",ap_ip="10.10.1.11",location="教学楼A-3F"} 1
client_count{ap_name="AP-教学楼-01",ap_ip="10.10.1.11",location="教学楼A-3F"} 85
channel_utilization{ap_name="AP-教学楼-01",ap_ip="10.10.1.11",location="教学楼A-3F"} 45.2
ap_memory_usage_percent{ap_name="AP-教学楼-01",ap_ip="10.10.1.11",location="教学楼A-3F"} 62.8
```

### 3.3 模拟行为

- **上课/下课流量模型**：高峰期用户数激增，信道利用率随之上升
- **随机异常注入**：AP 随机离线（~2-15%）、信道同频干扰（~2%）、内存泄漏（~2%）
- **时间相关性**：凌晨 4-5 点离线概率偏高（模拟夜间保养或供电不稳定）
- **流量尖峰**：整点上课/下课瞬间用户数异常

---

## 4. API 接口规范

### 4.1 通用约定

- **Base URL**: `http://localhost:8000`
- **Prometheus Query URL**: `http://localhost:9090/api/v1`

### 4.2 PromQL 查询接口

前端通过 Prometheus HTTP API 查询指标和告警：

| 查询 | PromQL | 用途 |
|------|--------|------|
| AP 状态 | `ap_status` | 各 AP 在线/离线 |
| 用户数 | `client_count` | 各 AP 连接用户数 |
| 信道利用率 | `channel_utilization` | 各 AP 信道负载 |
| 内存使用率 | `ap_memory_usage_percent` | 各 AP 内存占用 |
| 活跃告警 | `ALERTS{alertstate="firing"}` | Prometheus 触发中的告警 |
| 离线 AP | `ap_status == 0` | 当前离线的 AP（即时指标） |

### 4.3 AI 分析接口

```
POST /api/analyze

Body: {
  "metric": {
    "alertname": "APOffline",
    "severity": "critical",
    "ap_name": "AP-教学楼-01",
    "location": "教学楼A-3F",
    "summary": "AP 教学楼-01 离线"
  },
  "value": "0"
}

Response: {
  "status": "ok",
  "result": {
    "analysis": "1. 可能原因：...\n2. 影响范围：...\n3. 修复建议：...\n4. 预防措施：..."
  }
}
```

---

## 5. AI 服务规格

### 5.1 LLM 集成

| 项目 | 值 |
|------|-----|
| 提供商 | DeepSeek |
| 模型 | `deepseek-chat` |
| API 格式 | OpenAI 兼容格式 |
| 认证 | API Key（环境变量 `LLM_API_KEY`） |

### 5.2 Prompt 设计

**System Prompt:**

```
你是一个专业的无线网络运维工程师。你收到一条校园网设备的告警信息，请分析：
1. 可能原因：导致该告警的常见技术原因（2-3条）
2. 影响范围：该告警对网络和用户的实际影响
3. 修复建议：按优先级排列的具体修复步骤（3-5步）
4. 预防措施：如何避免类似问题再次发生
请用中文回答，简洁专业，每条建议用一句话说清楚。
```

**User Prompt 模板：**

```
请分析以下校园网告警：

告警名称：{alert_name}
严重等级：{severity}
告警AP：{ap_name}
位置：{location}
告警详情：{summary}
当前值：{current_value}
```

### 5.3 工作流程

1. Prometheus 触发告警（或前端检测到离线 AP）
2. 前端页面获取活跃告警列表，显示在第 2 页
3. 用户点击拓扑节点或通过下拉框选择告警
4. 点击「AI 分析」按钮，请求发送到 Python 脚本的 `/api/analyze` 接口
5. Python 脚本调用 DeepSeek API 生成分析
6. 分析结果展示在 AI 分析面板

---

## 6. 前端组件规格

### 6.1 技术选型

| 组件 | 选择 | 说明 |
|------|------|------|
| 框架 | Vanilla JS | 零构建，直接打开 HTML |
| 图表 | CSS 条形图 | AP 列表页信道/内存可视化 |
| 拓扑图 | D3.js v7 | 力导向交互式拓扑 |
| 粒子动效 | Canvas 2D | SZU 粒子汇聚 + 鼠标交互 |
| 音乐播放 | HTMLAudioElement | 背景音乐开关 |
| UI 样式 | 纯 CSS | 赛博朋克风格 |

### 6.2 页面结构

单页 HTML，通过鼠标滚轮 / 触摸 / 导航栏切换 5 个页面：

| 页面 | 导航名 | 内容 |
|------|--------|------|
| 0 | HOME | 全局状态概览：在线率、告警数、时钟 |
| 1 | LIST | AP 状态列表 + 活跃告警列表 |
| 2 | TOPOLOGY | D3.js 力导向拓扑图（颜色编码状态） |
| 3 | AI CORE | AI 告警分析面板 |
| 4 | PROJECT | 项目介绍 / SZU 粒子动效 |

### 6.3 关键视图说明

**全局状态概览：**
- AP 在线率（百分比 + 环形进度条）
- 活跃告警总数
- 在线/总数
- 总用户数
- 拥塞/高内存 AP 计数
- 实时数字时钟

**AP 状态列表：**
- 10 台 AP 卡片布局，在线/离线状态区分
- 用户数、信道利用率、内存使用率
- 超标值红色高亮
- 活跃告警列表（CRIT 红色 / WARN 橙色）
- 告警条目含图标、等级、名称、AP、时间

**拓扑图：**
- CORE SW → DIST SW → 10 台 AP 三层结构
- D3.js 力导向布局，节点可拖动
- 节点颜色编码：核心紫色 / 汇聚青色 / 在线绿色 / 告警橙色 / 离线红色
- 告警节点有脉冲光环动画
- 点击告警 AP 节点跳转到 AI 分析

**AI 分析面板：**
- 告警下拉选择器
- 「AI 分析」按钮
- 分析结果展示（原因 / 影响 / 修复 / 预防）

**项目介绍 / 粒子页面：**
- Canvas 2D 粒子汇聚成「SZU」文字
- 鼠标靠近排斥粒子
- 项目说明文字

### 6.4 导航告警颜色

顶栏固定导航的「TOPOLOGY」项根据告警等级变色：

| 条件 | 颜色 | 说明 |
|------|------|------|
| 有 critical 告警 | 红色 `#FF4444` | AP 离线时显示 |
| 只有 warning 告警 | 金色 `#FFD700` | 其他告警时显示 |
| 无告警 | 默认青色 | 由 CSS `.active` 控制 |

---

## 7. 部署规格

### 7.1 环境要求

| 组件 | 要求 |
|------|------|
| 操作系统 | Windows 10+ / macOS / Linux |
| Docker | Engine 24+ / Docker Desktop |
| Python | 3.10+（仅运行数据模拟脚本） |

### 7.2 启动方式

```bash
# 1. 启动 Prometheus + Grafana
cd campus-network-alert
docker compose up -d

# 2. 启动数据模拟器
python scripts/generate_metrics.py

# 3. 打开前端
# 浏览器打开 frontend/dashboard.html
```

### 7.3 访问入口

| 入口 | 地址 | 说明 |
|------|------|------|
| Grafana 面板 | `http://localhost:3000` | 内置 Dashboard，admin/admin |
| Prometheus | `http://localhost:9090` | 查询和告警状态 |
| 自定义前端 | `frontend/dashboard.html` | 5 页单页应用 |
| 原始指标 | `http://localhost:8000/metrics` | Prometheus 文本格式 |

### 7.4 项目目录结构

```
campus-network-alert/
├── docker-compose.yml               # Prometheus + Grafana 容器编排
├── README.md                        # 项目说明文档
├── docs/
│   ├── spec_技术规格说明书.md          # 本文件
│   ├── 资源调研与选型报告.md           # 技术选型调研
│   ├── grafana-dashboard.png          # Grafana 面板截图
│   └── frontend-ai.png               # 前端 AI 分析截图
├── prometheus/
│   ├── prometheus.yml                # 采集配置（15s scrape）
│   └── alert.rules.yml              # 5 条告警规则
├── scripts/
│   └── generate_metrics.py          # 数据模拟器 + AI 分析 API
├── grafana/
│   ├── provisioning/datasources/     # 数据源自动配置
│   ├── provisioning/dashboards/      # Dashboard 自动加载
│   └── dashboards/                   # 预配面板 JSON
└── frontend/
    ├── dashboard.html                # 自定义前端（单页 5 屏）
    ├── index.html                    # 重定向
    ├── music-icon.webp               # 音乐播放器图标
    └── bgm.mp3                       # 背景音乐
```

---

## 8. 告警规则

### 8.1 规则定义

在 `prometheus/alert.rules.yml` 中定义（Prometheus 原生格式）：

| 告警名称 | 表达式 | For | 等级 | 说明 |
|----------|--------|-----|------|------|
| APOffline | `ap_status == 0` | 30s | Critical | AP 离线，影响该区域覆盖 |
| ClientCountAnomaly | `client_count > 150` | 30s | Warning | 用户数异常偏高（蹭网/攻击） |
| ChannelHighUtilization | `channel_utilization > 80` | 30s | Warning | 信道拥塞，用户体验下降 |
| HighRxErrors | `rate(rx_errors_total[1m]) > 5` | 30s | Warning | 接收错误率过高 |
| HighMemoryUsage | `ap_memory_usage_percent > 85` | 1m | Warning | AP 内存不足 |

### 8.2 严重性分级

| 级别 | 颜色 | 显示 | 响应要求 |
|------|------|------|----------|
| Critical | 红色 (#FF0000) | 🚨 CRIT | 立即处理 |
| Warning | 橙色 (#ff8c00) | ⚠️ WARN | 关注确认 |

### 8.3 检测方法

| 类型 | 方法 | 适用规则 |
|------|------|----------|
| 静态阈值 | `value == 0` | APOffline |
| 静态阈值 | `value > threshold` | ClientCountAnomaly、ChannelHighUtilization、HighMemoryUsage |
| 变化率 | `rate()[1m] > threshold` | HighRxErrors |

---

## 9. 质量要求

| 维度 | 要求 |
|------|------|
| 可复现性 | `docker compose up -d` + `python generate_metrics.py` 两步启动 |
| 可观测性 | Prometheus `/metrics`、Grafana Dashboard 均可访问 |
| 可读性 | 代码注释覆盖核心逻辑，README 完整 |
| 兼容性 | 前端支持 Chrome / Edge / Firefox 最新版本 |
| 演示稳定性 | 核心 Demo 流程连续运行 30 分钟无异常 |
| 告警一致性 | 离线 AP 在拓扑、告警列表、导航中颜色统一 |

---

## 10. 交付物清单

| 编号 | 交付物 | 格式 |
|------|--------|------|
| D-01 | 数据模拟器 + 指标生成脚本 | Python |
| D-02 | Prometheus + Grafana Docker 部署配置 | Docker Compose + YAML |
| D-03 | 自定义前端 Dashboard（5 屏单页应用） | HTML + CSS + JS |
| D-04 | AI 分析服务（DeepSeek 集成） | Python + LLM Prompt |
| D-05 | 项目演示 PPT | PDF（10-12 页） |
| D-06 | 演示视频 | MP4（3-5 分钟） |
| D-07 | GitHub 仓库 | 含 README、Demo 页面 |
| D-08 | 技术规格说明书 | Markdown |
| D-09 | 资源调研与选型报告 | Markdown |

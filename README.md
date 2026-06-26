# 📶 校园网设备告警中心

> FDE 无线网络智能运维实践 — 选题 5：校园网设备告警监控

基于 **Prometheus + Grafana + DeepSeek LLM** 的校园无线网络智能运维原型系统，模拟 10 台校园 AP 的实时指标采集、异常检测、可视化监控和 AI 告警分析。

![Grafana 告警中心面板](docs/grafana-dashboard.png)
*Grafana Dashboard — 实时展示 AP 在线率、活跃告警、信道利用率、用户数趋势等*

![自定义前端与 AI 分析](docs/frontend-ai.png)
*自定义前端页面 — 含 AP 状态列表、实时告警、指标概览和 AI 告警分析面板*

---

## 目录

- [场景说明](#场景说明)
- [系统架构](#系统架构)
- [环境要求](#环境要求)
- [快速开始](#快速开始)
- [指标说明](#指标说明)
- [告警规则](#告警规则)
- [AI 集成说明](#ai-集成说明)
- [项目结构](#项目结构)
- [团队分工](#团队分工)
- [后续改进](#后续改进)

---

## 场景说明

### 监控对象

某高校校园无线网络，覆盖教学楼、图书馆、食堂、宿舍区、行政楼、体育场、实验楼等核心区域，共 **10 台 AP**（无线接入点）。

### 典型故障

| 故障类型 | 模拟概率 | 触发条件 |
|----------|----------|----------|
| AP 离线 | ~2-15% | 供电异常、网线松动、设备宕机 |
| 信道拥塞 | ~2% | 同频干扰、用户过多、广播风暴 |
| 内存泄漏 | ~2% | 固件 Bug、连接数过高 |
| 用户数异常 | ~3% | 蹭网、广播攻击 |

### 关键指标

| 指标 | 含义 | 正常范围 | 告警阈值 |
|------|------|----------|----------|
| `ap_status` | AP 在线状态 | 1 | = 0 触发告警 |
| `client_count` | 连接用户数 | 20-100 | > 150 |
| `channel_utilization` | 信道利用率 | 20-60% | > 80% |
| `rx_errors_total` | 接收错误计数 | 持续增长 | rate > 5/s |
| `ap_memory_usage_percent` | 内存使用率 | 30-70% | > 85% |

---

## 系统架构

```
┌──────────────────────────────────────────────────┐
│              前端展示层                           │
│  ┌─────────────────┐  ┌──────────────────────┐  │
│  │  Grafana        │  │  自定义 HTML Dashboard │  │
│  │  (localhost:3000)│  │  (前端页面 + AI 面板)  │  │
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
│  └──────────────────┬─────────────────────┘     │
│                     │ POST /api/analyze           │
│  ┌──────────────────▼─────────────────────┐     │
│  │  DeepSeek LLM API                      │     │
│  │  告警原因分析 / 修复建议生成             │     │
│  └────────────────────────────────────────┘     │
└──────────────────────────────────────────────────┘
```

### 技术选型说明

详见 [docs/资源调研与选型报告.md](docs/资源调研与选型报告.md)。

| 组件 | 选择 | 理由 |
|------|------|------|
| 指标存储 | Prometheus | 云原生监控标准，Pull 模式免 agent，自带告警引擎 |
| 可视化 | Grafana | 社区版免费，面板丰富，Prometheus 原生集成 |
| 数据生成 | Python | 零第三方依赖，标准库完成 HTTP 服务 |
| AI 模型 | DeepSeek Chat | 中文理解强，API 价格低，OpenAI 兼容格式 |
| 拓扑图 | D3.js | 力导向交互式拓扑，CDN 加载无需构建 |
| 粒子动效 | Canvas 2D | SZU 文字粒子汇聚 + 鼠标排斥交互 |
| 导航告警指示 | CSS + JS | 顶栏导航根据告警等级变红/黄 |
| 音乐播放器 | HTMLAudio API | 右上角图标点击播放背景音乐 |
| 部署 | Docker Compose | 一键启动，环境隔离，可复现 |

---

## 环境要求

| 组件 | 版本要求 |
|------|----------|
| Docker | Engine 24+ / Docker Desktop |
| Python | 3.10+（仅运行数据模拟脚本） |
| 操作系统 | Windows 10+ / macOS / Linux |

---

## 快速开始

### 1. 启动 Prometheus + Grafana

```bash
cd campus-network-alert
docker compose up -d
```

确认启动成功：

```bash
docker compose ps
```

应看到 `prometheus` 和 `grafana` 两个容器均为 `Up` 状态。

### 2. 启动数据模拟器

```powershell
# Windows PowerShell
$env:LLM_API_KEY="sk-你的deepseek-api-key"
python scripts/generate_metrics.py
```

> 不设 API Key 也可以启动，但 AI 分析功能不可用。

### 3. 访问系统

| 入口 | 地址 | 说明 |
|------|------|------|
| Grafana 面板 | [http://localhost:3000](http://localhost:3000) | 账号 admin / 密码 admin |
| Prometheus | [http://localhost:9090](http://localhost:9090) | 数据查询和告警状态 |
| 自定义前端 | 打开 `frontend/dashboard.html` | 含 AI 告警分析、拓扑图、SZU 粒子页面、音乐播放器 |
| 原始指标 | [http://localhost:8000/metrics](http://localhost:8000/metrics) | Prometheus 格式 |

---

## 指标说明

### AP 列表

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

### 模拟行为

- **上课/下课流量模型**：高峰期用户数激增，信道利用率随之上升
- **随机异常注入**：AP 随机离线、信道同频干扰、内存泄漏
- **时间相关性**：凌晨 4-5 点离线概率偏高（模拟夜间保养或供电不稳定）

---

## 告警规则

| 告警名称 | 表达式 | 等级 | 说明 |
|----------|--------|------|------|
| APOffline | `ap_status == 0` 持续 30s | Critical | AP 离线，影响该区域覆盖 |
| ClientCountAnomaly | `client_count > 150` 持续 30s | Warning | 用户数异常偏高 |
| ChannelHighUtilization | `channel_utilization > 80` 持续 30s | Warning | 信道拥塞，用户体验下降 |
| HighRxErrors | `rate(rx_errors_total[1m]) > 5` 持续 30s | Warning | 接收错误率过高 |
| HighMemoryUsage | `ap_memory_usage_percent > 85` 持续 1m | Warning | AP 内存不足 |

---

## AI 集成说明

### 模型选择

- **提供商**: DeepSeek
- **模型**: `deepseek-chat`
- **API 格式**: OpenAI 兼容格式

### Prompt 设计

```
System: 你是一个专业的无线网络运维工程师。你收到一条校园网设备的告警信息，请分析：
1. 可能原因：导致该告警的常见技术原因（2-3条）
2. 影响范围：该告警对网络和用户的实际影响
3. 修复建议：按优先级排列的具体修复步骤（3-5步）
4. 预防措施：如何避免类似问题再次发生
请用中文回答，简洁专业，每条建议用一句话说清楚。

User: 告警名称：{alert_name}
严重等级：{severity}
告警AP：{ap_name}
位置：{location}
告警详情：{summary}
当前值：{current_value}
```

### 工作流程

1. Grafana / Prometheus 触发告警
2. 前端页面获取活跃告警列表
3. 用户选择一条告警，点击「AI 分析」
4. 请求发送到 Python 脚本的 `/api/analyze` 接口
5. Python 脚本调用 DeepSeek API 生成分析
6. 分析结果（原因 + 影响 + 修复建议 + 预防措施）展示在前端

### 配置方式

通过环境变量配置：

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `LLM_API_KEY` | — | DeepSeek API Key（必填） |
| `LLM_API_URL` | `https://api.deepseek.com/v1/chat/completions` | API 端点 |
| `LLM_MODEL` | `deepseek-chat` | 模型名称 |

---

## 项目结构

```
campus-network-alert/
├── docker-compose.yml               # 一键启动 Prometheus + Grafana
├── README.md                        # 项目说明文档
├── docs/
│   └── spec_技术规格说明书.md          # 技术规格说明书
├── prometheus/
│   ├── prometheus.yml                # Prometheus 采集配置
│   └── alert.rules.yml              # 告警规则定义
├── scripts/
│   ├── Dockerfile                    # （备用）Docker 构建文件
│   └── generate_metrics.py          # 数据模拟器 + AI 分析 API
├── grafana/
│   ├── provisioning/
│   │   ├── datasources/datasource.yml
│   │   └── dashboards/dashboards.yml
│   ├── dashboards/campus_dashboard.json  # 预配 Grafana 面板
│   └── grafana_dashboard.json           # 面板源文件
└── frontend/
    ├── dashboard.html                # 自定义前端页面（AI 面板 / 拓扑 / SZU 粒子）
    ├── index.html                    # 重定向至 dashboard.html
    ├── music-icon.webp               # 音乐播放器图标
    └── bgm.mp3                       # 背景音乐
```

---

## 团队分工

| 角色 | 职责 |
|------|------|
| 项目负责人 | 场景定义、架构设计、技术选型 |
| 后端开发 | Prometheus 配置、告警规则编写、数据模拟器开发 |
| 前端开发 | Grafana Dashboard 配置、自定义前端页面开发 |
| AI 集成 | LLM 接口集成、Prompt 设计与调优 |
| 文档/演示 | README 编写、PPT 制作、演示视频录制 |

---

## 后续改进

- [ ] 校园地图热力图：在平面图上标注 AP 位置和状态
- [ ] 校园健康度评分：综合多指标计算 0-100 分
- [ ] 故障故事模式：预设故障剧情，演示时一键播放
- [ ] 告警推送：接入钉钉/飞书 Webhook
- [ ] 历史趋势分析：长时间跨度数据回溯
- [ ] RAG 知识库：基于校园网故障文档的增强问答
- [ ] 响应式适配：移动端查看支持

---

## 参考资源

- [Prometheus 官方文档](https://prometheus.io/docs/)
- [Grafana 官方文档](https://grafana.com/docs/)
- [DeepSeek API 文档](https://platform.deepseek.com/api-docs)
- [FDE 无线网络智能运维实践教学大纲](../FDE无线网络智能运维实践教学大纲.docx)

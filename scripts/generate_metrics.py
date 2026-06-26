from http.server import HTTPServer, ThreadingHTTPServer, BaseHTTPRequestHandler
import time
import random
import json
import os
import urllib.request
import urllib.error
from urllib.parse import urlparse, parse_qs

# ── 模拟校园网 AP 列表 ──
APS = [
    {"name": "AP-教学楼-01", "ip": "10.10.1.11", "location": "教学楼A-3F"},
    {"name": "AP-教学楼-02", "ip": "10.10.1.12", "location": "教学楼A-5F"},
    {"name": "AP-图书馆-01", "ip": "10.10.2.11", "location": "图书馆-1F"},
    {"name": "AP-图书馆-02", "ip": "10.10.2.12", "location": "图书馆-3F"},
    {"name": "AP-食堂-01", "ip": "10.10.3.11", "location": "食堂-1F"},
    {"name": "AP-宿舍区-01", "ip": "10.10.4.11", "location": "宿舍楼3栋-2F"},
    {"name": "AP-宿舍区-02", "ip": "10.10.4.12", "location": "宿舍楼7栋-1F"},
    {"name": "AP-行政楼-01", "ip": "10.10.5.11", "location": "行政楼-2F"},
    {"name": "AP-体育场-01", "ip": "10.10.6.11", "location": "体育场看台"},
    {"name": "AP-实验楼-01", "ip": "10.10.7.11", "location": "实验楼C-4F"},
]

# ── AP 状态（随时间变化） ──
ap_states = {ap["name"]: {
    "status": 1,
    "client_count": random.randint(20, 100),
    "channel_util": random.uniform(20, 60),
    "rx_errors_total": 0,
    "memory_pct": random.uniform(30, 70),
} for ap in APS}

# ── 上课/下课事件时间表（模拟校园流量模式） ──
def simulate_campus_traffic(ap_name, current_time_minute):
    """根据不同时段和位置模拟流量变化"""
    hour = (current_time_minute // 60) % 24
    minute = current_time_minute % 60
    base_conf = {
        "AP-教学楼": {"peak_hours": [8, 9, 10, 11, 14, 15, 16], "peak_users": 120},
        "AP-图书馆": {"peak_hours": [9, 10, 11, 14, 15, 16, 19, 20], "peak_users": 90},
        "AP-食堂": {"peak_hours": [7, 11, 12, 17, 18], "peak_users": 180},
        "AP-宿舍区": {"peak_hours": [12, 13, 21, 22, 23], "peak_users": 100},
        "AP-行政楼": {"peak_hours": [9, 10, 11, 14, 15, 16, 17], "peak_users": 70},
        "AP-体育场": {"peak_hours": [17, 18, 19, 20], "peak_users": 150},
        "AP-实验楼": {"peak_hours": [9, 10, 11, 14, 15, 16, 17], "peak_users": 60},
    }

    prefix = ap_name.rsplit("-", 1)[0]
    conf = base_conf.get(prefix, base_conf["AP-教学楼"])

    in_peak = hour in conf["peak_hours"]
    base_users = conf["peak_users"] if in_peak else 15
    # 整点上课/下课瞬间产生尖峰
    spike = 50 if minute in [0, 5, 45, 50] else 0
    return base_users + spike

class MetricsHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/metrics":
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()

            t = time.time()
            current_minute = int((t // 60) % 1440)
            current_hour = current_minute // 60

            lines = []
            # ── 元数据（help & type） ──
            lines.append("# HELP ap_status AP 在线状态 1=在线 0=离线")
            lines.append("# TYPE ap_status gauge")
            lines.append("# HELP client_count AP 当前连接用户数")
            lines.append("# TYPE client_count gauge")
            lines.append("# HELP channel_utilization 信道利用率 0-100%")
            lines.append("# TYPE channel_utilization gauge")
            lines.append("# HELP rx_errors_total 接收错误累计计数")
            lines.append("# TYPE rx_errors_total counter")
            lines.append("# HELP ap_memory_usage_percent AP 内存使用率 0-100%")
            lines.append("# TYPE ap_memory_usage_percent gauge")

            for ap in APS:
                state = ap_states[ap["name"]]

                # ── 模拟离线：凌晨4点概率低，上课时间概率更低 ──
                if current_hour in [4, 5]:
                    state["status"] = 0 if random.random() < 0.15 else 1
                else:
                    state["status"] = 0 if random.random() < 0.02 else 1

                # ── 模拟用户数 ──
                target_clients = simulate_campus_traffic(ap["name"], current_minute)
                # 随机波动 ±30%
                noise = random.uniform(0.7, 1.3)
                clients = max(0, int(target_clients * noise))
                # 偶尔异常：被蹭网 / 广播风暴
                if random.random() < 0.03:
                    clients = random.randint(200, 350)
                state["client_count"] = clients

                # ── 模拟信道利用率（跟用户数正相关） ──
                util_base = min(95, 10 + clients * 0.5)
                util = min(100, max(5, util_base + random.uniform(-10, 10)))
                # 模拟同频干扰
                if random.random() < 0.02:
                    util = random.uniform(85, 98)
                state["channel_util"] = round(util, 1)

                # ── 模拟接收错误 ──
                error_rate = 0.5 + clients * 0.05 + (util / 10 if util > 75 else 0)
                state["rx_errors_total"] += int(error_rate * random.uniform(0.5, 2.0))

                # ── 模拟内存占用 ──
                mem = 30 + clients * 0.3 + random.uniform(-5, 5)
                if random.random() < 0.02:
                    mem = random.uniform(88, 96)
                state["memory_pct"] = round(min(100, max(10, mem)), 1)

                # ── 输出 Prometheus 格式 ──
                labels = f'ap_name="{ap["name"]}",ap_ip="{ap["ip"]}",location="{ap["location"]}"'
                lines.append(f'ap_status{{{labels}}} {state["status"]}')
                lines.append(f'client_count{{{labels}}} {state["client_count"]}')
                lines.append(f'channel_utilization{{{labels}}} {state["channel_util"]}')
                lines.append(f'rx_errors_total{{{labels}}} {state["rx_errors_total"]}')
                lines.append(f'ap_memory_usage_percent{{{labels}}} {state["memory_pct"]}')

            self.wfile.write("\n".join(lines).encode("utf-8"))

        else:
            self.send_response(404)
            self.end_headers()

    # ── LLM 告警分析 API ──
    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_POST(self):
        if self.path == "/api/analyze":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)
            try:
                data = json.loads(body)
            except json.JSONDecodeError:
                self._json_response({"status": "error", "message": "无效的 JSON"})
                return

            result = self._call_llm(data)
            self._json_response(result)
        else:
            self.send_response(404)
            self.end_headers()

    def _json_response(self, data):
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))

    def _call_llm(self, alert_data):
        """调用 LLM API 分析告警（兼容 DeepSeek / OpenAI 格式）"""
        api_key = os.getenv("LLM_API_KEY", "")
        api_url = os.getenv("LLM_API_URL", "https://api.deepseek.com/v1/chat/completions")
        model = os.getenv("LLM_MODEL", "deepseek-chat")

        if not api_key:
            return {"status": "error", "message": "未配置 LLM_API_KEY 环境变量"}

        m = alert_data.get("metric", {})
        alert_name = m.get("alertname", "未知告警")
        severity = m.get("severity", "warning")
        ap_name = m.get("ap_name", "-")
        location = m.get("location", "-")
        summary = m.get("summary", alert_name)
        current_value = alert_data.get("value", "-")

        system_prompt = """你是一个专业的无线网络运维工程师。你收到一条校园网设备的告警信息，请分析：

1. 可能原因：导致该告警的常见技术原因（2-3条）
2. 影响范围：该告警对网络和用户的实际影响
3. 修复建议：按优先级排列的具体修复步骤（3-5步）
4. 预防措施：如何避免类似问题再次发生

请用中文回答，简洁专业，每条建议用一句话说清楚。"""

        user_prompt = f"""请分析以下校园网告警：

告警名称：{alert_name}
严重等级：{severity}
告警AP：{ap_name}
位置：{location}
告警详情：{summary}
当前值：{current_value}"""

        # 调用 DeepSeek API（OpenAI 兼容格式）
        payload = json.dumps({
            "model": model,
            "max_tokens": 1024,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
        }).encode("utf-8")

        req = urllib.request.Request(
            api_url,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}"
            }
        )

        try:
            resp = urllib.request.urlopen(req, timeout=30)
            resp_data = json.loads(resp.read().decode("utf-8"))
            text = resp_data.get("choices", [{}])[0].get("message", {}).get("content", "")

            return {"status": "ok", "result": {"analysis": text}}

        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8", errors="replace")
            return {"status": "error", "message": f"API 错误 ({e.code}): {error_body[:200]}"}
        except urllib.error.URLError as e:
            return {"status": "error", "message": f"无法连接到 API: {str(e.reason)}"}
        except Exception as e:
            return {"status": "error", "message": f"未知错误: {str(e)}"}

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    api_key = os.getenv("LLM_API_KEY", "")
    if not api_key:
        print("⚠️  未设置 LLM_API_KEY 环境变量，AI 分析功能将无法使用")
        print("   设置方式: $env:LLM_API_KEY=\"sk-xxxxxxxxxxxx\"")
    server = ThreadingHTTPServer(("0.0.0.0", port), MetricsHandler)
    print(f"🚀 Campus AP Metric Generator running on port {port}")
    print(f"   📊 /metrics     — Prometheus 指标接口")
    print(f"   🤖 /api/analyze — AI 告警分析接口")
    server.serve_forever()

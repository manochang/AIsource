import vertexai
from vertexai.generative_models import GenerativeModel, Tool, automatic_function_calling
import json
import requests

# 1. 初始化 GCP 專案環境
vertexai.init(project="your-project-id", location="asia-east1")

# ==========================================
# 步驟 1：定義真實世界的「手腳」(Python 工具)
# ==========================================

def send_email_via_sendgrid(to_email: str, subject: str, content: str) -> str:
    """
    透過 SendGrid API 發送電子郵件給外部客戶。
    當需要正式通知客戶、寄送報告或官方回覆時使用。
    """
    print(f"📧 [系統執行] 正在透過 SendGrid 寄信給 {to_email}...")
    # 實務上這裡會呼叫 SendGrid API
    # sg = sendgrid.SendGridAPIClient(api_key=SENDGRID_API_KEY)
    # response = sg.send(message)
    
    # 這裡用模擬回傳代表執行成功
    return json.dumps({"status": "SUCCESS", "message": f"Email 已成功發送至 {to_email}"})

def send_slack_notification(channel: str, message: str, urgency: str) -> str:
    """
    透過 Slack Webhook 發送即時訊息給內部團隊。
    urgency 只能是：HIGH (亮紅燈警示), MEDIUM (一般通知), LOW (紀錄備查)。
    當發生系統異常、需要內部人員立刻介入處理時使用。
    """
    print(f"💬 [系統執行] 正在發送 Slack 訊息至 #{channel} (緊急程度：{urgency})...")
    # 實務上這裡會呼叫 Slack Incoming Webhook
    # payload = {"text": f"[{urgency}] {message}"}
    # requests.post(SLACK_WEBHOOK_URL, json=payload)
    
    return json.dumps({"status": "SUCCESS", "message": "Slack 通知已發送"})

# ==========================================
# 步驟 2：將工具打包，並綁定給 Gemini 大腦
# ==========================================

# 將 Python 函式轉換為 Gemini 可識別的 Tool 物件
communication_tools = Tool.from_function([
    send_email_via_sendgrid, 
    send_slack_notification
])

# 實例化模型，並開啟自動函式呼叫
model = GenerativeModel(
    model_name="gemini-1.5-pro",
    tools=[communication_tools],
    system_instruction=(
        "你是一位高階的企業系統維運 Agent。你負責監控系統並進行通報。"
        "對外，你可以使用 SendGrid 發送正式 Email 給客戶；"
        "對內，你可以使用 Slack 通知工程團隊。"
        "請根據事件的嚴重性，自行決定要呼叫哪個工具，或者兩者都呼叫。"
    )
)

# 啟動對話工作階段
chat = model.start_chat(responder=automatic_function_calling)

# ==========================================
# 步驟 3：模擬系統接收到異常事件 (Perceive)
# ==========================================

system_alert = """
[CRITICAL ALERT]
事件：大展營造的高雄案場 X-3000 機電設備於 15:32 發生異常斷線。
客戶聯絡人：張協理 (chang@dazhan-construct.com)
內部負責團隊頻道：#eng-southern-region
請立刻進行必要處置。
"""

print(f"🚨 [感知層輸入] 收到系統警報：\n{system_alert}")
print("-" * 50)

# 將警報交給 Agent 進行決策與行動
response = chat.send_message(system_alert)

print("\n🤖 [Agent 最終回報]")
print(response.text)
import vertexai
from vertexai.generative_models import GenerativeModel
import json

# 1. 初始化 GCP 專案環境
vertexai.init(project="your-project-id", location="asia-east1")

# 2. 定義系統所需的嚴格 JSON 格式
work_order_schema = {
    "type": "OBJECT",
    "properties": {
        "severity": {"type": "STRING", "description": "嚴重等級：CRITICAL, HIGH, MEDIUM, LOW"},
        "assigned_department": {"type": "STRING", "description": "派工部門：機電, 泥作, 水電, 客服"},
        "issue_summary": {"type": "STRING", "description": "精簡到 15 字以內的狀況摘要"},
        "requires_immediate_action": {"type": "BOOLEAN"}
    },
    "required": ["severity", "assigned_department", "issue_summary", "requires_immediate_action"]
}

model = GenerativeModel("gemini-1.5-pro")

def classify_issue_with_few_shot(user_issue: str):
    """
    利用 Few-Shot 範例，確保 AI 輸出的分類與摘要符合企業慣例
    """
    print("📋 系統正在利用過往派工範例分析新進報修單...")
    
    # 建立包含 Few-Shot 的 Prompt
    prompt = f"""
    你是一個營造案場的專業派工調度員。請根據住戶的報修內容，產出標準化派工 JSON。
    
    【過往派工範例 1】
    輸入報修："你們 B 棟地下室停車場的水管一直在漏水，整個地板都積水了，快點來處理！"
    預期輸出：{{"severity": "CRITICAL", "assigned_department": "水電", "issue_summary": "B棟B1水管破裂積水", "requires_immediate_action": true}}
    
    【過往派工範例 2】
    輸入報修："我客廳的牆壁角落有一點點油漆剝落，看起來醜醜的，有空麻煩來補一下。"
    預期輸出：{{"severity": "LOW", "assigned_department": "泥作", "issue_summary": "客廳牆角油漆輕微剝落", "requires_immediate_action": false}}
    
    【過往派工範例 3】
    輸入報修："電梯裡的電燈一直閃，而且有奇怪的焦味，我覺得很危險。"
    預期輸出：{{"severity": "HIGH", "assigned_department": "機電", "issue_summary": "電梯燈光閃爍伴隨焦味", "requires_immediate_action": true}}
    
    ---
    請依照上述範例的判斷邏輯與字數風格，處理以下【新的報修任務】：
    輸入報修："{user_issue}"
    預期輸出：
    """
    
    response = model.generate_content(
        prompt,
        generation_config={
            "response_mime_type": "application/json", 
            "response_schema": work_order_schema,
            "temperature": 0.1 # 分類任務需要低溫以保持穩定
        }
    )
    
    return json.loads(response.text)

# ==========================================
# 模擬執行：處理新進的模糊報修
# ==========================================
new_ticket = "剛剛巡邏發現 A 棟頂樓的女兒牆那邊，好像有一塊磁磚快掉下來了，底下就是人行道，麻煩確認。"

result = classify_issue_with_few_shot(new_ticket)

print("\n🛠️ [AI 派工單自動生成]")
print("-" * 50)
print(f"🚨 嚴重等級：{result['severity']}")
print(f"👷 負責部門：{result['assigned_department']}")
print(f"📝 狀況摘要：{result['issue_summary']}")
print(f"⚡ 立即處理：{'是 (發送緊急通知)' if result['requires_immediate_action'] else '否 (排入例行工單)'}")
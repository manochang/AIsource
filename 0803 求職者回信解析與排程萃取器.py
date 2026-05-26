import vertexai
from vertexai.generative_models import GenerativeModel
import json

# 1. 初始化 GCP 專案環境
vertexai.init(project="your-project-id", location="asia-east1")

# 2. 定義時間萃取的嚴格 JSON Schema
# 確保 AI 輸出的時間格式能被後端程式直接比對
schedule_extraction_schema = {
    "type": "OBJECT",
    "properties": {
        "candidate_intent": {
            "type": "STRING",
            "description": "求職者意向：ACCEPT (接受面試), DECLINE (婉拒), RESCHEDULE (需要重排時間)"
        },
        "available_time_slots": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "date_preference": {"type": "STRING", "description": "偏好的日期，例如：下週二、5月15日"},
                    "time_preference": {"type": "STRING", "description": "偏好的時段，例如：下午 2 點後、早上"}
                }
            },
            "description": "求職者在信中提及的【所有】可用時間區段"
        },
        "unavailable_time_slots": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
            "description": "求職者明確表示【不行】的時間"
        },
        "special_requests": {
            "type": "STRING",
            "description": "其他特殊要求，例如：需要線上視訊、需要提早離開等。若無則填寫 null。"
        }
    },
    "required": ["candidate_intent", "available_time_slots", "unavailable_time_slots"]
}

# 3. 載入模型並套用 JSON 設定
model = GenerativeModel("gemini-1.5-flash")
generation_config = {
    "response_mime_type": "application/json",
    "response_schema": schedule_extraction_schema,
    "temperature": 0.0 # 時間排程不容許創意，必須 100% 精準
}

def parse_candidate_email(email_content: str):
    """解析求職者回信，萃取可用時間"""
    print("📩 收到求職者回信，AI 招募助理正在解析時間意圖...")
    
    prompt = f"""
    你是一位專業的 HR 排程助理。請仔細閱讀以下求職者的回信，
    並精準萃取出他們「可以面試」與「無法面試」的時間段，並以 JSON 格式輸出。
    
    【求職者回信內容】
    {email_content}
    """
    
    response = model.generate_content(
        prompt,
        generation_config=generation_config
    )
    
    return json.loads(response.text)

# ==========================================
# 模擬執行：求職者回覆面試邀約
# ==========================================
candidate_reply = """
王經理您好，
非常感謝貴公司的面試邀約，我很榮幸能有這個機會。
關於面試時間，因為我目前還在職，下週一和週三公司有重要月會，完全無法抽身。
下週二（5/12）下午 3 點之後，或是下週四（5/14）整個早上我都可以配合。
另外，請問初試是否可以先採 Google Meet 線上進行呢？
謝謝！
"""

# 執行分析
parsed_result = parse_candidate_email(candidate_reply)

# 驗證並印出結果 (模擬 HR 後台系統接收到的結構化數據)
print("\n🗓️ [系統後台：自動排程資料萃取]")
print(f"✅ 意向判定：{parsed_result['candidate_intent']}")
print(f"❌ 不可用時間：{', '.join(parsed_result['unavailable_time_slots'])}")
print("⭕ 可用時間段：")
for slot in parsed_result['available_time_slots']:
    print(f"   - 日期：{slot['date_preference']} | 時段：{slot['time_preference']}")
print(f"📌 特殊需求：{parsed_result.get('special_requests')}")

# 系統後續邏輯 (概念展示)
# system.find_calendar_intersection(parsed_result['available_time_slots'], interviewers_calendars)
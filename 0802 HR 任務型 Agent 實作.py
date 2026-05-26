import vertexai
from vertexai.generative_models import GenerativeModel, Tool, automatic_function_calling
import json

# ==========================================
# 步驟 1：定義 HR 系統的後端功能 (Tools)
# 這些函式是 AI 的「手腳」，實務上會串接企業真實的 API
# ==========================================

def check_leave_balance(employee_id: str, leave_type: str) -> str:
    """查詢員工的剩餘休假天數"""
    print(f"⚙️ [系統日誌] API 呼叫：查詢員工 {employee_id} 的 {leave_type} 餘額...")
    # 模擬資料庫查詢結果
    mock_db = {
        "EMP001": {"annual_leave": 5, "sick_leave": 14}
    }
    
    # 將中文假別對應到資料庫欄位
    db_key = "annual_leave" if "特休" in leave_type else "sick_leave"
    balance = mock_db.get(employee_id, {}).get(db_key, 0)
    
    return json.dumps({"employee_id": employee_id, "leave_type": leave_type, "remaining_days": balance})

def submit_leave_application(employee_id: str, leave_type: str, date: str) -> str:
    """送出請假申請單"""
    print(f"⚙️ [系統日誌] API 呼叫：幫員工 {employee_id} 送出 {date} 的 {leave_type} 申請...")
    # 模擬寫入資料庫
    return json.dumps({"status": "SUCCESS", "message": "假單已成功建立，等待主管簽核中。"})

# ==========================================
# 步驟 2：初始化模型並綁定工具
# ==========================================

# 將 Python 函式打包成 Gemini 可用的 Tool
hr_tools = Tool.from_function([check_leave_balance, submit_leave_application])

vertexai.init(project="your-project-id", location="asia-east1")

# 初始化對話模型，並開啟 automatic_function_calling (讓 AI 自己決定何時呼叫)
model = GenerativeModel(
    model_name="gemini-1.5-pro",
    tools=[hr_tools],
    system_instruction=(
        "你是得力製造的 7x24 小時 HR 虛擬專員。你的任務是協助員工查詢假期並辦理請假手續。"
        "目前與你對話的員工代碼固定為 'EMP001'。"
        "對話時，請表現得親切且專業。在送出請假單之前，務必先查詢餘額是否足夠。"
    )
)

chat = model.start_chat(responder=automatic_function_calling)

# ==========================================
# 步驟 3：模擬 7x24 小時服務台的真實對話情境
# ==========================================

print("💬 [HR 虛擬專員已上線，整合企業通訊軟體 (如 Teams/LINE)]\n")

# 第一回合：員工詢問餘額
user_msg_1 = "我最近有點累，請問我還有幾天特休可以請？"
print(f"👤 員工：{user_msg_1}")
response_1 = chat.send_message(user_msg_1)
print(f"🤖 HR 專員：{response_1.text}\n")

# 第二回合：員工下達請假指令
user_msg_2 = "太好了，那我下週一想請一天特休休息一下，幫我送假單。"
print(f"👤 員工：{user_msg_2}")
response_2 = chat.send_message(user_msg_2)
print(f"🤖 HR 專員：{response_2.text}\n")
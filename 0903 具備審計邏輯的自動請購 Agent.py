import vertexai
from vertexai.generative_models import GenerativeModel, Tool, Part
import json

# 1. 初始化 GCP 專案環境 (請替換為您真實的 project ID)
vertexai.init(project="your-project-id", location="asia-east1")

# ==========================================
# 步驟 1：定義企業後端系統 API (Tools)
# ==========================================

def check_inventory(item_name: str) -> str:
    """查詢公司倉庫中特定物品的庫存數量"""
    print(f"⚙️ [系統日誌] 查詢 {item_name} 的庫存狀態...")
    # 模擬 WMS 庫存資料庫
    mock_wms = {"X-3000 感測器": 0, "工程安全帽": 50, "Cat6 網路線": 12}
    qty = mock_wms.get(item_name, 0)
    return json.dumps({"item_name": item_name, "current_stock": qty})

def check_department_budget(department_id: str) -> str:
    """查詢特定部門本月的剩餘可用預算 (單位：新台幣)"""
    print(f"⚙️ [系統日誌] 查詢部門 {department_id} 的剩餘預算...")
    # 模擬 ERP 財務資料庫
    mock_erp = {"ENG-01": 150000, "IT-02": 3000}
    budget = mock_erp.get(department_id, 0)
    return json.dumps({"department_id": department_id, "remaining_budget_ntd": budget})

def auto_approve_request(request_id: str, reason: str) -> str:
    """
    當庫存不足且預算充裕時，直接核准金額在 5 萬元以下的請購單。
    """
    print(f"✅ [系統執行] 請購單 {request_id} 已自動核准。理由：{reason}")
    return json.dumps({"status": "APPROVED", "request_id": request_id})

def escalate_to_manager(request_id: str, reason: str) -> str:
    """
    當預算不足、庫存已有替代品，或請購金額超過 5 萬元時，將請購單升級轉交給人類部門主管簽核。
    """
    print(f"⚠️ [系統執行] 請購單 {request_id} 已轉交主管人工簽核。理由：{reason}")
    return json.dumps({"status": "ESCALATED", "request_id": request_id})

# 建立函數對照表，供後續自動呼叫使用
function_map = {
    "check_inventory": check_inventory,
    "check_department_budget": check_department_budget,
    "auto_approve_request": auto_approve_request,
    "escalate_to_manager": escalate_to_manager
}

# ==========================================
# 步驟 2：打包工具與設定 System Instruction
# ==========================================

purchasing_tools = Tool.from_function([
    check_inventory, check_department_budget, 
    auto_approve_request, escalate_to_manager
])

model = GenerativeModel(
    model_name="gemini-1.5-pro",
    tools=[purchasing_tools],
    system_instruction=(
        "你是營造事業群的 AI 採購審核代理人。你的職責是處理員工的請購單 (PR)。"
        "處理原則："
        "1. 必須先查詢該物品的庫存，如果庫存大於等於請購數量，請駁回並請員工去倉庫領取。"
        "2. 如果庫存不足，必須查詢該部門的剩餘預算。"
        "3. 總金額 = 單價 * 數量。若總金額超過剩餘預算，或者總金額超過 50,000 元，必須呼叫 escalate_to_manager。"
        "4. 若庫存不足且預算充足，且金額小於 50,000 元，請呼叫 auto_approve_request 自動核准。"
    )
)

chat = model.start_chat()

def send_with_auto_tool_calling(chat_session, message_text):
    """自製的自動 Function Calling 迴圈"""
    response = chat_session.send_message(message_text)
    
    # 若模型決定呼叫工具 (可能有多次)
    while response.function_calls:
        function_responses = []
        for function_call in response.function_calls:
            func_name = function_call.name
            args = {k: v for k, v in function_call.args.items()}
            
            if func_name in function_map:
                # 執行本地 Python 函數
                result_str = function_map[func_name](**args)
                result_dict = json.loads(result_str)
            else:
                result_dict = {"error": f"Function {func_name} not found"}
            
            # 將執行結果包裝為 Part 並加回對話中
            function_responses.append(
                Part.from_function_response(
                    name=func_name,
                    response=result_dict
                )
            )
        # 把所有工具的執行結果回傳給模型，讓它進行下一步決策
        response = chat_session.send_message(function_responses)
        
    return response

# ==========================================
# 步驟 3：模擬兩種不同的請購情境
# ==========================================

print("=== 測試情境一：日常低價耗材請購 ===")
request_1 = """
請購單號：PR-202605-001
申請部門：ENG-01 (工程一部)
請購物品：X-3000 感測器
請購數量：10 個
預估單價：2,000 元 (總計 20,000 元)
"""
print(f"📄 收到請購單：\n{request_1}")
response_1 = send_with_auto_tool_calling(chat, request_1)
print(f"\n🤖 [Agent 最終回報] {response_1.text}\n")


print("=== 測試情境二：超出預算的高價設備請購 ===")
request_2 = """
請購單號：PR-202605-002
申請部門：IT-02 (資訊部)
請購物品：高階運算伺服器
請購數量：1 台
預估單價：120,000 元 (總計 120,000 元)
"""
print(f"📄 收到請購單：\n{request_2}")
response_2 = send_with_auto_tool_calling(chat, request_2)
print(f"\n🤖 [Agent 最終回報] {response_2.text}\n")
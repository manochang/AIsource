import vertexai
from vertexai.generative_models import GenerativeModel, Tool, automatic_function_calling
import json

# ==========================================
# 步驟 1：定義外部與內部工具 (Tools)
# 這些是提供給 AI 的「手腳」，讓它能自行獲取資訊
# ==========================================

def search_disaster_news(keyword: str) -> str:
    """
    [外部訊號] 搜尋最新災情新聞，並回傳受影響的供應商名單。
    """
    # 實務上會串接 Google Search API 或新聞 API
    # 這裡以 Mock Data 模擬搜尋結果
    print(f"🔧 [系統日誌] 正在呼叫外部 API 搜尋：{keyword}...")
    mock_news_result = {
        "event": "日本石川縣地震",
        "affected_suppliers": ["Toshiba", "Kaga", "Murata"],
        "status": "工廠停工，預計影響兩週"
    }
    return json.dumps(mock_news_result)

def execute_erp_sql(sql_query: str) -> str:
    """
    [內部查詢] 執行 SQL 查詢企業內部的 ERP 資料庫 (包含採購單與 BOM 表)。
    """
    # 實務上會串接 Cloud SQL 或 BigQuery
    # 這裡以 Mock Data 模擬資料庫回傳結果
    print(f"🔧 [系統日誌] 正在執行 SQL 查詢：\n{sql_query}")
    
    # 模擬 AI 查詢採購單的結果
    if "Toshiba" in sql_query or "Kaga" in sql_query:
        return json.dumps([
            {"po_number": "PO-20260501", "supplier": "Toshiba", "part_no": "IC-5566", "status": "未到貨", "qty": 5000},
            {"po_number": "PO-20260502", "supplier": "Toshiba", "part_no": "IC-5566", "status": "未到貨", "qty": 3000},
            {"po_number": "PO-20260508", "supplier": "Kaga", "part_no": "IC-5566", "status": "未到貨", "qty": 2000}
        ])
    
    # 模擬 AI 查詢 BOM 表的結果
    elif "IC-5566" in sql_query:
        return json.dumps({
            "part_no": "IC-5566",
            "used_in_product": "X-2000 馬達",
            "current_inventory_days": 10,
            "alternative_supplier": "備用供應商 B"
        })
    else:
        return "[]"

# ==========================================
# 步驟 2：初始化模型並綁定工具
# ==========================================

# 將 Python 函式轉換為 Gemini 可用的工具
supply_chain_tools = Tool.from_function([search_disaster_news, execute_erp_sql])

# 初始化 Vertex AI 環境 (請確保已設定好 GCP 專案)
vertexai.init(project="your-project-id", location="asia-east1")

# 建立具有「專家角色」的生成式模型
model = GenerativeModel(
    model_name="gemini-1.5-pro",
    tools=[supply_chain_tools],
    system_instruction=(
        "你是一位專業的供應鏈風險管理專家。"
        "當遇到突發事件時，請遵循以下步驟進行推理 (ReAct)："
        "1. 使用 search_disaster_news 找出受影響的供應商。"
        "2. 使用 execute_erp_sql 查詢這些供應商是否有『未到貨』的採購單及受影響的零件。"
        "3. 再次使用 execute_erp_sql 查詢該零件對應的終端產品 (BOM表)、現有庫存天數與備用供應商。"
        "4. 最終生成一份結構化的風險警示報告。"
    )
)

# ==========================================
# 步驟 3：啟動 Agent 進行任務推理
# ==========================================

# 開啟自動函式呼叫功能 (讓 AI 自己決定何時呼叫、呼叫幾次)
chat = model.start_chat(responder=automatic_function_calling)

# 發送高階指令
user_prompt = "剛剛看到新聞報導日本石川縣發生大地震，請幫我評估這對我們公司的供應鏈是否有風險？"
print(f"👤 使用者：{user_prompt}\n")

response = chat.send_message(user_prompt)

print("🤖 AI 風險評估報告：")
print(response.text)
import vertexai
from vertexai.generative_models import GenerativeModel
import json

# 1. 初始化 GCP 專案環境
vertexai.init(project="your-project-id", location="asia-east1")

# 2. 定義極度嚴格的 JSON Schema (CRM 系統的接收規格)
complaint_schema = {
    "type": "OBJECT",
    "properties": {
        "sentiment_score": {
            "type": "INTEGER", 
            "description": "情緒分數，1 到 10 分。1 代表極度憤怒/不滿，10 代表非常滿意。客訴信通常偏低。"
        },
        "urgency_level": {
            "type": "STRING",
            "description": "緊急程度，僅能輸出：HIGH, MEDIUM, LOW"
        },
        "issue_category": {
            "type": "STRING",
            "description": "問題分類，僅能輸出：Product_Quality(產品品質), Logistics(物流延遲), Billing(帳務問題), Other(其他)"
        },
        "extracted_issue_summary": {
            "type": "STRING",
            "description": "用一句話總結客戶遇到的具體問題 (限 30 字以內)"
        },
        "suggested_reply": {
            "type": "STRING",
            "description": "以得力製造客服主管的口吻，撰寫一封帶有高度同理心的回覆草稿。必須包含安撫情緒、承認問題、以及下一步處理動作。"
        }
    },
    "required": ["sentiment_score", "urgency_level", "issue_category", "extracted_issue_summary", "suggested_reply"]
}

# 3. 載入模型並套用 JSON 設定 (這裡可以使用反應極快的 1.5 Flash 模型)
model = GenerativeModel("gemini-1.5-flash")
generation_config = {
    "response_mime_type": "application/json",
    "response_schema": complaint_schema,
    "temperature": 0.4 # 保留一點溫度以生成具備同理心的回覆，但不過度發散
}

def process_incoming_ticket(customer_email_text: str):
    """處理進件客訴並回傳結構化 JSON"""
    print("📩 收到新客訴，AI 正在進行情緒分診與草稿生成...")
    
    prompt = f"""
    你是一位資深的客服分析系統。請閱讀以下客戶來信，並嚴格按照 JSON 格式輸出分析結果。
    
    【客戶來信內容】
    {customer_email_text}
    """
    
    response = model.generate_content(
        prompt,
        generation_config=generation_config
    )
    
    return json.loads(response.text)

# 4. 模擬執行：一封充滿怒氣的客戶 Email
incoming_email = """
主旨：太扯了！說好昨天要到的 X-2000 馬達在哪裡？
內容：
我真的對你們得力製造非常失望！我們產線現在因為等你們的馬達，已經停工整整半天了！
合約上白紙黑字寫著昨天下午三點前會送達，結果到現在連個鬼影都沒看到，打給業務也不接電話。
如果你們今天下班前沒有給我一個交代，我們不但要扣款，下一季的訂單你們也不用想接了！
請立刻回覆我貨到底在哪裡！！！
"""

# 執行分析
ticket_result = process_incoming_ticket(incoming_email)

# 驗證並印出結果 (模擬 CRM 系統的後台畫面)
print("\n🚨 [CRM 系統自動派單解析]")
print(f"🌡️ 情緒分數：{ticket_result['sentiment_score']} / 10")
print(f"🔥 緊急程度：{ticket_result['urgency_level']}")
print(f"📂 問題分類：{ticket_result['issue_category']}")
print(f"📌 痛點摘要：{ticket_result['extracted_issue_summary']}")

print("\n✍️ [AI 草擬回覆 (等待客服人員一鍵發送)]")
print(ticket_result['suggested_reply'])

# 模擬系統邏輯判斷
if ticket_result['sentiment_score'] <= 3 and ticket_result['urgency_level'] == "HIGH":
    print("\n🔔 [系統觸發動作]：情緒分數過低，已透過 Slack 發送緊急通知給業務處長！")
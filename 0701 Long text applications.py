import vertexai
from vertexai.generative_models import GenerativeModel
import json

# 1. 初始化 GCP 專案環境
vertexai.init(project="your-project-id", location="asia-east1")

# 2. 定義 CRM 洞察報告的 JSON Schema
crm_insight_schema = {
    "type": "OBJECT",
    "properties": {
        "overall_sentiment_trend": {
            "type": "STRING",
            "description": "客戶情緒趨勢，例如：逐漸惡化、保持穩定、由負轉正"
        },
        "core_pain_points": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
            "description": "列出客戶反覆提及的 2-3 個核心痛點"
        },
        "unresolved_issues": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
            "description": "列出目前尚未結案或客戶仍在等待回覆的具體問題"
        },
        "sales_action_plan": {
            "type": "STRING",
            "description": "給即將拜訪該客戶的業務員的具體行動建議"
        }
    },
    "required": ["overall_sentiment_trend", "core_pain_points", "sales_action_plan"]
}

# 3. 載入模型並套用 JSON 設定 (使用 Pro 模型處理長文本推理)
model = GenerativeModel("gemini-1.5-pro")
generation_config = {
    "response_mime_type": "application/json",
    "response_schema": crm_insight_schema,
    "temperature": 0.2 # 保持適度低溫，確保分析的客觀性
}

def analyze_customer_history(history_text: str):
    """分析龐大的客戶歷史對話紀錄"""
    print("🧠 正在吞吐與分析海量歷史對話紀錄...")
    
    prompt = f"""
    你是一位資深的 CRM 客戶關係顧問。
    請詳細閱讀以下客戶與我們公司過去半年的所有 Email 與通話紀錄。
    你需要洞察文字背後的潛台詞，找出客戶真正的痛點，並輸出指定的 JSON 格式。
    
    【客戶歷史紀錄開始】
    {history_text}
    【客戶歷史紀錄結束】
    """
    
    response = model.generate_content(
        prompt,
        generation_config=generation_config
    )
    
    return json.loads(response.text)

# 4. 模擬執行：載入龐大的歷史對話 (實務上會從 CRM 資料庫或 GCS 讀取)
# 這裡以字串示意，實務上 history_text 可能高達數十萬字
simulated_long_history = """
[2025-11-02 Email] 客戶：你們這批 X-2000 馬達的耗電量好像比之前高，能派人來看看嗎？
[2025-11-05 通話紀錄] 客服：有請工程師過去了。客戶表示現場測試確實偏高，工程師說要帶料件回去檢測。
[2025-12-10 Email] 客戶：上次說要檢測的結果呢？我們下個月要趕工，耗電問題沒解決我們不敢大量投產。
[2026-01-15 通話紀錄] 客戶語氣急躁：到底什麼時候能給答覆？我老闆在盯了，如果還是這種效率，我們可能要考慮其他供應商了。
... (中間省略上萬字的往來細節) ...
"""

# 執行分析
insight_result = analyze_customer_history(simulated_long_history)

# 印出分析結果
print("\n📊 客戶洞察分析報告：")
print(f"📈 情緒趨勢：{insight_result['overall_sentiment_trend']}")
print(f"⚠️ 核心痛點：{', '.join(insight_result['core_pain_points'])}")
print(f"🚨 未解決問題：{', '.join(insight_result.get('unresolved_issues', ['無']))}")
print(f"💡 業務攻堅建議：{insight_result['sales_action_plan']}")
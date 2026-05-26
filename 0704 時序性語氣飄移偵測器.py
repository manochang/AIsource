import vertexai
from vertexai.generative_models import GenerativeModel
import json

# 1. 初始化 GCP 專案環境
vertexai.init(project="your-project-id", location="asia-east1")

# 2. 定義流失預測的 JSON Schema
tone_drift_schema = {
    "type": "OBJECT",
    "properties": {
        "drift_detected": {
            "type": "BOOLEAN",
            "description": "是否偵測到語氣明顯轉向負面或冷淡？"
        },
        "churn_risk_level": {
            "type": "STRING",
            "description": "流失風險等級：LOW, MEDIUM, HIGH, CRITICAL"
        },
        "tone_shift_analysis": {
            "type": "STRING",
            "description": "分析客戶語氣在時間軸上的變化過程，並指出關鍵的轉折點。"
        },
        "hidden_frustration_points": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
            "description": "列出客戶沒有明說，但字裡行間暗示的不滿或痛點。"
        },
        "recommended_intervention": {
            "type": "STRING",
            "description": "給客戶成功經理 (CSM) 或業務主管的介入與挽回建議。"
        }
    },
    "required": ["drift_detected", "churn_risk_level", "tone_shift_analysis", "recommended_intervention"]
}

# 3. 載入模型並套用 JSON 設定 (使用具備強大推理能力的 Pro 模型)
model = GenerativeModel("gemini-1.5-pro")
generation_config = {
    "response_mime_type": "application/json",
    "response_schema": tone_drift_schema,
    "temperature": 0.2
}

def analyze_tone_drift(chronological_emails: str):
    """分析時間軸上的 Email 紀錄，偵測語氣飄移與流失風險"""
    print("🕵️ 正在進行跨時間軸的語氣飄移分析 (Tone Drift Analysis)...")
    
    prompt = f"""
    你是一位頂尖的 B2B 客戶成功專家與心理學家。
    請閱讀以下同一位客戶按時間順序排列的歷史通訊紀錄。
    你的任務不是單純總結內容，而是要分析客戶「溝通語氣 (Tone)、長度、用詞」隨時間的細微變化。
    請特別注意客戶是否從熱情轉為冷漠、從協作轉為要求，這通常是流失的前兆。

    【客戶歷史通訊紀錄 (按時間排序)】
    {chronological_emails}
    """
    
    response = model.generate_content(
        prompt,
        generation_config=generation_config
    )
    
    return json.loads(response.text)

# 4. 模擬執行：某關鍵客戶的歷史軌跡
communication_timeline = """
[2025-10-01] (客戶端 研發副總)
信件內容：王處長您好！這次你們家送來的 IC-5566 樣品測試結果出爐了，數據表現非常亮眼，完全符合我們新馬達的需求。我們研發團隊都很滿意。期待下週的簽約儀式，以後就拜託貴司多多幫忙了！

[2025-11-15] (客戶端 研發副總)
信件內容：老王，不好意思打擾。這批交貨的良率好像比樣品稍微低了一點點 (大約掉 2%)。雖然還在允收範圍內，但能請你們品管工程師幫忙看一下原因嗎？麻煩了，謝謝！

[2026-01-05] (客戶端 研發副總)
信件內容：王處長，附件是本月的良率報告。這已經是連續第二個月在邊緣試探了。我們產線主管昨天開會時表達了擔憂。請貴司務必在本週五前提供正式的 8D 改善報告。

[2026-02-10] (客戶端 研發副總)
信件內容：收到。請確認下批貨的交期。
"""

# 執行分析
risk_report = analyze_tone_drift(communication_timeline)

# 驗證並印出結果
print("\n🚨 [客戶流失風險預警報告]")
print(f"📉 語氣惡化判定：{'是 (TRUE)' if risk_report['drift_detected'] else '否 (FALSE)'}")
print(f"🔥 流失風險等級：{risk_report['churn_risk_level']}")
print(f"📊 飄移軌跡分析：\n{risk_report['tone_shift_analysis']}")

if risk_report.get("hidden_frustration_points"):
    print(f"⚠️ 潛在隱患：{', '.join(risk_report['hidden_frustration_points'])}")

print(f"💡 建議挽回行動：\n{risk_report['recommended_intervention']}")
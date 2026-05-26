import vertexai
from vertexai.generative_models import GenerativeModel
import json

# 1. 初始化 GCP 專案環境
vertexai.init(project="your-project-id", location="asia-east1")

# 定義裁判 AI 的輸出 Schema (嚴格要求給出分數與理由)
evaluation_schema = {
    "type": "OBJECT",
    "properties": {
        "groundedness_score": {"type": "INTEGER", "description": "忠實度評分 (1-5分)。5分代表完全沒有幻覺。"},
        "answer_relevance_score": {"type": "INTEGER", "description": "回答相關性評分 (1-5分)。5分代表完美解答。"},
        "critique": {"type": "STRING", "description": "裁判的詳細講評，說明為何給出這個分數。"}
    },
    "required": ["groundedness_score", "answer_relevance_score", "critique"]
}

# 2. 召喚嚴格的裁判大腦 (必須使用推理能力最強的模型)
judge_model = GenerativeModel("gemini-1.5-pro")

def evaluate_ai_response(user_question: str, retrieved_context: str, ai_answer: str):
    """
    使用 LLM-as-a-Judge 架構，為 AI 的回答進行客觀評分
    """
    print("⚖️ [AI 裁判] 正在對話紀錄進行深度邏輯審查...")
    
    prompt = f"""
    你是一位極度嚴苛的企業 AI 系統評測專家。
    請根據【參考資料】來評估【AI 的回答】是否妥善解決了【使用者的問題】。
    
    【使用者的問題】：{user_question}
    【參考資料 (Ground Truth)】：{retrieved_context}
    【AI 的回答】：{ai_answer}
    
    評分標準：
    - Groundedness (忠實度)：AI 的回答是否 100% 來自參考資料？若有自己發明內容，請給低分。
    - Answer Relevance (回答相關性)：是否直接回答了問題，且沒有廢話？
    
    請以 JSON 格式給出你的評分與講評。
    """
    
    response = judge_model.generate_content(
        prompt,
        generation_config={
            "response_mime_type": "application/json", 
            "response_schema": evaluation_schema,
            "temperature": 0.0 # 裁判必須絕對冷靜客觀
        }
    )
    
    return json.loads(response.text)

# ==========================================
# 模擬執行：評估一筆有「幻覺」瑕疵的 AI 回答
# ==========================================
question = "請問申請高空作業許可證需要幾天前提出？"
context = "依據工安管理辦法第 14 條：高空作業許可證須於作業前 3 個工作日向安衛室提出申請。"

# 假設這是我們正在測試的初階 AI，它產生了幻覺 (自己發明了罰款規定)
bad_ai_answer = "您好，高空作業許可證需要提前 3 個工作日申請。另外提醒您，如果未申請就施工，將被處以新台幣五萬元的罰款喔！"

evaluation_result = evaluate_ai_response(question, context, bad_ai_answer)

print("\n📊 [AI 自動評測報告]")
print("-" * 50)
print(f"✅ 忠實度 (Groundedness): {evaluation_result['groundedness_score']} / 5")
print(f"🎯 相關性 (Answer Relevance): {evaluation_result['answer_relevance_score']} / 5")
print(f"📝 裁判講評:\n{evaluation_result['critique']}")
print("-" * 50)
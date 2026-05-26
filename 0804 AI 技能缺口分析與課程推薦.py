import vertexai
from vertexai.generative_models import GenerativeModel
import json

# 1. 初始化 GCP 專案環境
vertexai.init(project="your-project-id", location="asia-east1")

# 2. 定義技能分析與推薦的 JSON Schema
training_recommendation_schema = {
    "type": "OBJECT",
    "properties": {
        "identified_gaps": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
            "description": "分析出的關鍵技能缺口 (Gap)"
        },
        "recommended_courses": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "course_id": {"type": "STRING"},
                    "course_name": {"type": "STRING"},
                    "reason_for_recommendation": {"type": "STRING", "description": "為什麼這堂課能補齊缺口？"}
                }
            }
        },
        "expected_outcome": {
            "type": "STRING",
            "description": "完成這些培訓後，預期能達到的能力提升目標"
        }
    },
    "required": ["identified_gaps", "recommended_courses", "expected_outcome"]
}

# 3. 載入模型並套用 JSON 設定 (建議使用 Pro 模型處理多文本對比)
model = GenerativeModel("gemini-1.5-pro")
generation_config = {
    "response_mime_type": "application/json",
    "response_schema": training_recommendation_schema,
    "temperature": 0.2
}

def generate_learning_path(employee_profile: str, target_role_jd: str, course_catalog: str):
    """執行技能缺口分析並推薦課程"""
    print("🧠 AI 導師正在進行技能缺口分析與路徑規劃...")
    
    prompt = f"""
    你是一位專業的企業人才發展(L&D)顧問。請執行以下任務：
    1. 對比【員工目前技能】與【目標職位需求】，找出 2-3 個關鍵技能缺口。
    2. 從提供的【內部課程目錄】中，挑選最適合的課程進行推薦。
    3. 輸出結構化的 JSON 建議報告。

    【員工目前技能】
    {employee_profile}

    【目標職位需求 (Target Role)】
    {target_role_jd}

    【內部課程目錄】
    {course_catalog}
    """
    
    response = model.generate_content(
        prompt,
        generation_config=generation_config
    )
    
    return json.loads(response.text)

# ==========================================
# 模擬執行：內部資深助理晉升 AI 應用專員的培訓規劃
# ==========================================

# 1. 員工目前的背景
current_profile = "擅長 ERP 資料輸入與表單管理，熟悉 Excel 基本操作，對 AI 有強烈好奇心但無編程基礎。"

# 2. 目標職位的 JD
target_jd = "職位：AI 流程自動化專員。需求：需具備基礎 Python 編程、能理解 Prompt Engineering、具備 Vibe Coding 理念，能操作 Vertex AI 平台進行初步模型測試。"

# 3. 內部課程目錄
catalog = """
- COURSE_001: Excel 高階公式與樞紐分析
- COURSE_002: Python 與企業自動化入門 (10小時)
- COURSE_003: 氣氛編程 (Vibe Coding) 與 AI Agent 實作
- COURSE_004: 專案管理 (PMP) 核心實務
"""

# 執行分析
recommendation = generate_learning_path(current_profile, target_jd, catalog)

# 驗證並印出結果
print("\n🎓 [AI 學習導航報告]")
print(f"📌 偵測到的技能缺口：{', '.join(recommendation['identified_gaps'])}")
print("📘 推薦學習課程：")
for course in recommendation['recommended_courses']:
    print(f"   - {course['course_name']} : {course['reason_for_recommendation']}")
print(f"🎯 預期目標：{recommendation['expected_outcome']}")
import vertexai
from vertexai.preview.generative_models import GenerativeModel, Part
from vertexai.preview import generative_models
import datetime

# 1. 初始化 GCP 專案環境
vertexai.init(project="your-project-id", location="asia-east1")

# 2. 模擬一本超過 32,000 Tokens 的大部頭企業法規規章 (此處以長文字示意)
# 實務上可從 Google Cloud Storage (GCS) 讀取大型 PDF 或純文字檔
mega_corporate_manual = """
【得力營造安全衛生管理規章大百科】
第一章：高空作業規範... (此處省略三萬字安全守則與Few-Shot範例)...
修正日期：2026年度最新版。
"""

def create_and_query_with_cache():
    print("📦 步驟 1：正在雲端為長文本規章建立 Context Cache...")
    
    # 建立快取內容，並設定生存時間 (TTL)
    # 這裡設定該快取在記憶體中存放 1 小時
    cached_content = generative_models.CachedContent.create(
        model_name="gemini-1.5-pro",
        contents=[mega_corporate_manual],
        ttl=datetime.timedelta(minutes=60),
        display_name="construction_safety_manual_v1"
    )
    
    print(f"✅ 快取建立成功！快取識別碼 (ID): {cached_content.name}")
    print(f"⏳ 快取過期時間: {cached_content.expire_time}")
    print("-" * 50)
    
    # 3. 步驟 2：利用該快取實例化 GenerativeModel
    # 注意：此時模型直接綁定快取大腦，不需每次都傳送三萬字
    cached_model = GenerativeModel(
        model_name="gemini-1.5-pro",
        cached_content=cached_content
    )
    
    # 4. 步驟 3：模擬員工進行連續的日常高頻率問答
    employee_question_1 = "請幫我查一下，如果在 5 公尺高的外牆施工，安全帶應該怎麼固定？"
    print(f"👤 員工提問 1: {employee_question_1}")
    
    response_1 = cached_model.generate_content(employee_question_1)
    print(f"🤖 AI 依據快取法規回覆: \n{response_1.text}\n")
    print("💰 [系統提示] 本次呼叫已成功命中快取，輸入 Token 費用享受 2 折優惠！")
    print("-" * 50)
    
    employee_question_2 = "續上題，當天風速如果達到幾級，我們必須立刻停止高空作業？"
    print(f"👤 員工提問 2: {employee_question_2}")
    
    response_2 = cached_model.generate_content(employee_question_2)
    print(f"🤖 AI 依據快取法規回覆: \n{response_2.text}")
    
    return cached_content.name

cache_id = create_and_query_with_cache()
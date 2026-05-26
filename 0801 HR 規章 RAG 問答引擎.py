import vertexai
from vertexai.generative_models import GenerativeModel
# 實務上會搭配 Vector DB (如 ChromaDB, Pinecone 或 Google Cloud Vector Search)
# 這裡為了展示核心邏輯，我們使用一個模擬的檢索函式

# 1. 初始化 GCP 專案環境
vertexai.init(project="your-project-id", location="asia-east1")

# 2. 載入模型 (這裡使用 Gemini 1.5 Flash，因為有給定參考資料，不需要太複雜的推理，速度優先)
model = GenerativeModel("gemini-1.5-flash")

def mock_vector_search(user_query: str) -> str:
    """
    [模擬向量檢索] 
    實務上，這裡會先將 user_query 轉為 Embedding (向量)，
    然後去 Vector DB 中撈取最相似的 Top-K 文件段落。
    """
    print(f"🔍 [系統底層] 正在向量資料庫中搜尋與「{user_query}」相關的規章段落...")
    
    # 模擬撈取出來的公司內部規章 (Chunks)
    retrieved_chunks = """
    文件來源：【2026年員工請假管理辦法.pdf】第 3 節第 2 條
    內容：員工因普通傷害、疾病或生理原因必須治療或休養者，得請普通傷病假。一年內未超過三十日部分，工資折半發給。若本公司正式員工任職滿一年以上，享有每年 5 天之「全薪病假」。
    
    文件來源：【2026年員工請假管理辦法.pdf】第 3 節第 5 條
    內容：申請連續 3 日(含)以上之病假，必須檢附地區級(含)以上醫院開立之診斷證明書，否則將以事假計扣。
    """
    return retrieved_chunks

def answer_hr_question(employee_question: str):
    """RAG 核心處理流程"""
    
    # 步驟 A：檢索 (Retrieve) - 找出相關規章
    retrieved_context = mock_vector_search(employee_question)
    
    # 步驟 B：組合 Prompt (Augment) - 設立防幻覺護欄
    prompt = f"""
    你是一位專業、嚴謹且語氣友善的企業 HR 助理。
    請【完全且僅能】依據以下提供的「公司內部參考規章」來回答員工的問題。
    
    【防幻覺嚴格規範】
    1. 如果參考規章中沒有提到答案，請直接回答：「很抱歉，目前的規章資料庫中沒有相關資訊，建議您直接詢問 HR 部門分機 1234。」絕對不可以自己編造答案。
    2. 回答時，必須在句尾標註「參考來源」，以示負責。
    
    【公司內部參考規章】
    {retrieved_context}
    
    【員工提問】
    {employee_question}
    """
    
    # 步驟 C：生成答案 (Generate)
    print("🧠 [大腦運算] Gemini 正在閱讀規章並生成精確回覆...")
    response = model.generate_content(
        prompt,
        generation_config={"temperature": 0.0} # 溫度設為 0，確保答案絕對精準且不具備隨機性
    )
    
    return response.text

# ==========================================
# 模擬執行：員工在企業內部通訊軟體 (如 Teams/Slack) 提問
# ==========================================
employee_query = "我下週要動個小手術，大概需要請假 4 天在家休養，請問薪水怎麼算？需要準備什麼證明嗎？"
print(f"👤 員工提問：{employee_query}\n")

# 執行 RAG 問答
bot_reply = answer_hr_question(employee_query)

print("🤖 [HR 助理回覆]")
print("-" * 50)
print(bot_reply)
print("-" * 50)
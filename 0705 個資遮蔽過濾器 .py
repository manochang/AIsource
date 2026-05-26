import vertexai
from vertexai.generative_models import GenerativeModel
import re

# 1. 初始化 GCP 專案環境
vertexai.init(project="your-project-id", location="asia-east1")
model = GenerativeModel("gemini-1.5-flash")

def sanitize_pii(text: str) -> str:
    """
    [清洗中介層] 在送給 AI 之前，將文字中的敏感個資替換為安全代碼
    """
    # 遮蔽 Email (例如將 john.doe@email.com 替換為 [EMAIL_HIDDEN])
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    text = re.sub(email_pattern, '[EMAIL_HIDDEN]', text)
    
    # 遮蔽台灣手機號碼 (例如 0912-345-678 替換為 [PHONE_HIDDEN])
    phone_pattern = r'09\d{2}-?\d{3}-?\d{3}'
    text = re.sub(phone_pattern, '[PHONE_HIDDEN]', text)
    
    # 遮蔽身分證字號 (例如 A123456789 替換為 [ID_HIDDEN])
    id_pattern = r'[A-Z][12]\d{8}'
    text = re.sub(id_pattern, '[ID_HIDDEN]', text)
    
    # 實務上可擴充更多規則，如信用卡號、地址等
    return text

def safe_sentiment_analysis(raw_customer_text: str):
    """安全的情緒分析流程"""
    
    # 步驟 A：在本地端進行資料脫敏 (資料尚未離開內網)
    print("🛡️ [系統安全] 正在進行個資清洗...")
    sanitized_text = sanitize_pii(raw_customer_text)
    print(f"清洗後的安全文本：\n{sanitized_text}\n")
    
    # 步驟 B：將「乾淨」的文本送給雲端 AI 模型
    print("🧠 [雲端運算] 將脫敏文本送交 Gemini 分析...")
    prompt = f"請分析以下客訴信件的情緒與主要訴求：\n{sanitized_text}"
    response = model.generate_content(prompt)
    
    return response.text

# ==========================================
# 模擬執行：一封包含大量個資的真實客訴信
# ==========================================
raw_email = """
您好，我是陳大文，身分證字號 A198765432。
我昨天用信用卡訂了你們的馬達，結果都沒收到確認信！
有問題請盡快打我的私人手機 0988-123-456 或是寄到我的備用信箱 david.chen.1988@gmail.com 跟我聯絡。
你們的服務態度真的非常有待加強！
"""

# 執行安全分析流程
analysis_result = safe_sentiment_analysis(raw_email)

print("📊 [AI 分析結果]")
print("-" * 40)
print(analysis_result)
print("-" * 40)
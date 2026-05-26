import vertexai
from vertexai.generative_models import GenerativeModel
import json

# 1. 初始化 GCP 專案環境
vertexai.init(project="your-project-id", location="asia-east1")

# 2. 載入模型 (生成文案建議使用具備高創造力的 Pro 模型)
model = GenerativeModel("gemini-1.5-pro")

def generate_sales_email(sales_rep_style: str, client_context: str, product_highlight: str):
    """根據業務員風格與客戶脈絡，生成客製化推銷信"""
    print("✍️ Sales Copilot 正在模仿您的語氣撰寫信件...")
    
    prompt = f"""
    你現在是得力製造的頂尖業務員。你的任務是撰寫一封 B2B 產品推銷/跟進信件。
    請你完全捨棄 AI 常用的客套話（如：希望您一切都好、這封信旨在介紹...），並嚴格模仿以下【業務員風格範例】的語氣、長度與用詞習慣。

    【業務員風格範例】
    {sales_rep_style}

    【當前客戶脈絡 (來自 CRM)】
    {client_context}

    【本次想推廣的產品亮點】
    {product_highlight}

    請綜合以上資訊，寫出一封自然、專業且能引起客戶回信興趣的 Email。
    """
    
    # 使用預設設定生成文字
    response = model.generate_content(prompt)
    
    return response.text

# ==========================================
# 模擬執行：業務部老王 (John) 的真實場景
# ==========================================

# 1. 抓取老王過去寫的信 (提取他的寫作 DNA)
johns_style_examples = """
範例 1：
「陳總您好，上次在展會聊到貴司第三季要擴線，時間應該差不多了。我們最近進了一批精度更高的伺服馬達，良率表現很好，滿適合你們新產線的。下週二下午我剛好去台中，順道過去給您看一下數據？」

範例 2：
「林經理，附件是您要的報價單。這批料比較急，我已經請廠長幫忙安插產能了。如果有問題隨時打我手機，謝謝啦。」

分析老王風格：口語化、單刀直入、喜歡約實體碰面、展現行動力與人情味，不喜歡長篇大論。
"""

# 2. 來自 CRM 的客戶背景 (熱菜)
current_client = """
客戶名稱：大展營造 - 採購部 張協理
過去互動：去年買過我們的一般型馬達，最近他們公司標到一個豪宅建案，正在尋找支援 AIoT 智慧聯網功能的建材與設備。
"""

# 3. 準備推銷的產品資訊 (備料)
new_product = """
產品：X-3000 智慧聯網馬達
亮點：內建感測器，可連上雲端 ERP 即時監控耗能與預測保養時間，非常適合高端建案的智慧家庭整合。
"""

# 執行生成
draft_email = generate_sales_email(johns_style_examples, current_client, new_product)

# 印出草稿供業務員確認
print("\n📧 [Sales Copilot 為您準備的草稿]")
print("-" * 40)
print(draft_email)
print("-" * 40)
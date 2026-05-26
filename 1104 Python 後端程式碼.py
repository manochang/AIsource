import vertexai
from vertexai.generative_models import GenerativeModel
import yaml

# 1. 初始化 GCP 專案環境
vertexai.init(project="your-project-id", location="asia-east1")

def load_prompt_config(file_path: str) -> dict:
    """從 YAML 檔案載入 Prompt 設定"""
    with open(file_path, 'r', encoding='utf-8') as file:
        return yaml.safe_load(file)

def generate_customer_reply(user_query: str, retrieved_knowledge: str):
    """
    動態注入變數並呼叫 Gemini 模型
    """
    # 載入當前正式版本的 Prompt 設定檔
    config = load_prompt_config("prompts/customer_service_v1.yaml")
    print(f"⚙️ 系統日誌：成功載入 Prompt 版本 {config['version']} (維護者: {config['author']})")
    
    # 組合 System Instruction
    full_system_instruction = config['system_instruction'] + "\n" + config['output_format']
    
    # 動態替換 Template 中的變數
    final_prompt = config['template'].format(
        user_query=user_query,
        retrieved_knowledge=retrieved_knowledge
    )
    
    # 實例化模型並套用設定
    model = GenerativeModel(
        "gemini-1.5-pro",
        system_instruction=full_system_instruction
    )
    
    response = model.generate_content(
        final_prompt,
        generation_config={"temperature": 0.2}
    )
    
    return response.text

# ==========================================
# 模擬執行：處理客戶客訴
# ==========================================
query = "你們的 AIoT 感測器買來才兩個月就無法連線，到底怎麼回事？"
knowledge = "X-3000 感測器若發生連線中斷，請先引導客戶長按 Reset 鍵 10 秒。若仍無效，保固期內（一年）可免費換新。"

reply = generate_customer_reply(query, knowledge)

print("\n📩 [AI 客服回覆]")
print("-" * 50)
print(reply)
print("-" * 50)
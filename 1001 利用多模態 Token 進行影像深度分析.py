import vertexai
from vertexai.generative_models import GenerativeModel, Part
import time

# 1. 初始化環境
vertexai.init(project="your-project-id", location="asia-east1")

# 2. 載入具備多模態能力的模型
model = GenerativeModel("gemini-1.5-pro")

def analyze_site_video(video_uri: str, query: str):
    """
    分析存放在 Google Cloud Storage 上的長影片
    """
    print(f"🎬 正在讓 Gemini 觀看影片：{video_uri}...")
    
    # 將影片封裝為 Part 物件 (Gemini 原生支援 GCS 連結)
    video_part = Part.from_uri(
        mime_type="video/mp4",
        uri=video_uri
    )
    
    # 組合多模態 Prompt
    prompt = f"""
    請作為專業的營造監工助理，仔細分析這段縮時攝影影片。
    任務：
    1. 列出影片中所有施工人員是否皆有佩戴安全帽？若無，請標註發生的時間點。
    2. 總結目前的施工進度（例如：模板組裝、灌漿準備等）。
    3. 偵測是否有任何明顯的工安隱患（例如：明火操作未設滅火器）。
    
    具體問題：{query}
    """
    
    # 執行推理 (影片處理較耗時，建議適度調整 timeout)
    response = model.generate_content([prompt, video_part])
    
    return response.text

# ==========================================
# 模擬執行：分析工地監控影片
# ==========================================
# 假設影片已上傳至 GCS
video_gcs_path = "gs://your-bucket/site-monitoring-2026-05-10.mp4"
user_question = "請問吊車在什麼時候開始進行鋼筋吊掛作業？"

# 獲取 AI 視覺分析報告
analysis_report = analyze_site_video(video_gcs_path, user_question)

print("\n📊 [Gemini 多模態分析報告]")
print("-" * 50)
print(analysis_report)
print("-" * 50)
import streamlit as st
import google.generativeai as genai
# ...他のインポート...

# --- 1. APIキーの設定 ---
# st.secrets を使うことで、GitHub上のコードにはキーが残りません
if "GEMINI_API_KEY" in st.secrets:
    genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
else:
    st.error("APIキーが設定されていません。Streamlit CloudのSecrets設定を確認してください。")
    st.stop() # キーがない場合はここで処理を止める

st.title("📸 手書きカレンダー登録くん")

# カメラ入力
img_file = st.camera_input("カレンダーの写真を撮ってください")

if img_file:
    # Gemini 1.5 Flashモデルの準備（画像認識に強い）
    model = genai.GenerativeModel('gemini-1.5-flash')
    
    # AIへの指示（プロンプト）
    prompt = """
    この画像からカレンダーの予定をすべて抽出してください。
    出力は必ず以下のJSONフォーマットのみで返してください。余計な解説は不要です。
    [
      {"summary": "予定名", "start": "YYYY-MM-DD HH:MM"},
      {"summary": "予定名", "start": "YYYY-MM-DD HH:MM"}
    ]
    ※時間は不明な場合は 09:00 としてください。
    """
    
    with st.spinner("AIがカレンダーを読み取っています..."):
        # 画像をAIに送信
        image_data = img_file.getvalue()
        response = model.generate_content([prompt, {"mime_type": "image/jpeg", "data": image_data}])
        
        try:
            # AIの回答（文字列）をリストに変換
            # ```json ... ``` のような装飾を消してパース
            clean_json = response.text.replace('```json', '').replace('```', '').strip()
            schedules = json.loads(clean_json)
            
            # --- 2. .icsファイルの作成 ---
            cal = Calendar()
            for item in schedules:
                event = Event()
                event.add('summary', item['summary'])
                dt = datetime.strptime(item['start'], '%Y-%m-%d %H:%M')
                event.add('dtstart', dt)
                # 1時間の予定とする
                event.add('dtend', dt.replace(hour=dt.hour + 1))
                cal.add_component(event)
            
            st.success(f"{len(schedules)}件の予定を見つけました！")
            
            # --- 3. ダウンロードボタン ---
            st.download_button(
                label="📅 スマホのカレンダーに登録する",
                data=cal.to_ical(),
                file_name="kare_schedule.ics",
                mime="text/calendar"
            )
            
        except Exception as e:
            st.error("読み取りに失敗しました。もう一度はっきり撮ってみてください。")
            st.write(response.text) # デバッグ用


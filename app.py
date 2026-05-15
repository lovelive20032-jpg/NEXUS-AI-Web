import os
import io
import requests
from flask import Flask, render_template, request, send_file, jsonify

app = Flask(__name__)

# رابط الموديل الخاص بك مباشرة على Hugging Face
API_URL = "https://api-inference.huggingface.co/models/Woundedlovers/NEXUS-AI-v1"
# قراءة الـ Token بشكل آمن من إعدادات Render
HF_TOKEN = os.getenv("HF_TOKEN")
headers = {"Authorization": f"Bearer {HF_TOKEN}"}

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate_image():
    if not HF_TOKEN:
        return jsonify({"error": "HF_TOKEN غير معرف في إعدادات السيرفر"}), 500

    data = request.get_json()
    prompt = data.get("prompt", "")

    if not prompt:
        return jsonify({"error": "الرجاء كتابة وصف للصورة"}), 400

    # إرسال الطلب إلى Hugging Face API ليقوم بالتوليد السحابي المجاني
    try:
        response = requests.post(API_URL, headers=headers, json={"inputs": prompt})
        
        # إذا كان الموديل في وضع الاستعداد (مستيقظ)
        if response.status_code == 200:
            return send_file(io.BytesIO(response.content), mimetype='image/png')
        
        # إذا كان الموديل يحتاج وقت للتحميل (شائع في الموديلات المرفوعة حديثاً)
        elif response.status_code == 503:
            return jsonify({"error": "الموديل قيد التحميل الآن على سيرفرات Hugging Face، يرجى المحاولة بعد دقيقة."}), 503
        else:
            return jsonify({"error": "فشل في توليد الصورة", "details": response.text}), response.status_code
            
    except Exception as e:
        return jsonify({"error": f"حدث خطأ في السيرفر: {str(e)}"}), 500

if __name__ == '__main__':
    # تشغيل السيرفر على البورت المتاح من Render
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
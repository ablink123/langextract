import sys
import os
import traceback
import time
from flask import Flask, request, jsonify
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
load_dotenv()

import langextract as lx

app = Flask(__name__)

# 简单速率限制（每分钟最多20次）
RATE_LIMIT = 20
rate_limit_window = 60
request_times = []

def is_rate_limited():
    now = time.time()
    # 清理过期请求
    while request_times and request_times[0] < now - rate_limit_window:
        request_times.pop(0)
    if len(request_times) >= RATE_LIMIT:
        return True
    request_times.append(now)
    return False

@app.route('/api/extract', methods=['POST'])
def extract():
    if is_rate_limited():
        return jsonify({'status': 'error', 'message': 'Rate limit exceeded'}), 429
    try:
        data = request.get_json(force=True)
        text = data.get('text', '')
        prompt = data.get('prompt', '')
        examples = data.get('examples', [])
        model_id = data.get('model_id', 'gemini-2.5-flash')

        result = lx.extract(
            text_or_documents=text,
            prompt_description=prompt,
            examples=examples,
            model_id=model_id,
        )
        return jsonify({'status': 'success', 'data': result.__dict__})
    except Exception as e:
        # 错误日志
        with open('/tmp/error_log.txt', 'a', encoding='utf-8') as logf:
            logf.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {traceback.format_exc()}\n")
        return jsonify({'status': 'error', 'message': str(e)}), 500

# Vercel自动调用app对象
handler = app

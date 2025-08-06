# 导入必要的库
import langextract as lx
import textwrap
import os
from flask import Flask, request, render_template_string

# --- 核心提取与可视化函数 ---
def perform_extraction(input_text: str) -> str:
    """接收文本，执行提取和对齐，并返回最终的可视化HTML字符串。"""

    # 1. 定义Prompt和示例 (与之前脚本相同)
    prompt = textwrap.dedent("""
        按出现顺序从法律合同中提取关键信息，包括责任方、日期、金额和重要合同条款。
        请使用文本中的确切文字进行提取，不要进行任何改写或重叠。
        为每个提取的实体提供有意义的属性，以增加上下文信息。""")
    
    examples = [
        lx.data.ExampleData(
            text="本服务合同由甲方“创新科技有限公司”与乙方“数据处理中心”于2024年10月26日签订。合同总金额为50,000美元。任何一方违反保密协议，需支付10,000美元的违约金。",
            extractions=[
                lx.data.Extraction(extraction_class="责任方", extraction_text="甲方“创新科技有限公司”", attributes={"角色": "甲方"}),
                lx.data.Extraction(extraction_class="责任方", extraction_text="乙方“数据处理中心”", attributes={"角色": "乙方"}),
                lx.data.Extraction(extraction_class="日期", extraction_text="2024年10月26日", attributes={"日期类型": "合同签订日"}),
                lx.data.Extraction(extraction_class="金额", extraction_text="50,000美元", attributes={"货币": "美元", "款项类型": "合同总金额"}),
                lx.data.Extraction(extraction_class="重要合同条款", extraction_text="任何一方违反保密协议，需支付10,000美元的违约金。", attributes={"条款类型": "违约责任"}),
            ]
        )
    ]

    # 2. 运行提取
    result = lx.extract(
        text_or_documents=input_text,
        prompt_description=prompt,
        examples=examples,
        model_id="gemini-2.5-flash",
    )

    # 3. 手动对齐修复
    source_text = result.text
    for extraction in result.extractions:
        if extraction.char_interval is None:
            start_pos = source_text.find(extraction.extraction_text)
            if start_pos != -1:
                end_pos = start_pos + len(extraction.extraction_text)
                extraction.char_interval = lx.data.CharInterval(start_pos=start_pos, end_pos=end_pos)
                extraction.alignment_status = lx.data.AlignmentStatus.MATCH_EXACT

    # 4. 生成可视化HTML
    temp_jsonl_path = "temp_extraction.jsonl"
    lx.io.save_annotated_documents([result], output_name=os.path.basename(temp_jsonl_path), output_dir=".")
    
    html_output = lx.visualize(temp_jsonl_path, show_progress=False)
    html_string = str(html_output.data) if hasattr(html_output, 'data') else str(html_output)

    # 5. 清理临时文件
    os.remove(temp_jsonl_path)

    return html_string

# --- Flask Web应用定义 ---
app = Flask(__name__)

# --- 网页模板 ---
INDEX_PAGE_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>合同智能审查工具</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 0; background-color: #f8f9fa; }
        .container { max-width: 900px; margin: 2em auto; padding: 2em; background-color: white; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
        h1 { color: #333; }
        textarea {
            width: 100%;
            height: 400px;
            padding: 10px;
            border: 1px solid #ccc;
            border-radius: 4px;
            font-size: 16px;
            line-height: 1.6;
            margin-bottom: 1em;
            box-sizing: border-box;
        }
        .submit-btn {
            display: block;
            width: 100%;
            padding: 15px;
            font-size: 18px;
            font-weight: bold;
            color: white;
            background-color: #007bff;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            transition: background-color 0.2s;
        }
        .submit-btn:hover { background-color: #0056b3; }
        .submit-btn:disabled { background-color: #5a9eec; cursor: not-allowed; }
        #loader {
            text-align: center;
            padding: 40px 0;
        }
        .spinner {
            border: 8px solid #f3f3f3; /* Light grey */
            border-top: 8px solid #3498db; /* Blue */
            border-radius: 50%;
            width: 60px;
            height: 60px;
            animation: spin 1s linear infinite;
            margin: 0 auto 20px auto;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>合同智能审查工具</h1>
        <p>请在下方文本框中粘贴您的合同全文，然后点击“开始审查”按钮。</p>
        <form id="contract-form" action="/extract" method="post">
            <textarea name="contract_text" placeholder="在此处粘贴合同文本..."></textarea>
            <input type="submit" class="submit-btn" value="开始审查">
        </form>
        <div id="loader" style="display:none;">
            <div class="spinner"></div>
            <p>正在处理审查内容，请稍等...</p>
        </div>
    </div>

    <script>
        document.getElementById('contract-form').addEventListener('submit', function(event) {
            // 检查文本框是否为空
            const textArea = this.querySelector('textarea[name="contract_text"]');
            if (textArea.value.trim() === '') {
                alert('请粘贴合同文本后再提交！');
                event.preventDefault(); // 阻止表单提交
                return;
            }

            // 禁用按钮并显示加载动画
            const submitBtn = this.querySelector('.submit-btn');
            const loader = document.getElementById('loader');
            
            submitBtn.disabled = true;
            submitBtn.value = '处理中...';
            
            // 隐藏表单，显示加载器
            this.style.display = 'none';
            loader.style.display = 'block';
        });
    </script>
</body>
</html>
"""

# --- Web服务器路由 ---

@app.route('/')
def index():
    return render_template_string(INDEX_PAGE_TEMPLATE)

@app.route('/extract', methods=['POST'])
def extract_contract():
    contract_text = request.form.get('contract_text', '')
    if not contract_text.strip():
        return "错误：提交的合同文本不能为空。请返回重试。", 400
    
    try:
        visualization_html = perform_extraction(contract_text)
        return visualization_html
    except Exception as e:
        return f"处理过程中发生错误: <pre>{str(e)}</pre>", 500

# --- 启动服务器 ---
if __name__ == '__main__':
    print("服务器已启动，请在浏览器中访问 http://127.0.0.1:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
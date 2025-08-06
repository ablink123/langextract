import langextract as lx
import textwrap
import json
import os
import webbrowser

# 1. 定义清晰的中文 prompt
prompt = textwrap.dedent("""\
    按出现顺序从法律合同中提取关键信息，包括责任方、日期、金额和重要合同条款。
    请使用文本中的确切文字进行提取，不要进行任何改写或重叠。
    为每个提取的实体提供有意义的属性，以增加上下文信息.""")

# 2. 使用 Demo_Contract.md 中的示例来指导模型
examples = [
    lx.data.ExampleData(
        text=
      """本服务合同由甲方“创新科技有限公司”与乙方“数据处理中心”于2024年10月26日签订。合同总金额为人民币50,000元，乙方须在合同生效后三个工作日内支付。任何一方未经对方书面同意，不得向第三方泄露本合同的任何内容。""",
        extractions=[
            lx.data.Extraction(
                extraction_class="责任方",
                extraction_text="甲方“创新科技有限公司”",
                attributes={"角色": "甲方"},
            ),
            lx.data.Extraction(
                extraction_class="责任方",
                extraction_text="乙方“数据处理中心”",
                attributes={"角色": "乙方"},
            ),
            lx.data.Extraction(
                extraction_class="日期",
                extraction_text="2024年10月26日",
                attributes={"日期类型": "合同签订日"},
            ),
            lx.data.Extraction(
                extraction_class="金额",
                extraction_text="人民币50,000元",
                attributes={"款项性质": "合同总价", "货币单位": "人民币"},
            ),
            lx.data.Extraction(
                extraction_class="合同条款",
                extraction_text="乙方须在合同生效后三个工作日内支付",
                attributes={"条款类型": "付款条款"},
            ),
            lx.data.Extraction(
                extraction_class="合同条款",
                extraction_text="任何一方未经对方书面同意，不得向第三方泄露本合同的任何内容",
                attributes={"条款类型": "保密条款"},
            ),
        ],
    ),
    lx.data.ExampleData(
        text=
      """根据合同第8.1条，若丙方“快捷物流”未能于2025年1月1日前完成交付，则需支付违约金10,000美元作为赔偿。""",
        extractions=[
            lx.data.Extraction(
                extraction_class="合同条款",
                extraction_text="根据合同第8.1条",
                attributes={"条款类型": "违约责任引用"},
            ),
            lx.data.Extraction(
                extraction_class="责任方",
                extraction_text="丙方“快捷物流”",
                attributes={"角色": "丙方"},
            ),
            lx.data.Extraction(
                extraction_class="日期",
                extraction_text="2025年1月1日",
                attributes={"日期类型": "交付截止日"},
            ),
            lx.data.Extraction(
                extraction_class="金额",
                extraction_text="违约金10,000美元",
                attributes={"款项性质": "违约金", "货币单位": "美元"},
            ),
        ],
    ),
]

# 3. 读取测试合同文件
with open("test_contract.txt", "r", encoding="utf-8") as f:
    input_text = f.read()

# 4. 运行提取
print("正在处理合同文本...")
try:
    result = lx.extract(
        text_or_documents=input_text,
        prompt_description=prompt,
        examples=examples,
        model_id="gemini-2.5-flash",
    )
    print("提取完成！")

    # --- 手动对齐修复 ---
    print("正在手动对齐提取结果...")
    source_text = result.text
    for extraction in result.extractions:
        # 只处理未对齐的实体
        if extraction.char_interval is None:
            start_pos = source_text.find(extraction.extraction_text)
            if start_pos != -1:
                end_pos = start_pos + len(extraction.extraction_text)
                extraction.char_interval = lx.data.CharInterval(start_pos=start_pos, end_pos=end_pos)
                extraction.alignment_status = lx.data.AlignmentStatus.MATCH_EXACT
                print(f"  ✓ 成功对齐: '{extraction.extraction_text}'")
            else:
                print(f"  ✗ 未能对齐: '{extraction.extraction_text}'")
    print("手动对齐完成。")
    # --- 修复结束 ---

    # 5. 保存结果并生成可视化
    output_dir = "test_output"
    os.makedirs(output_dir, exist_ok=True)
    output_file = os.path.join(output_dir, "contract_extraction.jsonl")

    lx.io.save_annotated_documents([result], output_name=os.path.basename(output_file), output_dir=os.path.dirname(output_file))

    print(f"结果已保存至 {output_file}")

    # 读取保存的jsonl文件内容并打印
    with open(output_file, "r", encoding="utf-8") as f:
        print("\n--- 提取结果 (JSONL) ---")
        print(f.read())
        print("--------------------------\n")

    html_content = lx.visualize(output_file)
    visualization_path = "contract_visualization.html"
    with open(visualization_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"可视化报告已生成：{visualization_path}")

    # --- 自动打开浏览器 ---
    try:
        # 获取文件的绝对路径
        full_visualization_path = os.path.abspath(visualization_path)
        print(f"正在尝试在您的默认浏览器中打开: file://{full_visualization_path}")
        # 使用 webbrowser 模块打开本地 HTML 文件
        webbrowser.open(f"file://{full_visualization_path}")
    except Exception as browser_e:
        print(f"无法自动打开浏览器，请手动打开文件。错误: {browser_e}")
    # --- 结束 ---

except Exception as e:
    print(f"提取过程中发生错误: {e}")
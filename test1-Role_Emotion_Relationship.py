import langextract as lx
import textwrap
from dotenv import load_dotenv
import os
import json
import sys
import os
os.environ["PYTHONIOENCODING"] = "utf-8"
load_dotenv()

print(sys.getdefaultencoding())

# 明确定义要提取的内容
prompt = textwrap.dedent("""\
    按出现顺序提取角色、情感和关系。
    使用确切文本进行提取。不要改写或重叠实体。
    为每个实体提供有意义的属性以增加上下文。""")
 
# 提供示例来引导模型
examples = [
    lx.data.ExampleData(
        text="罗密欧：噢，朱丽叶，你就像夜空中最明亮的星辰。",
        extractions=[
            lx.data.Extraction(
                extraction_class="character",
                extraction_text="罗密欧",
                attributes={"emotional_state": "爱慕"}
            ),
            lx.data.Extraction(
                extraction_class="character",
                extraction_text="朱丽叶",
                attributes={"emotional_state": "被爱慕"}
            ),
            lx.data.Extraction(
                extraction_class="emotion",
                extraction_text="你就像夜空中最明亮的星辰",
                attributes={"feeling": "赞美"}
            ),
            lx.data.Extraction(
                extraction_class="relationship",
                extraction_text="罗密欧与朱丽叶",
                attributes={"type": "恋人"}
            ),
        ]
    )
]

# 你要处理的输入文本
input_text = "朱丽叶夫人凝视着星空，心中对罗密欧充满了思念之情。罗密欧也在远方默默地思念着朱丽叶，他们的爱情如同夜空中最亮的星辰，彼此照耀。"

# 运行提取
try:
    result = lx.extract(
        text_or_documents=input_text,
        prompt_description=prompt,
        examples=examples,
        model_id="gemini-2.5-flash",
    )
    print(result)
    try:
        print(result.dict())
    except Exception as e:
        print("dict方法异常：", e)
    try:
        print(result.__dict__)
    except Exception as e:
        print("__dict__异常：", e)
except Exception as e:
    print("抽取异常：", e)

# 确保输出目录存在
os.makedirs("test_output", exist_ok=True)

# 提取内容转为纯 Python dict
def annotated_to_dict(annotated):
    def find_interval(text, subtext):
        start = text.find(subtext)
        if start == -1:
            return None
        return {"start": start, "end": start + len(subtext)}
    return {
        "extractions": [
            {
                "extraction_class": e.extraction_class,
                "extraction_text": e.extraction_text,
                "char_interval": find_interval(annotated.text, e.extraction_text),
                "attributes": e.attributes,
            }
            for e in annotated.extractions
        ],
        "text": annotated.text,
        "document_id": getattr(annotated, "_document_id", None)
    }

# 保存为utf-8编码的jsonl文件（每行一个文档，标准JSONL格式）
with open("test_output/extraction_results.jsonl", "w", encoding="utf-8") as f:
    f.write(json.dumps(annotated_to_dict(result), ensure_ascii=False) + "\n")



# 生成交互式HTML可视化（只传文件路径，不用open读取内容）
html_content = lx.visualize("test_output/extraction_results.jsonl")
with open("visualization.html", "w", encoding="utf-8") as f:
    f.write(html_content)

class CharInterval:
    def __init__(self, start, end):
        self.start = start
        self.end = end



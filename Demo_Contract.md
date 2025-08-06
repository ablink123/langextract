# 法务合同类

```python
prompt = textwrap.dedent("""\
    按出现顺序提取合同条款、日期、金额、责任方。
    使用确切文本进行提取。不要改写或重叠实体。
    为每个实体提供有意义的属性以增加上下文。""")

# 根据您的 prompt 要求编写的 examples 列表
examples = [
    lx.data.ExampleData(
        text=(
            "本服务合同由甲方“创新科技有限公司”与乙方“数据处理中心”于2024年10月26日签订。"
            "合同总金额为人民币50,000元，乙方须在合同生效后三个工作日内支付。"
            "任何一方未经对方书面同意，不得向第三方泄露本合同的任何内容。"
        ),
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
        text=(
            "根据合同第8.1条，若丙方“快捷物流”未能于2025年1月1日前完成交付，"
            "则需支付违约金10,000美元作为赔偿。"
        ),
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
```

# 您可以在您的代码中这样使用：
```python
# llm = lx.inference.OpenAILanguageModel(...)
# resolver = lx.Resolver(llm, prompt=prompt, examples=examples)
```
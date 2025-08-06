import langextract as lx

# 客服领域
prompt = textwrap.dedent("""\
    按出现顺序从聊天记录中提取关键信息（投诉原因、时间、客户ID）。
    使用确切文本进行提取。不要改写或重叠实体。
    为每个实体提供有意义的属性以增加上下文。""")
    
# 根据您的 prompt 要求编写的 examples 列表
examples = [
    lx.data.ExampleData(
        text="""**客服:** 您好，感谢您联系我们的支持团队。请问有什么可以帮助您的？
**客户:** 你好，我的网络从今天早上开始就断了。我的客户ID是 C12345。
**客服:** 非常抱歉给您带来不便。我马上为您查询一下状态。""",
        extractions=[
            lx.data.Extraction(
                extraction_class="投诉原因",
                extraction_text="我的网络从今天早上开始就断了",
                attributes={"具体问题": "服务中断"},
            ),
            lx.data.Extraction(
                extraction_class="时间",
                extraction_text="今天早上",
                attributes={"发生时间": "投诉当天"},
            ),
            lx.data.Extraction(
                extraction_class="客户ID",
                extraction_text="C12345",
                attributes={"ID类型": "字母数字组合"},
            ),
        ],
    ),
    lx.data.ExampleData(
        text="""**客户:** 我在看上个月的账单，发现一笔我不认识的费用。我的ID是 987-ABC。
**客服:** 我当然可以帮您调查一下。您能告诉我更多关于这笔费用的信息吗？
**客户:** 这是一笔15美元的“增值服务”费，我从来没有注册过这项服务。""",
        extractions=[
            lx.data.Extraction(
                extraction_class="投诉原因",
                extraction_text="发现一笔我不认识的费用",
                attributes={"初始问题": "费用不明"},
            ),
            lx.data.Extraction(
                extraction_class="时间",
                extraction_text="上个月",
                attributes={"账单周期": "前一个月"},
            ),
            lx.data.Extraction(
                extraction_class="客户ID",
                extraction_text="987-ABC",
                attributes={"ID类型": "混合格式"},
            ),
            lx.data.Extraction(
                extraction_class="投诉原因",
                extraction_text="这是一笔15美元的“增值服务”费，我从来没有注册过这项服务",
                attributes={"具体问题": "未经授权的收费"},
            ),
        ],
    ),
]

# 您可以在您的代码中这样使用：
# llm = lx.inference.OpenAILanguageModel(...)
# resolver = lx.Resolver(llm, prompt=prompt, examples=examples)

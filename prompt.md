请分析source/schema目录下的表定义，结合schema_enriched_reference.md（该文件补充了元数据细节），生成对应bigquery表的schema，并在 Bigquery 上创建dataset(tencent_game)和table

为这7张表生成模拟数据，需要参考source目录下的golden_query.md 和 schema_enriched_reference.md

pls generate the business context (.md file), like metrics,synonyms, dimention, filter, join relationship etc,  for a conversational analytics agent, you should look at the all of table schema file in schemas directory, and all of md files in source directory

refine the existing golden query(source/golden_query.md) based on the bigquery table schema, and write the result into a .md file with format (question/sql pair). Then you need to test the query in biqquery to make sure all of query work

refine the existing benchmark(source/thoth_text2sql_benchmark.md)  based on the bigquery table schema, and write the result into the new file (text2sql_benchmark_refined.md) with format (question/sql/result). For result part, you need to run the query in bigquery, and write the result back to the file  

Develop a comprehensive test plan and script with following instruction
01 Connect to a existing conversational analytics agent `tencent_demo` by using the CA API (https://docs.cloud.google.com/gemini/data-agents/conversational-analytics-api/build-agent-sdk#connect-to-bigquery-data)
02 submit the question from the file 'text2sql_benchmark_refined.md)' to the agent one by one, and extract the sql and query result from the agent response
03 compare the existing sql and result from the benchmark file and the extracted sql and query result from the agent's response, and generated similarity score for sql, and a quick comparison summary 
04 generate the final test report, including questions, sql and result from benchmark file, sql and result from agent, similarity score and summary
05 the report should be in html format, and deploy to a cloud run for access
06 you should create a new folder 'eval', and put all of script and report in it

创建一个web app (代码放在新的子目录)，包括以下功能
01 提供对话窗口允许用户和tencent_demo agent对话
02 通过 Conversational Analytics API Python SDK（https://docs.cloud.google.com/gemini/data-agents/conversational-analytics-api/build-agent-sdk#connect-to-bigquery-data）和 Agent通信
    1）在左边的side bar列出10 个最近的 conversation
    2)  允许用户选择一个agent，然后对话
    3）Render an agent response (https://docs.cloud.google.com/gemini/data-agents/conversational-analytics-api/render-visualization)

# frondend  design
1. 整体空间布局 (Spatial Layout)
左侧栏 (Left Sidebar)： 占据约 15%-20% 的宽度（可收起），负责全局导航与历史记录。

主视图 (Main Content)： 占据剩余的 80%-85% 宽度，居中显示对话流和输入框。此时主视图拥有极佳的沉浸感。

2. 核心组件重组 (Updated Components)
A. 左侧栏：全局与会话管理
新建对话： 顶部常驻的醒目按钮。

历史记录： 会话列表，支持分组（今天、昨天等）和快速搜索。

全局设置/个人中心： 位于底部，包含账号管理、深色/浅色模式切换、API Key 配置或通用系统设定。

B. 主聊天区：承载所有复杂性的核心
由于取消了右侧面板，Agent 生成的所有复杂内容（Artifacts）必须在主聊天流中优雅地“内联（Inline）”消化。

卡片式消息体 (Card-based Bubbles)： 消息不再仅仅是文本，而是结构化的卡片。

折叠/展开机制： 长文本、长串代码或 Agent 的“思考过程（Chain of Thought）”默认只展示前几行或摘要，提供 [展开查看全文] 按钮，防止单条消息刷屏。

内联富媒体渲染：

表格支持原生横向滚动。

代码块提供一键复制和简单的语法高亮。

如果生成了图表或网页 UI，直接在消息气泡下方生成一个带边框的预览区域。

模态弹窗 (Modals / Fullscreen)： 对于极度复杂的产物（如几百行的代码文件、巨大的关系图谱），在内联预览区提供一个 “全屏查看” 按钮。点击后以弹窗形式覆盖当前页面，提供沉浸式的阅读或编辑体验，关闭后即可回到对话流。

C. 输入与多模态控制台 (Input Console)
在宽屏的主视图下，输入区可以设计得更加强大且居中：

全局吸底框： 始终悬浮在主视图底部，带有轻微的毛玻璃背景（backdrop-filter），防止与滚动的历史消息视觉冲突。

工具栏整合： 附件上传（文档/图片）、语音输入、快捷指令（/）均以图标形式整齐排列在输入框内部或紧贴输入框的左下/右下方。

动态状态指示： 发送消息后，输入框上方或发送按钮处直接显示 Agent 的运行状态（如 正在分析 PDF... 或 正在搜索天气...）。


you should render the markdown from the agent response. Also, pls implement the light theme as well so that user can switch between dark and light

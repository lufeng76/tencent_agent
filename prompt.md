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


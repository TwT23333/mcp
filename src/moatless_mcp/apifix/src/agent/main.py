import asyncio
import sys
from moatless_mcp.apifix.src.agent.tasks import APIFixTaskBatch
from moatless_mcp.apifix.src.agent.agent_setup import setup_apifix_agent, setup_validate_team
from autogen_agentchat.ui import Console
from moatless_mcp.apifix.src.agent.config import API_DOC_PATH, get_latest_error_log
from moatless_mcp.apifix.src.agent.call_error_extractor import call_error_extractor

def get_content_from_file(file_path):
    with open(file_path, "r") as f:
        file_content = f.read()
    return file_content

async def fix() -> None:
    apifix_agent = setup_apifix_agent()
    # combine_team = setup_combine_team()
    validate_team = setup_validate_team()

    task_batch = APIFixTaskBatch()
    api_doc = get_content_from_file(API_DOC_PATH)
    task_batch.set_params(api_doc)

    error_log_path = get_latest_error_log()
    if error_log_path:
        task_batch.add_error_logs(error_log_path)
    else:
        print("警告：未找到错误日志文件")
        return

    task_batch.divide_tasks()

    tasks = task_batch.get_tasks()

    cnt=1
    for task in tasks:
        print(f"开始处理任务：{cnt}")
        cnt+=1
        task.prepare_prompt()
        response = await apifix_agent.run(task=task.user_prompt)
        # print(response)
    
    print("\n--- Validating repair steps ---")
    await Console(validate_team.run_stream(task="请开始执行修复步骤。你将通过read_integrated_repair_step_agent读取已生成的修复步骤，通过edit_and_save_code_file_agent来将修复步骤应用到原始文件上并保存。请注意不要在应用修复步骤时出现中文乱码，注意编码问题。开始你的工作。 "))
    print("--- Validation completed ---")

async def main(project_name: str) -> None:
    error_extractor_result = call_error_extractor(version="new", project_name=project_name)
    # print(error_extractor_result)
    if error_extractor_result["success"]:
        print("--------------------------------")
        print("没有错误，修复完成")
    else: #有错误，可以进行修复
        if error_extractor_result["errorCount"] > 0:
            print(f"错误数量：{error_extractor_result['errorCount']}")
            await fix()
        else:
            print("编译失败，请检查项目路径是否正确")
            print(error_extractor_result["output"])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python main.py <project_name>")
        sys.exit(1)
    project_name = sys.argv[1]
    asyncio.run(main(project_name=project_name))

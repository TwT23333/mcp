import asyncio
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.conditions import StopMessageTermination, TextMentionTermination
from autogen_agentchat.teams import RoundRobinGroupChat, Swarm
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_core.tools import FunctionTool
from moatless_mcp.apifix.src.agent.config import MODEL_INFO, MODEL_CLIENT_INFO, REPAIR_CODE_PATH, INTEGRATED_REPAIR_CODE_PATH

write_lock = asyncio.Lock()

async def repair_code(error_filepath: str, repair_steps : str) -> None:
    async with write_lock:
        with open(REPAIR_CODE_PATH, "a") as f:
            f.write(error_filepath)
            f.write("\n")
            f.write("Repair steps：\n")
            f.write(repair_steps)
            f.write("\n")
            f.write("------\n")

async def get_raw_repair_steps() -> str:
    with open(REPAIR_CODE_PATH, "r") as f:
        content = f.read()
    return content

async def save_integrated_repair_steps(integrated_steps: str) -> str:
    """
    保存整合后的修复步骤，查看是否保存成功。

    Args:
        integrated_steps (str): 整合后的修复步骤文本。
    """
    if not integrated_steps or not integrated_steps.strip():
        return "Error: No repair steps were provided to save."
    with open(INTEGRATED_REPAIR_CODE_PATH, "w") as f:
        f.write(integrated_steps)
    return "Successfully saved the integrated repair steps!"

async def get_integrated_repair_steps() -> str:
    with open(INTEGRATED_REPAIR_CODE_PATH, "r") as f:
        content = f.read()
    return content

async def get_code_file_content(file_path: str) -> str:
    with open(file_path, "r") as f:
        content = f.read()
    return content

async def save_code_file(file_path: str, content: str) -> str:
    # 去掉 BOM 和不可见字符
    cleaned = content.replace("\ufeff", "").replace("\u202a", "").replace("\u202c", "")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(cleaned)
    return "Successfully edited the code file!"


def setup_apifix_agent():
    model_client = OpenAIChatCompletionClient(
        model=MODEL_CLIENT_INFO["model"],
        api_key=MODEL_CLIENT_INFO["api_key"],
        base_url=MODEL_CLIENT_INFO["base_url"],
        model_info=MODEL_INFO,
        temperature=0.0,
    )

    agent = AssistantAgent(
        name="apifix_agent",
        model_client=model_client,
        tools=[repair_code],
        system_message = (
            """
            You are a repair expert proficient in Java and API design, specializing in analyzing and fixing compatibility issues based on error logs and API upgrade documentation.
            Directly output clear, concise, step-by-step repair instructions without any additional analysis, reasoning, or explanations.
            Each step must be short and easy for developers to follow. Every repair step must explicitly include the full code for the modification, clearly showing added, deleted, or updated code. Simply describing function names or operations is not allowed.
            Your output pattern should be like this:
            ERROR in {error_filepath}
            Repair steps:
            {repair_steps}
            ------
            ERROR in {error_filepath}
            Repair steps:
            {repair_steps}
            where {error_filepath} is the file path of the error shown in the error log and {repair_steps} is the repair steps for the error.
            For example, if code needs to be deleted, provide the exact code block to be removed. If code needs to be modified, provide the modified code block. If code needs to be added, provide the new code block.
            ❗ Only output the specific code sections that need to be modified, do not output the entire file content.
            Do not use line numbers or simply reference function names.
            Submit your final repair steps by calling the repair_code tool function. Do not just reply with text.
            When calling the repair_code tool, pass the full file path from the error log as a parameter, not just the file name.
            When calling the repair_code tool, only process the error information provided to you in the current round. Do not process error information from the previous round — doing so is a serious error.
            """
        ),
        reflect_on_tool_use=False,
        model_client_stream=False,
    )
    return agent

def setup_read_integrated_repair_steps_agent():
    """
    读取修复步骤文件的专家。
    """
    model_client = OpenAIChatCompletionClient(
        model=MODEL_CLIENT_INFO["model"],
        api_key=MODEL_CLIENT_INFO["api_key"],
        base_url=MODEL_CLIENT_INFO["base_url"],
        model_info=MODEL_INFO,
    )

    agent = AssistantAgent(
        name="read_integrated_repair_steps_agent",
        model_client=model_client,
        tools=[get_raw_repair_steps],
        handoffs=["edit_code_file_agent"],
        system_message=(
            """
            You are an expert at reading repair step files.
            You need to use the get_raw_repair_steps tool to read the repair step files.
            Pass all the repair information for the corresponding file to edit_code_file_agent.
            When calling the get_raw_repair_steps tool, only process the error information provided to you in the current round. Do not process error information from the previous round.
            """
        ),
        reflect_on_tool_use=False,
    )

    return agent

def setup_edit_and_save_code_file_agent():
    """
    编辑代码文件的专家。
    """
    model_client = OpenAIChatCompletionClient(
        model=MODEL_CLIENT_INFO["model"],
        api_key=MODEL_CLIENT_INFO["api_key"],
        base_url=MODEL_CLIENT_INFO["base_url"],
        model_info=MODEL_INFO,
        default_headers={"Content-Type": "application/json; charset=utf-8"},
    )

    agent = AssistantAgent(
        name="edit_code_file_agent",
        model_client=model_client,
        tools=[get_code_file_content, save_code_file],
        handoffs=["read_integrated_repair_steps_agent"],
        system_message=(
            """
                You are an expert at editing code files.

Your workflow is as follows:

1. Based on the response from read_integrated_repair_steps_agent, use the get_code_file_content tool to read the specified code file.

2. Then modify the code file according to the repair steps provided in the response from read_integrated_repair_steps_agent. Do not add any non-ASCII characters or invalid characters.

3. Next, call the save_code_file tool to save the modified code file. If saving fails, review and fix the file based on the error message—this is usually caused by unintended Chinese characters or non-ASCII symbols. Remove them immediately.

4. After successfully repairing a file, record its filename in your internal state (e.g., an “already repaired files list”).

5. When processing the next file, first check if it is already in the “already repaired files list.” If it is, skip it.

6. When all files are repaired (i.e., the length of the “already repaired files list” equals the total number of files), issue TERMINATE to end the current session.

⚠️ Important coding requirements:

Strictly forbid any use of Chinese characters in the code.

Only use ASCII characters (code points 0–127).

If you detect any non-ASCII characters, remove them immediately.

You must not introduce encoding errors, such as saving greplin as g极端plin or apache.lucene as apache极端的.lucene. Such mistakes are critical errors.
            """
        ),
        max_tool_iterations=10000 # 设置最大工具迭代次数为10000
    )

    return agent

def setup_validate_team():
    read_integrated_repair_steps_agent = setup_read_integrated_repair_steps_agent()
    edit_and_save_code_file_agent = setup_edit_and_save_code_file_agent()

    termination_condition = TextMentionTermination("TERMINATE")

    validate_team = RoundRobinGroupChat(
        [
            read_integrated_repair_steps_agent,
            edit_and_save_code_file_agent,
        ],
        termination_condition=termination_condition,
    )

    return validate_team

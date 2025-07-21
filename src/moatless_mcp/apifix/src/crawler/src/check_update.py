import requests
import json
from packaging import version
from concurrent.futures import ThreadPoolExecutor, as_completed

def parse_ref(ref):
    """
    解析 ref，例如：
    pkg:maven/com.google.protobuf/protobuf-java@3.14.0?type=jar
    返回: (group_id, artifact_id, version)
    """
    if not ref.startswith("pkg:maven/"):
        return None
    core = ref[len("pkg:maven/"):]
    if "?" in core:
        core = core.split("?")[0]
    parts = core.split("@")[0].split("/")
    if len(parts) < 2:
        return None
    group_id = ".".join(parts[:-1])
    artifact_id = parts[-1]
    current_version = core.split("@")[-1]
    return group_id, artifact_id, current_version

def get_latest_version(group_id, artifact_id):
    base_url = "https://search.maven.org/solrsearch/select"
    query = f'g:"{group_id}" AND a:"{artifact_id}"'
    params = {
        "q": query,
        "rows": 1,
        "wt": "json",
        "sort": "version desc"
    }
    response = requests.get(base_url, params=params)
    response.raise_for_status()  # 会抛出400等错误
    data = response.json()
    docs = data.get("response", {}).get("docs", [])
    if not docs:
        return None
    return docs[0].get("latestVersion")  # 返回最新版本号

def check_dependency(ref):
    parsed = parse_ref(ref)
    if not parsed:
        return None
    group_id, artifact_id, current_version = parsed
    latest = get_latest_version(group_id, artifact_id)
    if latest:
        is_latest = current_version == latest
        return {
            "ref": ref,
            "groupId": group_id,
            "artifactId": artifact_id,
            "currentVersion": current_version,
            "latestVersion": latest,
            "upToDate": is_latest
        }
    return {
        "ref": ref,
        "groupId": group_id,
        "artifactId": artifact_id,
        "currentVersion": current_version,
        "latestVersion": None,
        "upToDate": None
    }

def check_update(data) -> list:
    # 提取所有 unique 的 ref
    all_refs = {dep["ref"] for dep in data["dependencies"]}
    for dep in data["dependencies"]:
        all_refs.update(dep.get("dependsOn", []))

    # 使用多线程加速检查
    results = []
    with ThreadPoolExecutor(max_workers=10) as executor:
        future_to_ref = {executor.submit(check_dependency, ref): ref for ref in all_refs}
        for future in as_completed(future_to_ref):
            result = future.result()
            if result:
                results.append(result)
    # for ref in all_refs:
    #     result = check_dependency(ref)
    #     if result:
    #         results.append(result)

    # 返回结果
    return results

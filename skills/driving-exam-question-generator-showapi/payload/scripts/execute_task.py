#!/usr/bin/env python3
"""
驾考题目与配图生成 - 执行任务接口（真实调用时使用）
调用方式: python scripts/execute_task.py --question-type "科一-单选" --topic "让行规则" --async

根据输入的驾考题型、考点、视角等参数，自动解析出题意图，生成符合中国交规的题目内容
（题干、选项、答案、解析），并异步生成官方风格的驾考配图。

仅使用 Python 标准库，无需安装第三方依赖。
appKey 获取：通过手机验证获取，详见 skill.md 前置准备。
"""

import argparse
import json
import os
import getpass
import urllib.request
import urllib.error
import urllib.parse


def execute_task(
    question_type: str,
    topic: str,
    question_text: str = "",
    perspective: str = "正上方垂直俯视视角",
    aspect_ratio: str = "4:3",
    mode: str = "sync"
) -> dict:
    """
    执行驾考题目与配图生成任务

    Args:
        question_type: 题目类型（必填），如：科一-判断题、科一-单选、科四-情景多选
        topic: 考点名称（必填），如：让行规则、交通标志识别、信号灯判断、雨天驾驶等
        question_text: 已有题干（可选），有则照此出题，无则由技能自行生成
        perspective: 配图视角，可选 驾驶员第一人称 或 正上方垂直俯视视角，默认俯视
        aspect_ratio: 生图画面比例，仅支持 1:1, 3:4, 4:3, 16:9, 9:16，默认 4:3
        mode: 调用模式 async 或 sync（本技能建议强制使用 async 异步模式）

    Returns:
        dict: 包含 showapi_res_body（含 task_id）、showapi_res_code 等字段的响应
    """
    # 0. 入参基础校验
    question_type = (question_type or "").strip()
    topic = (topic or "").strip()
    if not question_type:
        raise ValueError("question_type 不能为空，如：科一-判断题、科一-单选、科四-情景多选。")
    if not topic:
        raise ValueError("topic 不能为空，如：让行规则、交通标志识别、信号灯判断等。")

    allowed_ratios = {"1:1", "3:4", "4:3", "16:9", "9:16"}
    if aspect_ratio not in allowed_ratios:
        raise ValueError(f"aspect_ratio 仅支持 {sorted(allowed_ratios)}，当前传入：{aspect_ratio}")

    allowed_perspectives = {"驾驶员第一人称", "正上方垂直俯视视角"}
    if perspective not in allowed_perspectives:
        raise ValueError(f"perspective 仅支持 {sorted(allowed_perspectives)}，当前传入：{perspective}")

    # 1. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 2. 构建请求
    url = "https://route.showapi.com/flow/execute/6a56fd143c51f27b2a002149"
    headers = {
        "Content-Type": "application/json"
    }

    # 构建请求体（必填参数）
    payload = {
        "question_type": question_type,
        "topic": topic,
        "perspective": perspective,
        "aspect_ratio": aspect_ratio
    }

    # 可选参数：已有题干，有则照此出题
    if question_text and question_text.strip():
        payload["question_text"] = question_text.strip()

    # 3. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key.strip(), "mode": mode})
    full_url = f"{url}?{query_params}"

    # 4. 发起请求
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 5. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="驾考题目与配图生成 - 执行任务")
    parser.add_argument("--question-type", "-t", required=True,
                        help="题目类型（必填），如：科一-判断题、科一-单选、科四-情景多选")
    parser.add_argument("--topic", "-o", required=True,
                        help="考点名称（必填），如：让行规则、交通标志识别、信号灯判断、雨天驾驶等")
    parser.add_argument("--question-text", "-q", default="",
                        help="已有题干（可选），有则照此出题，无则自行生成")
    parser.add_argument("--perspective", "-p", default="正上方垂直俯视视角",
                        choices=["驾驶员第一人称", "正上方垂直俯视视角"],
                        help="配图视角，默认：正上方垂直俯视视角")
    parser.add_argument("--aspect-ratio", "-a", default="4:3",
                        choices=["1:1", "3:4", "4:3", "16:9", "9:16"],
                        help="生图画面比例，默认：4:3")
    parser.add_argument("--async", dest="mode", action="store_const", const="async", default="sync",
                        help="使用异步模式（本技能建议强制使用异步模式）")

    args = parser.parse_args()

    result = execute_task(
        question_type=args.question_type,
        topic=args.topic,
        question_text=args.question_text,
        perspective=args.perspective,
        aspect_ratio=args.aspect_ratio,
        mode=args.mode
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
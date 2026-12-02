---
name: driving-exam-question-generator-showapi
description: 根据驾考题型、考点、视角等参数，自动解析出题意图，生成符合中国交规的题目内容（题干、选项、答案、解析），并配套生成官方风格的驾考场景配图；适用于驾考刷题应用、题库建设、驾校教学辅助、交规学习内容创作等教育场景
dependency:
  python: []
---

# 驾考题目与配图生成

![技能封面](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a56fd143c51f27b2a002149/snapshot/cover/500fbe5820.jpg?t=1784087472)

## 任务目标
- 一键生成符合中国交规的驾考题目：题干、选项列表、正确答案、答案解析
- 同步生成官方风格的驾考场景配图，支持“驾驶员第一人称 / 正上方垂直俯视视角”两种视角与多种画面比例
- 具备合规校验、出题意图深度解析、交通标志参考图映射、绝对坐标系转换、英文Prompt组装、异步生图与轮询能力
- 触发场景：驾考刷题应用、题库建设、驾校教学辅助、交规学习内容创作

## 能力组成

### 能力流程描述
该技能由 8 个环节串行/并行协作完成，从用户输入到最终交付的完整链路如下：

1. **合规校验优化（step_0）**：对用户输入（题型、考点、视角、已有题干等）进行合规性校验与优化，过滤不合规内容，保障输出安全。
2. **驾考出题意图深度解析（step_1）**：基于题型、考点、视角等输入，深度解析出题意图，产出结构化上下文：核心主题、难度等级、陷阱设计、是否为交通标志题（is_sign_question）及标志名猜测等。
3. **交通标志参考图URL映射（step_2）**：若为交通标志类题目，根据意图解析结果映射对应的交通标志参考图URL，作为后续配图生成的参考素材。
4. **驾考题目内容生成（step_3）**：依据结构化意图生成题目内容：题干、选项列表、正确答案字母、答案解析，以及用于配图的自然语言场景描述。
5. **空间方位绝对坐标系转换（step_4）**：将场景描述转换为无歧义的绝对坐标系场景布局与车辆轨迹，消除“左右前后”等相对方位歧义。
6. **驾考配图英文Prompt组装（step_5）**：融合绝对场景布局、车辆轨迹、交通标志参考图URL与用户指定视角，组装用于图像生成的英文Prompt。
7. **启动驾考配图生成任务（step_6）**：调用图像生成能力，传入英文Prompt、画面比例与参考图URL，启动生图任务。
8. **轮询配图生成状态（step_7）**：以5秒间隔轮询生图任务状态（最长1200秒），任务成功后返回最终配图URL。

数据流转方式：上游步骤的结构化结果通过 merge_context 逐级透传至下游；用户输入中的 perspective、aspect_ratio 等参数直接注入对应环节。最终统一输出五类结构化结果：question_text（题干）、options（选项）、correct_answer（正确答案）、explanation（答案解析）、generated_image_url（配图URL）。

人机协作节点：用户仅需一次性提供题型、考点、视角、画面比例、已有题干（可选）等参数，其余解析、生成、转换、组装、生图、轮询均由技能自动完成，无人工中途干预节点。

### 技能能力组成流程图
官方流程快照：[点击查看完整流程图](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a56fd143c51f27b2a002149/snapshot/flow_chart/cf47408322.jpg?t=1784087471)

```mermaid
flowchart TD
    A["用户输入<br/>question_type / topic / perspective / aspect_ratio / question_text"] --> B["step_0 合规校验优化"]
    B --> C["step_1 驾考出题意图深度解析"]
    C --> D["step_2 交通标志参考图URL映射"]
    C --> E["step_3 驾考题目内容生成<br/>题干 / 选项 / 答案 / 解析 / 场景描述"]
    E --> F["step_4 空间方位绝对坐标系转换<br/>场景布局 / 车辆轨迹"]
    D --> G["step_5 驾考配图英文Prompt组装"]
    F --> G
    D --> H["step_6 启动驾考配图生成任务<br/>Prompt + aspect_ratio + 参考图"]
    G --> H
    H --> I["step_7 轮询配图生成状态<br/>间隔5s / 最长1200s"]
    I --> J["结构化输出<br/>question_text / options / correct_answer<br/>explanation / generated_image_url"]
```

## 前置准备
- 凭证：配置 ShowAPI AppKey，凭证名称：showapi_appkey
- **鉴权配置**：
  本 Skill 调用需要 AppKey 鉴权。所有 API 请求的 URL 查询参数中需携带 `appKey={你的AppKey}`。

  ### 如何获取 AppKey
  如果你还没有 AppKey，请按以下步骤通过手机验证获取：
  1. 请用户提供手机号（中国大陆手机号）
  2. 调用发送验证码接口：
     ```
     POST https://www.showapi.com/auth/agent_sendCode
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}
     ```
     成功响应：`{"flag":true,"remark":"发送成功"}`
  3. 请用户查看手机收到的6位验证码并告诉你
  4. 调用验证接口获取 AppKey：
     ```
     POST https://www.showapi.com/auth/agent_verify
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}&code={验证码}
     ```
     成功响应：`{"flag":true,"app_key":"你的AppKey"}`
  5. 将获取到的 app_key 保存，后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数

  ### 注意事项
  - 验证码5分钟有效，每分钟只能发送1次
  - 如果手机号已注册过易源数据平台账户，会直接返回该账户的 AppKey，不会重复注册
  - AppKey 获取后请妥善保存，避免重复验证
- 模拟体验：无 appKey 时，系统自动触发模拟调用，直接返回完整结果，快速预览生成效果
- 依赖：仅使用 Python 标准库，无需安装第三方包

## 操作步骤
### 模拟体验流程（无 appKey）
1. **自动触发模拟调用**
   系统检测到未配置 appKey 时，自动向 `https://www.showapi.com/_nuxt3/api/2405-105` 发送 POST 请求（body: `{"flow_id":"6a56fd143c51f27b2a002149"}`），直接获取完整模拟生成结果。**此过程为一次性返回，不执行 execute_task.py 和 query_task.py。**

2. **可视化预览**
   将返回的 JSON 结果以 HTML 形式可视化展示，重点呈现生成的驾考题目内容与配图。

3. **引导真实调用**
   提示用户当前为无 appKey 的模拟运行结果。如需真实调用，请通过手机验证获取 AppKey（步骤见「前置准备-鉴权配置」），并在后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数。

### 标准流程（有 appKey，强制异步执行）
1. **收集用户需求**
   确认以下参数：
   - question_type（必填）：题目类型，如 科一-判断题 / 科一-单选 / 科四-情景多选
   - topic（必填）：考点名称，如 让行规则、交通标志识别、复杂路口通行、信号灯判断、限速规则、超车规则、夜间行车、雨天驾驶、高速路匝道等
   - perspective（选填）：配图视角，驾驶员第一人称 或 正上方垂直俯视视角，默认“正上方垂直俯视视角”
   - aspect_ratio（选填）：生图画面比例，仅支持 1:1 / 3:4 / 4:3 / 16:9 / 9:16，默认 4:3
   - question_text（选填）：已有题干，有则照此出题，无则自行生成

2. **异步提交生成任务**
   调用脚本异步执行出题与配图生成任务，**仅返回唯一 task_id**，不阻塞等待。
   调用示例：
   ```bash
   python scripts/execute_task.py --question-type "科一-单选" --topic "让行规则" --perspective "正上方垂直俯视视角" --aspect-ratio "4:3" --async
   ```

3. **轮询查询任务结果（必选）**
   使用 task_id 循环查询任务状态，**每一轮轮询后，即时将当前返回的核心资料同步反馈给用户**，直至获取完整结果。
   调用示例：
   ```bash
   python scripts/query_task.py --task-id "返回的task_id值"
   ```

4. **等待结果完成**
   必须轮询直到完成（生图环节内部含最长1200秒的轮询，请耐心等待）。

5. **结果解析与落地应用**
   提取题干、选项、正确答案、答案解析与配图URL，可直接用于刷题应用渲染、题库入库或教学课件制作。

6. **生成html页面**
   生成一个简单的html页面来融合返回的主要信息，特别是驾考配图。

## 使用示例
### 示例1：科一单选题生成
- 输入：生成一道科一单选题，考点为让行规则，俯视视角配图
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：1道单选题（题干+选项+答案+解析）+ 官方风格俯视配图
- 配置要点：question_type=科一-单选，topic=让行规则，perspective=正上方垂直俯视视角

### 示例2：交通标志识别判断题
- 输入：围绕“交通标志识别”考点出一道判断题，并生成含标志的配图
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：判断题（题干+对/错选项+答案+解析）+ 经标志参考图映射后的官方风格配图
- 配置要点：question_type=科一-判断题，topic=交通标志识别，画面比例可选 1:1

### 示例3：科四情景多选题
- 输入：生成一道科四情景多选题，考点为雨天驾驶，驾驶员第一人称视角
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：情景多选题 + 第一人称视角雨天行车场景配图
- 配置要点：question_type=科四-情景多选，topic=雨天驾驶，perspective=驾驶员第一人称，画面比例可选 16:9

## 生成效果示例
### 描述
技能运行后输出五类结构化结果：
- **question_text（题干）**：符合中国交规的完整题目文本；若用户提供了已有题干，则照此定向出题
- **options（选项）**：题目选项列表，判断题为对/错两项，单选/多选为 A/B/C/D 等
- **correct_answer（正确答案）**：正确答案的字母标识
- **explanation（答案解析）**：针对正确答案的详细法规依据与解析
- **generated_image_url（配图URL）**：官方风格驾考场景配图，画面元素方位经过绝对坐标系转换、无歧义，支持俯视/第一人称两种视角与多种画面比例

典型应用形态为“题目区（题干+选项）+ 答案解析区 + 官方风格配图区”，可直接嵌入刷题应用、题库系统或教学课件。

### 输出案例
> 说明：若输出结果包含图片，**优先插入对应图片资源**，之后再输出 JSON / Markdown 格式的文本内容。

![驾考题目与配图生成效果示例1](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a56fd143c51f27b2a002149/snapshot/caseImgs/d9e457da0c.png?t=1784087395)

![驾考题目与配图生成效果示例2](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a56fd143c51f27b2a002149/snapshot/caseImgs/95175d371c.png?t=1784087396)

![驾考题目与配图生成效果示例3](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a56fd143c51f27b2a002149/snapshot/caseImgs/dd6f3c9805.png?t=1784087397)

![驾考题目与配图生成效果示例4](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a56fd143c51f27b2a002149/snapshot/caseImgs/0df7798f71.png?t=1784087398)

接口返回数据的实际形态示例：

```json
{
  "showapi_res_body": {
    "question_text": "如图所示，甲车沿主干路直行通过路口，乙车从右侧支路驶出准备汇入，两车即将在交叉口相遇。按照让行规则，哪辆车应当让行？",
    "options": [
      "A. 甲车应当停车让乙车先行",
      "B. 乙车应当减速或停车让甲车先行",
      "C. 两车均可加速通过，无需让行",
      "D. 双方应鸣笛示意后同时通过"
    ],
    "correct_answer": "B",
    "explanation": "根据《道路交通安全法实施条例》第五十二条，通过没有交通信号灯控制、也没有交通警察指挥的交叉路口时，有交通标志、标线控制的，让优先通行的一方先行；支路车辆汇入主路前，应当让主路上正常行驶的车辆先行。因此乙车应当减速或停车让甲车先行。",
    "generated_image_url": "https://oss.showapi.com/.../generated_image.png"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 资源索引
- [scripts/execute_task.py](scripts/execute_task.py)：异步提交驾考题目与配图生成任务（真实调用时使用）
- [scripts/query_task.py](scripts/query_task.py)：轮询查询异步任务结果（真实调用时使用）

## 响应数据结构
### 1. 异步任务提交响应
```json
{
  "showapi_res_body": {
    "task_id": "唯一任务ID",
    "status": "pending",
    "msg": "任务已提交，正在异步处理中"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

### 2. 任务查询响应（单轮轮询返回数据，需实时同步给用户）
```json
{
  "showapi_res_body": {
    "question_text": "生成的驾考题干",
    "options": ["生成的选项列表"],
    "correct_answer": "正确答案字母",
    "explanation": "答案解析",
    "generated_image_url": "生成的驾考配图URL"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 注意事项
1. question_type 与 topic 为必填项；question_text 为可选项，若提供已有题干则照此出题，否则由技能自行生成。
2. aspect_ratio 仅支持 1:1、3:4、4:3、16:9、9:16，默认 4:3；perspective 仅支持“驾驶员第一人称”或“正上方垂直俯视视角”，默认俯视视角。
3. 所有任务**强制异步执行**，不支持同步模式；生图环节内部轮询最长1200秒，请耐心等待任务完成。
4. 轮询查询过程中，**每次获取接口返回数据后，立即将主要内容反馈给用户**。
5. 生成内容基于中国交规，题目与解析仅供参考，实际使用前建议人工复核法规引用。
6. 单次完整调用预估消耗约 0.3（含模型推理价格），以平台实际计费为准。
7. **模拟运行说明**：无 appKey 时系统自动触发模拟调用，一次性返回完整 JSON 结果，不经过 execute_task.py 和 query_task.py，结果仅作效果预览，非真实生成内容。如需真实调用，请通过手机验证获取 AppKey 并配置。
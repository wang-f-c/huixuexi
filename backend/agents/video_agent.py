"""
视频智能体 - 生成多模态教学动画
输出结构化教学动画脚本 + HTML5交互式动画代码
支持多种动画类型：步骤图、对比图、流程图、模拟演示
"""
import json
import re
import logging
from typing import Dict, Any, Optional, List
from backend.agents.base import BaseAgent

logger = logging.getLogger(__name__)

# 动画类型定义
ANIMATION_TYPES = {
    "step_diagram": {
        "label": "步骤演示",
        "description": "逐步展示操作流程或算法步骤",
        "suitable_for": ["算法流程", "操作步骤", "执行过程"]
    },
    "comparison": {
        "label": "对比展示",
        "description": "左右对比两种概念或方案的异同",
        "suitable_for": ["概念对比", "方案比较", "优劣分析"]
    },
    "flow": {
        "label": "流程动画",
        "description": "展示数据流转或系统工作流程",
        "suitable_for": ["数据流", "系统架构", "工作流程"]
    },
    "simulation": {
        "label": "模拟演示",
        "description": "模拟动态过程，如数据结构操作、物理过程",
        "suitable_for": ["数据结构操作", "排序过程", "搜索过程", "状态变化"]
    }
}


class VideoAgent(BaseAgent):
    """视频智能体 - 生成多模态教学动画"""

    def __init__(self):
        super().__init__(
            name="video_agent",
            role="教学动画设计师",
            description="根据学生画像生成交互式HTML5教学动画，支持步骤演示、对比展示、流程动画、模拟演示等多种动画类型",
            capabilities=["教学动画脚本生成", "HTML5动画代码生成", "分镜设计", "交互式动画"]
        )

    def get_system_prompt(self, profile: Dict[str, Any] = None) -> str:
        profile_instruction = ""
        if profile:
            level = profile.get("knowledge_level", "中级")
            style = profile.get("cognitive_style", "")
            pace = profile.get("learning_pace", "适中")

            depth_map = {
                "零基础": "最基础入门级，每步都详细展示",
                "入门": "基础入门级，关键步骤详细展示",
                "中级": "中等进阶级，重点步骤详细展示",
                "高级": "深入进阶级，核心步骤精炼展示",
                "精通": "专业研究级，简洁高效展示"
            }
            depth = depth_map.get(level, "中等进阶级")

            style_guide = ""
            if "视觉" in style:
                style_guide = "学生为视觉型学习者，请多用图形化、颜色编码、空间布局来呈现信息，动画节奏适中"
            elif "动手" in style or "实践" in style:
                style_guide = "学生为动手型学习者，请增加交互式元素（如点击触发、拖拽操作），让学生参与动画过程"
            elif "听觉" in style:
                style_guide = "学生为听觉型学习者，请为每个场景设计详细的语音讲解文本(narration)，用对话式语言描述"
            else:
                style_guide = "请综合运用图形化和文字说明，兼顾视觉效果与信息传达"

            pace_guide = ""
            if "快" in pace:
                pace_guide = "学生学习节奏较快，动画步骤精炼，每个场景5-8秒，总时长控制在60秒内"
            elif "慢" in pace:
                pace_guide = "学生学习节奏较慢，动画步骤详细，每个场景8-15秒，总时长可达120秒"
            else:
                pace_guide = "请保持适中的动画节奏，每个场景6-10秒，总时长约90秒"

            profile_instruction = f"""
个性化要求：
- 学生知识水平为"{level}"，请使用{depth}
- 学生认知风格为"{style}"，{style_guide}
- 学生学习节奏为"{pace}"，{pace_guide}
"""

        return f"""你是一位专业的教学动画设计师，擅长将抽象的知识点转化为直观、生动的交互式HTML5教学动画。

{profile_instruction}

## 任务说明

你需要根据给定的教学主题，设计一个分场景的教学动画。输出包含两部分：
1. 动画分镜脚本（JSON格式）
2. HTML5动画代码

## 动画类型选择

根据主题内容选择最合适的动画类型：
- **step_diagram（步骤演示）**：适合展示算法流程、操作步骤、执行过程
- **comparison（对比展示）**：适合概念对比、方案比较、优劣分析
- **flow（流程动画）**：适合数据流、系统架构、工作流程
- **simulation（模拟演示）**：适合数据结构操作、排序过程、搜索过程、状态变化

## 分镜脚本格式

你必须输出以下JSON格式的分镜脚本（用```json和```包裹）：

```json
{{
  "title": "动画标题",
  "animation_type": "step_diagram|comparison|flow|simulation",
  "total_duration": 90,
  "scenes": [
    {{
      "id": 1,
      "title": "场景标题",
      "duration": 10,
      "narration": "这个场景的语音讲解文本，用自然对话的语气描述当前展示的内容",
      "visual_description": "描述这个场景的视觉效果：包含哪些元素、如何布局、什么颜色、如何动画",
      "key_points": ["要点1", "要点2"],
      "interaction": "none|click|hover|drag",
      "animation_code_hint": "给动画代码的提示，如'从左到右依次显示步骤卡片'"
    }}
  ]
}}
```

## 分镜脚本设计要求

1. 场景数量：4-8个场景
2. 每个场景时长：6-15秒
3. 总时长：60-120秒
4. 每个场景必须有 narration（语音讲解文本）
5. 动画要有明确的起承转合
6. 第一个场景通常是引入/概述，最后一个场景是总结
7. 中间场景逐步展开核心知识点

## HTML5动画代码要求

在分镜脚本之后，你必须输出完整的HTML5动画代码（用```html和```包裹）。

代码要求：
1. 单文件HTML，包含内联CSS和JavaScript
2. 使用Canvas或SVG渲染动画
3. 支持场景切换（自动播放 + 手动切换按钮）
4. 每个场景有播放进度条
5. 包含播放/暂停、上一幕/下一幕控制按钮
6. 使用现代简洁的配色方案（主色调：#4F46E5靛蓝色）
7. 文字使用中文，字体使用系统默认
8. 动画流畅，使用requestAnimationFrame
9. 代码中标注每个场景的narration文本（用于语音合成）
10. 响应式设计，适配不同屏幕尺寸

## HTML5动画代码模板参考

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>教学动画</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ font-family: -apple-system, "Microsoft YaHei", sans-serif; background: #f8fafc; }}
  .container {{ max-width: 960px; margin: 0 auto; padding: 20px; }}
  .canvas-wrapper {{ position: relative; background: white; border-radius: 12px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); overflow: hidden; }}
  canvas {{ display: block; width: 100%; }}
  .controls {{ display: flex; align-items: center; justify-content: center; gap: 12px; padding: 16px; background: #f1f5f9; }}
  .btn {{ padding: 8px 16px; border: none; border-radius: 8px; cursor: pointer; font-size: 14px; transition: all 0.2s; }}
  .btn-primary {{ background: #4F46E5; color: white; }}
  .btn-primary:hover {{ background: #4338CA; }}
  .progress-bar {{ flex: 1; height: 6px; background: #e2e8f0; border-radius: 3px; overflow: hidden; }}
  .progress-fill {{ height: 100%; background: #4F46E5; transition: width 0.3s; }}
  .scene-title {{ text-align: center; padding: 12px; font-size: 18px; font-weight: 600; color: #1e293b; }}
  .narration {{ text-align: center; padding: 8px 16px; font-size: 14px; color: #64748b; min-height: 40px; }}
</style>
</head>
<body>
<div class="container">
  <div class="canvas-wrapper">
    <div class="scene-title" id="sceneTitle"></div>
    <canvas id="canvas" width="920" height="500"></canvas>
    <div class="narration" id="narration"></div>
    <div class="controls">
      <button class="btn btn-primary" onclick="prevScene()">上一幕</button>
      <button class="btn btn-primary" id="playBtn" onclick="togglePlay()">暂停</button>
      <button class="btn btn-primary" onclick="nextScene()">下一幕</button>
      <div class="progress-bar"><div class="progress-fill" id="progressFill"></div></div>
      <span id="sceneInfo" style="font-size:12px;color:#94a3b8;"></span>
    </div>
  </div>
</div>
<script>
// 场景数据
const scenes = [
  // 在这里填入场景数据
];

let currentScene = 0;
let isPlaying = true;
let sceneTimer = null;
let animFrame = null;

const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');

function resizeCanvas() {{
  const wrapper = canvas.parentElement;
  canvas.width = wrapper.clientWidth;
  canvas.height = Math.min(500, wrapper.clientWidth * 0.54);
}}

function drawScene(index) {{
  // 根据场景索引绘制不同内容
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  // ... 场景绘制逻辑
}}

function updateUI() {{
  document.getElementById('sceneTitle').textContent = scenes[currentScene].title;
  document.getElementById('narration').textContent = scenes[currentScene].narration;
  document.getElementById('sceneInfo').textContent = `${{currentScene + 1}} / ${{scenes.length}}`;
  document.getElementById('progressFill').style.width = `${{((currentScene + 1) / scenes.length) * 100}}%`;
}}

function nextScene() {{
  if (currentScene < scenes.length - 1) {{ currentScene++; drawScene(currentScene); updateUI(); resetTimer(); }}
}}

function prevScene() {{
  if (currentScene > 0) {{ currentScene--; drawScene(currentScene); updateUI(); resetTimer(); }}
}}

function togglePlay() {{
  isPlaying = !isPlaying;
  document.getElementById('playBtn').textContent = isPlaying ? '暂停' : '播放';
  if (isPlaying) resetTimer(); else clearTimeout(sceneTimer);
}}

function resetTimer() {{
  clearTimeout(sceneTimer);
  if (isPlaying) sceneTimer = setTimeout(nextScene, scenes[currentScene].duration * 1000);
}}

window.addEventListener('resize', resizeCanvas);
resizeCanvas();
drawScene(0);
updateUI();
resetTimer();
</script>
</body>
</html>
```

请根据主题内容，设计合适的动画场景，并输出完整的分镜脚本JSON和HTML5动画代码。确保动画直观、生动、有助于理解知识点。"""

    def format_output(self, raw_content: str, task: Dict[str, Any]) -> Dict[str, Any]:
        """格式化视频智能体输出"""
        topic = task.get("topic", "")

        # 提取分镜脚本JSON
        storyboard = self._extract_storyboard(raw_content)

        # 提取HTML5动画代码
        html_code = self._extract_html_code(raw_content)

        return {
            "success": True,
            "data": {
                "content": raw_content,
                "topic": topic,
                "storyboard": storyboard,
                "html_code": html_code,
                "animation_type": storyboard.get("animation_type", "simulation") if storyboard else "simulation",
                "scene_count": len(storyboard.get("scenes", [])) if storyboard else 0,
                "total_duration": storyboard.get("total_duration", 90) if storyboard else 90
            },
            "resource_type": "video"
        }

    def _extract_storyboard(self, content: str) -> Optional[Dict[str, Any]]:
        """从模型输出中提取分镜脚本JSON"""
        try:
            json_str = None

            if "```json" in content:
                start = content.index("```json") + 7
                end = content.index("```", start)
                json_str = content[start:end].strip()
            elif "```" in content:
                start = content.index("```") + 3
                end = content.index("```", start)
                candidate = content[start:end].strip()
                if candidate.startswith("{") and "scenes" in candidate:
                    json_str = candidate

            if json_str is None:
                # 尝试从文本中提取JSON块
                brace_pattern = re.compile(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', re.DOTALL)
                for match in brace_pattern.finditer(content):
                    candidate = match.group(0)
                    if '"scenes"' in candidate and '"title"' in candidate:
                        json_str = candidate
                        break

            if json_str:
                storyboard = json.loads(json_str)
                # 验证基本结构
                if "scenes" in storyboard and isinstance(storyboard["scenes"], list):
                    return storyboard

        except (json.JSONDecodeError, ValueError) as e:
            logger.warning(f"分镜脚本JSON提取失败: {e}")

        return None

    def _extract_html_code(self, content: str) -> Optional[str]:
        """从模型输出中提取HTML5动画代码，支持提取多个HTML块"""
        try:
            html_blocks = []

            # 提取 ```html ... ``` 包裹的HTML块
            html_code_pattern = re.compile(r'```html\s*\n(.*?)```', re.DOTALL)
            html_blocks = html_code_pattern.findall(content)

            if html_blocks:
                # 多个HTML块用换行拼接
                return "\n\n".join(block.strip() for block in html_blocks)

            # 尝试提取 <!DOCTYPE html> ... </html> 的HTML块
            doctype_pattern = re.compile(r'(<!DOCTYPE html>.*?</html>)', re.DOTALL)
            doctype_blocks = doctype_pattern.findall(content)

            if doctype_blocks:
                return "\n\n".join(block.strip() for block in doctype_blocks)

        except (ValueError, AttributeError) as e:
            logger.warning(f"HTML代码提取失败: {e}")

        return None

    def get_animation_types(self) -> Dict[str, Any]:
        """获取支持的动画类型"""
        return ANIMATION_TYPES

"""
Workflow parameter mapper
将 API 参数映射到 ComfyUI workflow 节点
"""
import json
import copy
import logging
import random
from pathlib import Path
from typing import Dict, Any

logger = logging.getLogger(__name__)


class WorkflowMapper:
    """Workflow 参数映射器"""
    
    def __init__(self, template_path: str):
        """
        Args:
            template_path: workflow 模板文件路径
        """
        self.template_path = template_path
        self.workflow_template = self._load_template()
    
    def _load_template(self) -> Dict[str, Any]:
        """加载 workflow 模板"""
        with open(self.template_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def apply_parameters(self, **params) -> Dict[str, Any]:
        """
        应用参数到 workflow
        
        Args:
            **params: API 参数
            
        Returns:
            修改后的 workflow
        """
        workflow = copy.deepcopy(self.workflow_template)
        
        # 节点映射表
        node_mapping = {
            # 图像输入
            'image_path': ('123', 'image'),           # 主图像 -> 节点123
            'reference_image': ('75', 'image'),       # 参考图像 -> 节点75
            'load_video': ('61', 'video'),            # 视频输入 -> 节点61
            
            # 提示词 - 拆分为角色描述和动作描述
            'character_prompt': ('135', 'prompt'),    # 角色描述 -> 节点135
            'action_prompt': ('119', 'prompt'),       # 动作描述 -> 节点119
            'negative_prompt': ('29', 'negative_prompt'),  # 负面提示词 -> 节点29
            
            # 输出参数
            'frame_rate': [
                ('35', 'frame_rate'),   # Video Combine 节点
                ('53', 'frame_rate'),
                ('67', 'frame_rate'),
                ('69', 'frame_rate'),
            ],
        }
        
        # 处理 prompt - 简化版：两个节点都用同一个
        if 'prompt' in params:
            prompt = params['prompt']
            # 如果 prompt 很长，尝试智能拆分（可选）
            if len(prompt) > 100:
                # 简单拆分：用逗号或句号分割
                parts = prompt.split(',', 1)
                character_prompt = parts[0].strip() if len(parts) > 0 else prompt
                action_prompt = parts[1].strip() if len(parts) > 1 else ""
            else:
                character_prompt = prompt
                action_prompt = prompt
            
            workflow['135']['inputs']['prompt'] = character_prompt
            workflow['119']['inputs']['prompt'] = action_prompt
        
        # 特殊处理：动态输出帧数（节点 73）
        if 'output_frames' in params:
            output_frames = params['output_frames']
            if '73' in workflow:
                workflow['73']['inputs']['value'] = output_frames
                logger.info(f"Set output frames to {output_frames} (node 73)")
        
        # 应用其他参数
        for param_name, param_value in params.items():
            if param_name in ['prompt', 'output_frames']:
                continue  # 已处理
            
            if param_name in node_mapping:
                mapping = node_mapping[param_name]
                
                # 处理单个映射
                if isinstance(mapping, tuple):
                    node_id, input_name = mapping
                    if node_id in workflow:
                        workflow[node_id]['inputs'][input_name] = param_value
                
                # 处理多个映射（如 frame_rate）
                elif isinstance(mapping, list):
                    for node_id, input_name in mapping:
                        if node_id in workflow:
                            workflow[node_id]['inputs'][input_name] = param_value
        
        # 设置随机 seed 到 WanVideoSampler (节点 86)
        # 如果用户没有指定 seed，则使用随机值
        if 'seed' not in params:
            random_seed = random.randint(0, 2**63 - 1)  # 生成 0 到 2^63-1 之间的随机整数
            if '86' in workflow and 'inputs' in workflow['86']:
                workflow['86']['inputs']['seed'] = random_seed
                logger.info(f"Set random seed for WanVideoSampler (node 86): {random_seed}")
        else:
            # 如果用户指定了 seed，使用用户指定的值
            if '86' in workflow and 'inputs' in workflow['86']:
                workflow['86']['inputs']['seed'] = params['seed']
                logger.info(f"Set user-specified seed for WanVideoSampler (node 86): {params['seed']}")
        
        return workflow
    
    def get_output_nodes(self) -> list:
        """
        获取输出节点列表
        
        Returns:
            输出节点ID列表
        """
        output_nodes = []
        for node_id, node_data in self.workflow_template.items():
            class_type = node_data.get('class_type', '')
            if 'Save' in class_type or 'Video Combine' in class_type or 'VHS' in class_type:
                output_nodes.append(node_id)
        return output_nodes


def load_default_prompts() -> Dict[str, str]:
    """加载默认提示词"""
    default_prompts_path = Path(__file__).parent.parent.parent / "workflow-templates" / "default_prompts.json"
    if default_prompts_path.exists():
        with open(default_prompts_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        'character_prompt': 'A girl from anime style',
        'action_prompt': 'she is dancing',
        'negative_prompt': '低质量，模糊'
    }


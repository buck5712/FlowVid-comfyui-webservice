"""
SteadyDancer Workflow parameter mapper
将 API 参数映射到 SteadyDancer ComfyUI workflow 节点
"""
import json
import copy
import logging
import random
from pathlib import Path
from typing import Dict, Any

logger = logging.getLogger(__name__)


class WorkflowMapperSteadyDancer:
    """SteadyDancer Workflow 参数映射器"""
    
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
        应用参数到 SteadyDancer workflow
        
        Args:
            **params: API 参数
            
        Returns:
            修改后的 workflow
        """
        workflow = copy.deepcopy(self.workflow_template)
        
        # 节点映射表
        node_mapping = {
            # 图像输入 - 参考角色图
            'image': ('150', 'image'),  # LoadImage node
            
            # 视频输入 - 参考舞蹈视频
            'video': ('75', 'video'),   # VHS_LoadVideo node
            
            # 提示词
            'prompt': ('160', 'text'),  # CR Text node for positive prompt
            'negative_prompt': ('92', 'negative_prompt'),  # WanVideoTextEncodeCached node
            
            # 输出参数 - frame_rate 到 VHS_VideoCombine (node 135)
            'frame_rate': ('135', 'frame_rate'),
        }
        
        # 应用参数映射
        for param_name, param_value in params.items():
            if param_name in node_mapping:
                mapping = node_mapping[param_name]
                
                # 处理单个映射
                if isinstance(mapping, tuple):
                    node_id, input_name = mapping
                    if node_id in workflow:
                        workflow[node_id]['inputs'][input_name] = param_value
                        logger.info(f"Set {param_name} = {param_value} (node {node_id})")
        
        # 处理视频帧数设置
        if 'num_frames' in params:
            num_frames = params['num_frames']
            # SteadyDancer 使用 context_frames 控制长度 (node 87)
            if '87' in workflow:
                workflow['87']['inputs']['context_frames'] = num_frames
                logger.info(f"Set context_frames to {num_frames} (node 87)")
        
        # 设置随机 seed 到 WanVideoSamplerSettings (node 119)
        seed_value = params.get('seed')
        if seed_value is None:
            seed_value = random.randint(0, 2**63 - 1)
            logger.info(f"Set random seed for WanVideoSampler (node 119): {seed_value}")
        else:
            logger.info(f"Set user-specified seed for WanVideoSampler (node 119): {seed_value}")
        if '119' in workflow and 'inputs' in workflow['119']:
            workflow['119']['inputs']['seed'] = seed_value
        
        # 设置其他采样器参数
        if 'steps' in params and '119' in workflow:
            workflow['119']['inputs']['steps'] = params['steps']
        if 'cfg' in params and '119' in workflow:
            workflow['119']['inputs']['cfg'] = params['cfg']
        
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


def load_default_prompts_steadydancer() -> Dict[str, str]:
    """加载 SteadyDancer 默认提示词"""
    return {
        'positive_prompt': 'Human is dancing.',
        'negative_prompt': '色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走'
    }

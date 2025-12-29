"""
Workflow parameter mapper for Ovi workflow
将 API 参数映射到 Ovi ComfyUI workflow 节点
"""
import json
import copy
import logging
import random
from pathlib import Path
from typing import Dict, Any

logger = logging.getLogger(__name__)


class WorkflowMapperOvi:
    """Ovi Workflow 参数映射器"""
    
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
        应用参数到 Ovi workflow
        
        支持的参数:
        - image: 输入图片文件名 (必需)
        - positive_prompt: 影片剧本/描述 (必需)
        - negative_prompt: 负面提示词
        - audio_positive_prompt: 音频描述
        - audio_negative_prompt: 音频负面描述
        - seed: 随机种子
        - num_frames: 帧数 (默认 241)
        - audio_length: 音频长度 (默认 300)
        - width: 宽度 (默认 960)
        - height: 高度 (默认 960)
        
        Args:
            **params: API 参数
            
        Returns:
            修改后的 workflow
        """
        workflow = copy.deepcopy(self.workflow_template)
        
        # === 节点映射表 (基于 wanvideo_2_2_5B_ovi_Raretutor.json) ===
        
        # 1. 图像输入 (节点 109 - LoadImage)
        if 'image' in params:
            if '109' in workflow:
                workflow['109']['inputs']['image'] = params['image']
                logger.info(f"Set input image: {params['image']} (node 109)")
        
        # 2. 图像尺寸调整 (节点 110 - ImageResizeKJv2)
        if 'width' in params and '110' in workflow:
            workflow['110']['inputs']['width'] = params['width']
            logger.info(f"Set width: {params['width']} (node 110)")
        
        if 'height' in params and '110' in workflow:
            workflow['110']['inputs']['height'] = params['height']
            logger.info(f"Set height: {params['height']} (node 110)")
        
        # 3. 影片提示词 (节点 85 - WanVideoTextEncodeCached)
        if 'positive_prompt' in params and '85' in workflow:
            workflow['85']['inputs']['positive_prompt'] = params['positive_prompt']
            logger.info(f"Set positive prompt (node 85): {params['positive_prompt'][:100]}...")
        
        if 'negative_prompt' in params and '85' in workflow:
            workflow['85']['inputs']['negative_prompt'] = params['negative_prompt']
            logger.info(f"Set negative prompt (node 85)")
        
        # 4. 音频提示词 (节点 96 - WanVideoTextEncodeCached for audio)
        if 'audio_positive_prompt' in params and '96' in workflow:
            workflow['96']['inputs']['positive_prompt'] = params['audio_positive_prompt']
            logger.info(f"Set audio positive prompt (node 96)")
        
        if 'audio_negative_prompt' in params and '96' in workflow:
            workflow['96']['inputs']['negative_prompt'] = params['audio_negative_prompt']
            logger.info(f"Set audio negative prompt (node 96)")
        
        # 5. 帧数设置 (节点 81 - WanVideoEmptyEmbeds)
        num_frames = params.get('num_frames', 241)  # 默认 241 帧
        if '81' in workflow:
            workflow['81']['inputs']['num_frames'] = num_frames
            logger.info(f"Set num_frames: {num_frames} (node 81)")
        
        # 6. 音频长度 (节点 125 - WanVideoEmptyMMAudioLatents)
        audio_length = params.get('audio_length', 300)  # 默认 300
        if '125' in workflow:
            workflow['125']['inputs']['length'] = audio_length
            logger.info(f"Set audio length: {audio_length} (node 125)")
        
        # 7. 随机种子 (节点 80 - WanVideoSampler)
        if 'seed' in params and params['seed'] is not None:
            seed = params['seed']
        else:
            seed = random.randint(0, 2**31 - 1)  # 随机种子
        
        if '80' in workflow:
            workflow['80']['inputs']['seed'] = seed
            logger.info(f"Set seed: {seed} (node 80)")
        
        # 8. 帧率设置 (节点 88 - VHS_VideoCombine)
        frame_rate = params.get('frame_rate', 24)
        if '88' in workflow:
            workflow['88']['inputs']['frame_rate'] = frame_rate
            logger.info(f"Set frame_rate: {frame_rate} (node 88)")
        
        return workflow
    
    def get_output_nodes(self) -> list:
        """
        获取输出节点列表
        
        Returns:
            输出节点ID列表
        """
        # Ovi workflow 的输出节点是 88 (VHS_VideoCombine)
        return ['88']


def load_default_prompts_ovi() -> Dict[str, str]:
    """加载 Ovi 默认提示词"""
    default_prompts_path = Path(__file__).parent.parent.parent / "workflow-templates" / "default_prompts_ovi.json"
    if default_prompts_path.exists():
        with open(default_prompts_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    # 如果文件不存在，返回默认值
    return {
        'positive_prompt': 'A baby crawls on a soft carpet toward the microphone.',
        'negative_prompt': 'worst quality, normal quality, bad quality, 色调艳丽，过曝，静态，细节模糊不清',
        'audio_positive_prompt': 'Clear, crisp, clean, rich, warm, balanced, natural, smooth',
        'audio_negative_prompt': 'Robotic, muffled, echoey, distorted, muddy, blurry'
    }

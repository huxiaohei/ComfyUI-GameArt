"""GameArt 节点注册表：每个节点一个文件，在这里汇总。

新增节点：在本目录新建文件写节点类，然后在下面 import 并加进 _NODES 和 NODE_DISPLAY_NAME_MAPPINGS。
"""
from .cloud_edit import GACloudEdit
from .cloud_generate import GACloudGenerate
from .compose_template import GAComposeTemplate
from .make_seamless import GAMakeSeamless
from .prompt_expand import GAPromptExpand
from .qc_review import GAQCReview
from .qc_score import GAQCScore
from .reference_analyze import GAReferenceAnalyze
from .reference_images import GAReferenceImages
from .remove_background import GARemoveBackground
from .save_asset import GASaveAsset
from .sound_generate import GASoundGenerate
from .sound_process import GASoundProcess
from .sound_save import GASaveSound
from .sprite_sheet import GASpriteSheet
from .style_card import GAStyleCard

_NODES: tuple[type, ...] = (
    GAStyleCard, GAReferenceImages, GAPromptExpand, GAReferenceAnalyze, GACloudGenerate, GACloudEdit,
    GARemoveBackground, GAMakeSeamless, GAQCScore, GAQCReview, GAComposeTemplate, GASpriteSheet,
    GASaveAsset, GASoundGenerate, GASoundProcess, GASaveSound)

NODE_CLASS_MAPPINGS: dict[str, type] = {c.__name__: c for c in _NODES}

NODE_DISPLAY_NAME_MAPPINGS: dict[str, str] = {
    "GAStyleCard": "GA Style Card", "GAPromptExpand": "GA Prompt Expand",
    "GAReferenceImages": "GA Reference Images",
    "GAReferenceAnalyze": "GA Reference Analyze", "GACloudGenerate": "GA Cloud Generate",
    "GACloudEdit": "GA Cloud Edit", "GARemoveBackground": "GA Remove Background",
    "GAQCScore": "GA QC Score", "GAQCReview": "GA QC Review",
    "GAComposeTemplate": "GA Compose Template", "GAMakeSeamless": "GA Make Seamless",
    "GASaveAsset": "GA Save Asset", "GASpriteSheet": "GA Sprite Sheet",
    "GASoundGenerate": "GA Sound Generate", "GASoundProcess": "GA Sound Process", "GASaveSound": "GA Save Sound",
}

__all__ = [
    "NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS",
    "GACloudEdit", "GACloudGenerate", "GAComposeTemplate", "GAMakeSeamless", "GAPromptExpand", "GAQCReview",
    "GAQCScore", "GAReferenceAnalyze", "GAReferenceImages", "GARemoveBackground", "GASaveAsset", "GASaveSound",
    "GASoundGenerate", "GASoundProcess", "GASpriteSheet", "GAStyleCard",
]

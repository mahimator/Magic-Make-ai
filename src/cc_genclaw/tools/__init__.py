"""Tool registry for the Magic Make AI design agent."""

from .base import BaseTool
from .brand_asset_search import BrandAssetSearchTool
from .code_scene_draft import CodeSceneDraftTool
from .code_text_draft import CodeTextDraftTool
from .format_prompt import FormatPromptTool
from .i2i import I2ITool
from .poster_build import PosterBuildTool
from .poster_import_asset import PosterImportAssetTool
from .poster_project import PosterProjectTool
from .poster_review import PosterReviewTool
from .reason import ReasonTool
from .search import SearchTool
from .t2i import T2ITool
from .todo_write import TodoWriteTool
from .tool_search import ToolSearchTool, register_tools
from .vlm_review import VLMReviewTool

__all__ = [
    "BaseTool",
    "TodoWriteTool", "ToolSearchTool",
    "BrandAssetSearchTool", "PosterProjectTool", "PosterImportAssetTool", "PosterBuildTool", "PosterReviewTool",
    "T2ITool", "I2ITool", "SearchTool", "ReasonTool", "FormatPromptTool",
    "CodeSceneDraftTool", "CodeTextDraftTool", "VLMReviewTool",
    "register_tools", "default_tools",
]


def default_tools() -> list:
    """Return the available design, asset and image-generation tools."""
    tools = [
        TodoWriteTool(), ToolSearchTool(),
        BrandAssetSearchTool(), PosterProjectTool(), PosterImportAssetTool(), PosterBuildTool(),
        SearchTool(), ReasonTool(), FormatPromptTool(),
        CodeSceneDraftTool(), CodeTextDraftTool(), VLMReviewTool(),
        T2ITool(), I2ITool(),
    ]
    register_tools(tools)
    return tools

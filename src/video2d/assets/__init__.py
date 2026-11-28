"""Sistem identitas, metadata, dan resolusi aset Video2d."""

from video2d.assets.anchors import anchor_asset_for_instance, instance_world_matrix
from video2d.assets.registry import AssetError, AssetGeometry, AssetRecord, AssetRegistry

__all__ = [
    "AssetError", "AssetGeometry", "AssetRecord", "AssetRegistry",
    "anchor_asset_for_instance", "instance_world_matrix",
]

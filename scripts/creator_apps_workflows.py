#!/usr/bin/env python3
"""Generate 6 advanced macOS Apple Silicon (MPS)-safe ComfyUI workflows (wf_07..wf_12.json)
with strict node/link integrity verification and ZERO CUDA-only/SageAttention/torch.compile/Nunchaku/fp8 traps.
Strictly zero humans, faces, animals, or cartoon characters in all prompts.
"""
from __future__ import annotations

import json
from pathlib import Path

OUT_DIR = Path("/Users/sbraveyoung/Downloads/AI/video/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化")
FORBIDDEN_TOKENS = ("sageattention", "torchcompile", "torch.compile", "nunchaku", "fp8_e4m3fn", "fp8_e5m2", "bitsandbytes", "xformers")
NEG_EMPTY_SET = (
    "people, person, human, face, hands, silhouette, crowd, pedestrian, animal, pet, cartoon, "
    "text, letters, watermark, logo, signature, billboard, UI overlay, blurry, distorted geometry"
)


class GraphBuilder:
    def __init__(self, group_title: str, group_color: str, notes: str) -> None:
        self.nodes: list[dict] = []
        self.links: list[list] = []
        self._next_node = 1
        self._next_link = 1
        self.group_title = group_title
        self.group_color = group_color
        self.notes = notes
        self._node_map: dict[int, dict] = {}

    def add_node(
        self,
        ntype: str,
        pos: tuple[int, int],
        size: tuple[int, int],
        widgets: list | None = None,
        inputs: list[tuple[str, str]] | None = None,
        outputs: list[tuple[str, str]] | None = None,
        title: str | None = None,
    ) -> int:
        nid = self._next_node
        self._next_node += 1
        node: dict = {
            "id": nid,
            "type": ntype,
            "pos": [pos[0], pos[1]],
            "size": [size[0], size[1]],
            "properties": {"Node name for S&R": ntype},
        }
        if title:
            node["title"] = title
        if inputs:
            node["inputs"] = [{"name": n, "type": t, "link": None} for n, t in inputs]
        if widgets is not None:
            node["widgets_values"] = widgets
        if outputs:
            node["outputs"] = [
                {"name": n, "type": t, "links": [], "slot_index": idx}
                for idx, (n, t) in enumerate(outputs)
            ]
        self.nodes.append(node)
        self._node_map[nid] = node
        return nid

    def connect(self, src_id: int, src_slot: int, dst_id: int, dst_slot: int) -> None:
        src = self._node_map[src_id]
        dst = self._node_map[dst_id]
        out_spec = src["outputs"][src_slot]
        in_spec = dst["inputs"][dst_slot]
        assert out_spec["type"] == in_spec["type"], (
            f"Type mismatch {src['type']}.{out_spec['name']}({out_spec['type']}) -> "
            f"{dst['type']}.{in_spec['name']}({in_spec['type']})"
        )
        lid = self._next_link
        self._next_link += 1
        out_spec["links"].append(lid)
        in_spec["link"] = lid
        self.links.append([lid, src_id, src_slot, dst_id, dst_slot, out_spec["type"]])

    def build(self) -> dict:
        max_x = max(n["pos"][0] + n["size"][0] for n in self.nodes) + 40
        max_y = max(n["pos"][1] + n["size"][1] for n in self.nodes) + 60
        return {
            "last_node_id": self._next_node - 1,
            "last_link_id": self._next_link - 1,
            "nodes": self.nodes,
            "links": self.links,
            "groups": [{"title": self.group_title, "bounding": [20, 20, max_x, max_y], "color": self.group_color}],
            "config": {},
            "extra": {"mac_mps_notes": self.notes},
            "version": 0.4,
        }


def make_wf_07() -> dict:
    g = GraphBuilder(
        "wf_07 Mac Apple Silicon (MPS) ControlNet Depth 无人物建筑空镜空间一致性工作流",
        "#2a4d69",
        "Apple Silicon MPS bf16/fp16 pipeline: UNETLoader(default) + t5xxl_fp16 + ControlNet Depth lock for multi-angle empty-set continuity.",
    )
    n_unet = g.add_node("UNETLoader", (40, 80), (320, 82), ["flux1-dev.safetensors", "default"], outputs=[("MODEL", "MODEL")])
    n_clip = g.add_node("DualCLIPLoader", (40, 195), (320, 106), ["t5xxl_fp16.safetensors", "clip_l.safetensors", "flux"], outputs=[("CLIP", "CLIP")])
    n_vae = g.add_node("VAELoader", (40, 335), (320, 58), ["ae.safetensors"], outputs=[("VAE", "VAE")])
    n_cn = g.add_node("ControlNetLoader", (40, 425), (320, 58), ["flux-depth-controlnet-bf16.safetensors"], outputs=[("CONTROL_NET", "CONTROL_NET")])
    n_img = g.add_node("LoadImage", (40, 515), (320, 220), ["empty_room_depth_map.png", "image"], outputs=[("IMAGE", "IMAGE"), ("MASK", "MASK")], title="加载空间深度参考图（无人物建筑空镜）")
    n_scl = g.add_node("ImageScale", (400, 515), (260, 130), ["lanczos", 1280, 720, "center"], inputs=[("image", "IMAGE")], outputs=[("IMAGE", "IMAGE")])
    n_pos = g.add_node("CLIPTextEncode", (400, 80), (400, 145), [
        "Architectural interior of a serene empty modern courtroom with oak paneling, symmetrical brass desk lamps, soft overcast skylight, exact spatial depth geometry preserved, ultra-clean cinema still, strictly no people, no faces, no text, no watermark."
    ], inputs=[("clip", "CLIP")], outputs=[("CONDITIONING", "CONDITIONING")], title="正向提示词（保持景深结构一致）")
    n_guid = g.add_node("FluxGuidance", (840, 80), (210, 58), [3.5], inputs=[("conditioning", "CONDITIONING")], outputs=[("CONDITIONING", "CONDITIONING")])
    n_neg = g.add_node("CLIPTextEncode", (400, 260), (400, 96), [NEG_EMPTY_SET], inputs=[("clip", "CLIP")], outputs=[("CONDITIONING", "CONDITIONING")], title="负向防人像防文字词")
    n_apply = g.add_node("ControlNetApplyAdvanced", (840, 220), (300, 175), [0.78, 0.0, 0.85], inputs=[("positive", "CONDITIONING"), ("negative", "CONDITIONING"), ("control_net", "CONTROL_NET"), ("image", "IMAGE")], outputs=[("positive", "CONDITIONING"), ("negative", "CONDITIONING")])
    n_lat = g.add_node("EmptySD3LatentImage", (840, 430), (260, 106), [1280, 720, 1], outputs=[("LATENT", "LATENT")])
    n_ks = g.add_node("KSampler", (1190, 140), (310, 262), [420719, "fixed", 24, 1.0, "euler", "simple", 1.0], inputs=[("model", "MODEL"), ("positive", "CONDITIONING"), ("negative", "CONDITIONING"), ("latent_image", "LATENT")], outputs=[("LATENT", "LATENT")])
    n_dec = g.add_node("VAEDecode", (1540, 180), (210, 46), inputs=[("samples", "LATENT"), ("vae", "VAE")], outputs=[("IMAGE", "IMAGE")])
    n_save = g.add_node("SaveImage", (1790, 120), (300, 260), ["mac_mps_depth_consistent_set"], inputs=[("images", "IMAGE")])

    g.connect(n_clip, 0, n_pos, 0)
    g.connect(n_clip, 0, n_neg, 0)
    g.connect(n_pos, 0, n_guid, 0)
    g.connect(n_img, 0, n_scl, 0)
    g.connect(n_guid, 0, n_apply, 0)
    g.connect(n_neg, 0, n_apply, 1)
    g.connect(n_cn, 0, n_apply, 2)
    g.connect(n_scl, 0, n_apply, 3)
    g.connect(n_unet, 0, n_ks, 0)
    g.connect(n_apply, 0, n_ks, 1)
    g.connect(n_apply, 1, n_ks, 2)
    g.connect(n_lat, 0, n_ks, 3)
    g.connect(n_ks, 0, n_dec, 0)
    g.connect(n_vae, 0, n_dec, 1)
    g.connect(n_dec, 0, n_save, 0)
    return g.build()


def make_wf_08() -> dict:
    g = GraphBuilder(
        "wf_08 Mac Apple Silicon (MPS) Inpaint 无痕去杂物与空镜道具替换工作流",
        "#3b5998",
        "Native ComfyUI InpaintModelConditioning + GrowMask pipeline on MPS (SDXL fp16, zero custom CUDA nodes).",
    )
    n_ckpt = g.add_node("CheckpointLoaderSimple", (40, 80), (330, 98), ["sd_xl_base_1.0.safetensors"], outputs=[("MODEL", "MODEL"), ("CLIP", "CLIP"), ("VAE", "VAE")])
    n_img = g.add_node("LoadImage", (40, 220), (330, 240), ["empty_desk_with_mask.png", "image"], outputs=[("IMAGE", "IMAGE"), ("MASK", "MASK")], title="加载带遮罩的空镜底图（右侧编辑Mask）")
    n_grow = g.add_node("GrowMask", (410, 360), (260, 82), [10, True], inputs=[("mask", "MASK")], outputs=[("MASK", "MASK")], title="遮罩外扩羽化避免边缘接缝")
    n_pos = g.add_node("CLIPTextEncode", (410, 80), (400, 120), [
        "Clean walnut wood tabletop surface with a handcrafted celadon porcelain tea cup resting beside a brass pocket watch, matching soft window light and shallow depth of field, strictly no hands, no people, no text."
    ], inputs=[("clip", "CLIP")], outputs=[("CONDITIONING", "CONDITIONING")], title="局部重绘目标（去杂物或替换道具）")
    n_neg = g.add_node("CLIPTextEncode", (410, 225), (400, 100), [NEG_EMPTY_SET], inputs=[("clip", "CLIP")], outputs=[("CONDITIONING", "CONDITIONING")])
    n_inp = g.add_node("InpaintModelConditioning", (860, 140), (300, 160), [True], inputs=[("positive", "CONDITIONING"), ("negative", "CONDITIONING"), ("vae", "VAE"), ("pixels", "IMAGE"), ("mask", "MASK")], outputs=[("positive", "CONDITIONING"), ("negative", "CONDITIONING"), ("latent", "LATENT")])
    n_ks = g.add_node("KSampler", (1210, 120), (310, 262), [880808, "fixed", 28, 6.5, "dpmpp_2m", "karras", 0.88], inputs=[("model", "MODEL"), ("positive", "CONDITIONING"), ("negative", "CONDITIONING"), ("latent_image", "LATENT")], outputs=[("LATENT", "LATENT")])
    n_dec = g.add_node("VAEDecode", (1560, 160), (210, 46), inputs=[("samples", "LATENT"), ("vae", "VAE")], outputs=[("IMAGE", "IMAGE")])
    n_save = g.add_node("SaveImage", (1810, 100), (300, 260), ["mac_mps_inpaint_prop_swap"], inputs=[("images", "IMAGE")])

    g.connect(n_ckpt, 1, n_pos, 0)
    g.connect(n_ckpt, 1, n_neg, 0)
    g.connect(n_img, 1, n_grow, 0)
    g.connect(n_pos, 0, n_inp, 0)
    g.connect(n_neg, 0, n_inp, 1)
    g.connect(n_ckpt, 2, n_inp, 2)
    g.connect(n_img, 0, n_inp, 3)
    g.connect(n_grow, 0, n_inp, 4)
    g.connect(n_ckpt, 0, n_ks, 0)
    g.connect(n_inp, 0, n_ks, 1)
    g.connect(n_inp, 1, n_ks, 2)
    g.connect(n_inp, 2, n_ks, 3)
    g.connect(n_ks, 0, n_dec, 0)
    g.connect(n_ckpt, 2, n_dec, 1)
    g.connect(n_dec, 0, n_save, 0)
    return g.build()


def make_wf_09() -> dict:
    g = GraphBuilder(
        "wf_09 Mac Apple Silicon (MPS) 无缝平铺 PBR 材质贴图与粗糙度通道生成工作流",
        "#2e6f40",
        "Generates orthographic 2K seamless PBR Albedo + grayscale Roughness/Height map on Apple Silicon MPS via pure core nodes.",
    )
    n_ckpt = g.add_node("CheckpointLoaderSimple", (40, 80), (330, 98), ["sd_xl_base_1.0.safetensors"], outputs=[("MODEL", "MODEL"), ("CLIP", "CLIP"), ("VAE", "VAE")])
    n_pos = g.add_node("CLIPTextEncode", (420, 80), (420, 130), [
        "Seamless tileable orthographic top-down PBR albedo texture of weathered dark travertine stone and subtle hairline gold mineral veins, completely flat even diffuse studio illumination, zero directional shadows, zero perspective distortion, ultra-crisp micro-grain, strictly no text, no objects, no people."
    ], inputs=[("clip", "CLIP")], outputs=[("CONDITIONING", "CONDITIONING")], title="PBR 材质正向描述（顶视无阴影）")
    n_neg = g.add_node("CLIPTextEncode", (420, 240), (420, 95), [
        NEG_EMPTY_SET + ", harsh spotlight, vignette, perspective angle, borders, frame, seam line"
    ], inputs=[("clip", "CLIP")], outputs=[("CONDITIONING", "CONDITIONING")])
    n_lat = g.add_node("EmptyLatentImage", (420, 370), (260, 106), [1024, 1024, 1], outputs=[("LATENT", "LATENT")])
    n_ks = g.add_node("KSampler", (890, 100), (310, 262), [909091, "fixed", 30, 6.0, "dpmpp_2m", "karras", 1.0], inputs=[("model", "MODEL"), ("positive", "CONDITIONING"), ("negative", "CONDITIONING"), ("latent_image", "LATENT")], outputs=[("LATENT", "LATENT")])
    n_dec = g.add_node("VAEDecode", (1240, 140), (210, 46), inputs=[("samples", "LATENT"), ("vae", "VAE")], outputs=[("IMAGE", "IMAGE")])
    n_scl = g.add_node("ImageScale", (1490, 100), (260, 130), ["lanczos", 2048, 2048, "center"], inputs=[("image", "IMAGE")], outputs=[("IMAGE", "IMAGE")], title="升采样至 2048x2048 PBR Albedo")
    n_shp = g.add_node("ImageSharpen", (1790, 100), (260, 106), [1, 0.9, 0.35], inputs=[("image", "IMAGE")], outputs=[("IMAGE", "IMAGE")])
    n_save_a = g.add_node("SaveImage", (2090, 60), (290, 240), ["mac_mps_pbr_albedo_2k"], inputs=[("images", "IMAGE")], title="保存 Albedo 漫反射贴图")
    n_i2m = g.add_node("ImageToMask", (1490, 280), (260, 58), ["red"], inputs=[("image", "IMAGE")], outputs=[("MASK", "MASK")], title="提取灰度高度/粗糙度通道")
    n_m2i = g.add_node("MaskToImage", (1790, 280), (220, 46), inputs=[("mask", "MASK")], outputs=[("IMAGE", "IMAGE")])
    n_inv = g.add_node("ImageInvert", (1790, 360), (220, 46), inputs=[("image", "IMAGE")], outputs=[("IMAGE", "IMAGE")], title="反相生成 Roughness 粗糙度贴图")
    n_save_r = g.add_node("SaveImage", (2090, 320), (290, 240), ["mac_mps_pbr_roughness_2k"], inputs=[("images", "IMAGE")], title="保存 Roughness 粗糙度贴图")

    g.connect(n_ckpt, 1, n_pos, 0)
    g.connect(n_ckpt, 1, n_neg, 0)
    g.connect(n_ckpt, 0, n_ks, 0)
    g.connect(n_pos, 0, n_ks, 1)
    g.connect(n_neg, 0, n_ks, 2)
    g.connect(n_lat, 0, n_ks, 3)
    g.connect(n_ks, 0, n_dec, 0)
    g.connect(n_ckpt, 2, n_dec, 1)
    g.connect(n_dec, 0, n_scl, 0)
    g.connect(n_scl, 0, n_shp, 0)
    g.connect(n_shp, 0, n_save_a, 0)
    g.connect(n_scl, 0, n_i2m, 0)
    g.connect(n_i2m, 0, n_m2i, 0)
    g.connect(n_m2i, 0, n_inv, 0)
    g.connect(n_inv, 0, n_save_r, 0)
    return g.build()


def make_wf_10() -> dict:
    g = GraphBuilder(
        "wf_10 Mac Apple Silicon (MPS) Outpaint 9:16 竖屏 <-> 16:9 横屏智能扩图工作流",
        "#6a4c93",
        "Uses native ImagePadForOutpaint + InpaintModelConditioning on MPS to expand 9:16 vertical scenery cleanly into 16:9 widescreen (adjust left/right or top/bottom padding to reverse).",
    )
    n_ckpt = g.add_node("CheckpointLoaderSimple", (40, 80), (330, 98), ["sd_xl_base_1.0.safetensors"], outputs=[("MODEL", "MODEL"), ("CLIP", "CLIP"), ("VAE", "VAE")])
    n_img = g.add_node("LoadImage", (40, 220), (330, 220), ["vertical_scenery_9x16.png", "image"], outputs=[("IMAGE", "IMAGE"), ("MASK", "MASK")], title="加载 9:16 原始空镜底图")
    n_pre = g.add_node("ImageScale", (410, 320), (260, 130), ["lanczos", 608, 1080, "center"], inputs=[("image", "IMAGE")], outputs=[("IMAGE", "IMAGE")], title="预缩放基准高度至 1080")
    n_pad = g.add_node("ImagePadForOutpaint", (710, 320), (280, 174), [336, 0, 336, 0, 64], inputs=[("image", "IMAGE")], outputs=[("IMAGE", "IMAGE"), ("MASK", "MASK")], title="左右各扩 336px -> 1280x1080 (改上下即横转竖)")
    n_pos = g.add_node("CLIPTextEncode", (410, 80), (420, 105), [
        "Seamless cinematic widescreen continuation of misty alpine valley and pine ridges at twilight, matching color palette, lens bokeh, atmospheric haze and lighting direction, strictly no people, no text."
    ], inputs=[("clip", "CLIP")], outputs=[("CONDITIONING", "CONDITIONING")])
    n_neg = g.add_node("CLIPTextEncode", (410, 200), (420, 90), [NEG_EMPTY_SET + ", hard border, split frame, collage"], inputs=[("clip", "CLIP")], outputs=[("CONDITIONING", "CONDITIONING")])
    n_inp = g.add_node("InpaintModelConditioning", (1040, 140), (300, 160), [True], inputs=[("positive", "CONDITIONING"), ("negative", "CONDITIONING"), ("vae", "VAE"), ("pixels", "IMAGE"), ("mask", "MASK")], outputs=[("positive", "CONDITIONING"), ("negative", "CONDITIONING"), ("latent", "LATENT")])
    n_ks = g.add_node("KSampler", (1380, 120), (310, 262), [101016, "fixed", 28, 6.0, "dpmpp_2m", "karras", 1.0], inputs=[("model", "MODEL"), ("positive", "CONDITIONING"), ("negative", "CONDITIONING"), ("latent_image", "LATENT")], outputs=[("LATENT", "LATENT")])
    n_dec = g.add_node("VAEDecode", (1730, 160), (210, 46), inputs=[("samples", "LATENT"), ("vae", "VAE")], outputs=[("IMAGE", "IMAGE")])
    n_out = g.add_node("ImageScale", (1980, 140), (260, 130), ["lanczos", 1920, 1080, "center"], inputs=[("image", "IMAGE")], outputs=[("IMAGE", "IMAGE")], title="输出标准 1920x1080 (16:9)")
    n_save = g.add_node("SaveImage", (2280, 100), (300, 250), ["mac_mps_outpaint_16x9"], inputs=[("images", "IMAGE")])

    g.connect(n_ckpt, 1, n_pos, 0)
    g.connect(n_ckpt, 1, n_neg, 0)
    g.connect(n_img, 0, n_pre, 0)
    g.connect(n_pre, 0, n_pad, 0)
    g.connect(n_pos, 0, n_inp, 0)
    g.connect(n_neg, 0, n_inp, 1)
    g.connect(n_ckpt, 2, n_inp, 2)
    g.connect(n_pad, 0, n_inp, 3)
    g.connect(n_pad, 1, n_inp, 4)
    g.connect(n_ckpt, 0, n_ks, 0)
    g.connect(n_inp, 0, n_ks, 1)
    g.connect(n_inp, 1, n_ks, 2)
    g.connect(n_inp, 2, n_ks, 3)
    g.connect(n_ks, 0, n_dec, 0)
    g.connect(n_ckpt, 2, n_dec, 1)
    g.connect(n_dec, 0, n_out, 0)
    g.connect(n_out, 0, n_save, 0)
    return g.build()


def make_wf_11() -> dict:
    g = GraphBuilder(
        "wf_11 Mac Apple Silicon (MPS) Relight 昼转夜匹配空镜重打光工作流",
        "#1b3a4b",
        "Locked-camera Day-to-Night relighting via Flux MPS (default dtype) + Canny structural edge lock + 0.62 denoise img2img latent anchor.",
    )
    n_unet = g.add_node("UNETLoader", (40, 80), (320, 82), ["flux1-dev.safetensors", "default"], outputs=[("MODEL", "MODEL")])
    n_clip = g.add_node("DualCLIPLoader", (40, 195), (320, 106), ["t5xxl_fp16.safetensors", "clip_l.safetensors", "flux"], outputs=[("CLIP", "CLIP")])
    n_vae = g.add_node("VAELoader", (40, 335), (320, 58), ["ae.safetensors"], outputs=[("VAE", "VAE")])
    n_cn = g.add_node("ControlNetLoader", (40, 425), (320, 58), ["flux-canny-controlnet-bf16.safetensors"], outputs=[("CONTROL_NET", "CONTROL_NET")])
    n_img = g.add_node("LoadImage", (40, 515), (320, 220), ["daytime_empty_apartment.png", "image"], outputs=[("IMAGE", "IMAGE"), ("MASK", "MASK")], title="加载白天固定机位空镜原图")
    n_scl = g.add_node("ImageScale", (400, 515), (260, 130), ["lanczos", 1280, 720, "center"], inputs=[("image", "IMAGE")], outputs=[("IMAGE", "IMAGE")])
    n_canny = g.add_node("Canny", (700, 515), (240, 82), [0.35, 0.78], inputs=[("image", "IMAGE")], outputs=[("IMAGE", "IMAGE")], title="提取建筑硬边防止昼夜变形")
    n_enc = g.add_node("VAEEncode", (700, 415), (220, 46), inputs=[("pixels", "IMAGE"), ("vae", "VAE")], outputs=[("LATENT", "LATENT")])
    n_pos = g.add_node("CLIPTextEncode", (400, 80), (410, 135), [
        "Same exact uninhabited room transformed into quiet midnight night scene, deep cobalt moonlight streaming across the hardwood floor through tall windows, warm 2700K practical table lamp glow casting soft amber pools, rich cinema shadows, strictly no people, no faces, no text."
    ], inputs=[("clip", "CLIP")], outputs=[("CONDITIONING", "CONDITIONING")], title="夜间重打光提示词（冷月光+暖台灯）")
    n_guid = g.add_node("FluxGuidance", (850, 80), (210, 58), [3.8], inputs=[("conditioning", "CONDITIONING")], outputs=[("CONDITIONING", "CONDITIONING")])
    n_neg = g.add_node("CLIPTextEncode", (400, 245), (410, 95), [NEG_EMPTY_SET + ", harsh noon sun, bright daylight"], inputs=[("clip", "CLIP")], outputs=[("CONDITIONING", "CONDITIONING")])
    n_apply = g.add_node("ControlNetApplyAdvanced", (980, 220), (300, 175), [0.72, 0.0, 0.80], inputs=[("positive", "CONDITIONING"), ("negative", "CONDITIONING"), ("control_net", "CONTROL_NET"), ("image", "IMAGE")], outputs=[("positive", "CONDITIONING"), ("negative", "CONDITIONING")])
    n_ks = g.add_node("KSampler", (1330, 140), (310, 262), [112233, "fixed", 24, 1.0, "euler", "simple", 0.62], inputs=[("model", "MODEL"), ("positive", "CONDITIONING"), ("negative", "CONDITIONING"), ("latent_image", "LATENT")], outputs=[("LATENT", "LATENT")])
    n_dec = g.add_node("VAEDecode", (1680, 180), (210, 46), inputs=[("samples", "LATENT"), ("vae", "VAE")], outputs=[("IMAGE", "IMAGE")])
    n_save = g.add_node("SaveImage", (1930, 120), (300, 250), ["mac_mps_relight_night_set"], inputs=[("images", "IMAGE")])

    g.connect(n_clip, 0, n_pos, 0)
    g.connect(n_clip, 0, n_neg, 0)
    g.connect(n_pos, 0, n_guid, 0)
    g.connect(n_img, 0, n_scl, 0)
    g.connect(n_scl, 0, n_canny, 0)
    g.connect(n_scl, 0, n_enc, 0)
    g.connect(n_vae, 0, n_enc, 1)
    g.connect(n_guid, 0, n_apply, 0)
    g.connect(n_neg, 0, n_apply, 1)
    g.connect(n_cn, 0, n_apply, 2)
    g.connect(n_canny, 0, n_apply, 3)
    g.connect(n_unet, 0, n_ks, 0)
    g.connect(n_apply, 0, n_ks, 1)
    g.connect(n_apply, 1, n_ks, 2)
    g.connect(n_enc, 0, n_ks, 3)
    g.connect(n_ks, 0, n_dec, 0)
    g.connect(n_vae, 0, n_dec, 1)
    g.connect(n_dec, 0, n_save, 0)
    return g.build()


def make_wf_12() -> dict:
    g = GraphBuilder(
        "wf_12 Mac Apple Silicon (MPS) 批量电影锐化+光晕柔焦+胶片颗粒精修工作流",
        "#7f4f24",
        "Zero-drift optical finishing pipeline on MPS: 4x-UltraSharp upscale -> 1080p/4K Lanczos scale -> subtle optical sharpen -> halation blur screen blend -> native ImageAddNoise 35mm film grain.",
    )
    n_img = g.add_node("LoadImage", (40, 100), (320, 220), ["ai_render_empty_scenery.png", "image"], outputs=[("IMAGE", "IMAGE"), ("MASK", "MASK")], title="加载待精修 AI 空镜帧")
    n_upm = g.add_node("UpscaleModelLoader", (40, 360), (320, 58), ["4x-UltraSharp.pth"], outputs=[("UPSCALE_MODEL", "UPSCALE_MODEL")])
    n_up = g.add_node("ImageUpscaleWithModel", (410, 140), (270, 58), inputs=[("upscale_model", "UPSCALE_MODEL"), ("image", "IMAGE")], outputs=[("IMAGE", "IMAGE")])
    n_scl = g.add_node("ImageScale", (720, 120), (260, 130), ["lanczos", 1920, 1080, "center"], inputs=[("image", "IMAGE")], outputs=[("IMAGE", "IMAGE")], title="超采样缩回 1920x1080 消除锯齿")
    n_shp = g.add_node("ImageSharpen", (1020, 100), (260, 106), [1, 0.8, 0.32], inputs=[("image", "IMAGE")], outputs=[("IMAGE", "IMAGE")], title="微锐化微反差增强")
    n_blr = g.add_node("ImageBlur", (1020, 260), (260, 82), [6, 2.4], inputs=[("image", "IMAGE")], outputs=[("IMAGE", "IMAGE")], title="柔和光晕提取分支")
    n_bld = g.add_node("ImageBlend", (1330, 140), (260, 106), [0.10, "screen"], inputs=[("image1", "IMAGE"), ("image2", "IMAGE")], outputs=[("IMAGE", "IMAGE")], title="10% Screen 柔和电影光晕")
    n_grn = g.add_node("ImageAddNoise", (1630, 140), (260, 120), [12035, "fixed", 0.025], inputs=[("image", "IMAGE")], outputs=[("IMAGE", "IMAGE")], title="内置 35mm 细微有机胶片颗粒")
    n_save = g.add_node("SaveImage", (1930, 100), (300, 260), ["mac_mps_film_grain_master"], inputs=[("images", "IMAGE")])

    g.connect(n_upm, 0, n_up, 0)
    g.connect(n_img, 0, n_up, 1)
    g.connect(n_up, 0, n_scl, 0)
    g.connect(n_scl, 0, n_shp, 0)
    g.connect(n_shp, 0, n_blr, 0)
    g.connect(n_shp, 0, n_bld, 0)
    g.connect(n_blr, 0, n_bld, 1)
    g.connect(n_bld, 0, n_grn, 0)
    g.connect(n_grn, 0, n_save, 0)
    return g.build()


def validate_workflow(wf: dict, name: str) -> None:
    raw = json.dumps(wf, ensure_ascii=False).lower()
    for bad in FORBIDDEN_TOKENS:
        assert bad not in raw, f"{name} contains forbidden CUDA/fp8 token: {bad}"
    node_ids = {n["id"]: n for n in wf["nodes"]}
    assert wf["last_node_id"] == max(node_ids), f"{name} last_node_id mismatch"
    link_ids = {l[0]: l for l in wf["links"]}
    assert wf["last_link_id"] == max(link_ids), f"{name} last_link_id mismatch"
    for lid, s_id, s_slot, d_id, d_slot, dtype in wf["links"]:
        assert s_id in node_ids and d_id in node_ids, f"{name} link {lid} bad node id"
        assert lid in node_ids[s_id]["outputs"][s_slot]["links"], f"{name} link {lid} missing on src"
        assert node_ids[d_id]["inputs"][d_slot]["link"] == lid, f"{name} link {lid} missing on dst"
        assert node_ids[s_id]["outputs"][s_slot]["type"] == dtype
        assert node_ids[d_id]["inputs"][d_slot]["type"] == dtype


def main() -> None:
    workflows = {
        "wf_07_mac_mps_controlnet_depth_empty_set_consistency.json": make_wf_07(),
        "wf_08_mac_mps_inpaint_object_removal_prop_swap.json": make_wf_08(),
        "wf_09_mac_mps_seamless_tileable_pbr_texture.json": make_wf_09(),
        "wf_10_mac_mps_outpaint_9x16_16x9_backdrop_expander.json": make_wf_10(),
        "wf_11_mac_mps_relight_day_to_night_empty_set.json": make_wf_11(),
        "wf_12_mac_mps_batch_sharpen_film_grain_finishing.json": make_wf_12(),
    }
    for fname, wf in workflows.items():
        validate_workflow(wf, fname)
        out = OUT_DIR / fname
        out.write_text(json.dumps(wf, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        # Reload verify
        reloaded = json.loads(out.read_text(encoding="utf-8"))
        validate_workflow(reloaded, fname)
    print(f"OK: generated and verified {len(workflows)} MPS-safe ComfyUI workflows (wf_07..wf_12)")


if __name__ == "__main__":
    main()

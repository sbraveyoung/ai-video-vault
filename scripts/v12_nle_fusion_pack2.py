#!/usr/bin/env python3
"""V12d: Generate 10 DaVinci Resolve Fusion .setting macro nodes (fusion_11..20)
in 16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/.
Valid Tools = ordered() MacroOperator Lua syntax.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
NLE_DIR = ROOT / "16_comfyui_and_automation_workflows_本地工作流与剪辑自动化" / "nle_macros_and_scripts"

FUSION_MACROS: list[tuple[str, str]] = [
    (
        "fusion_11_胶片红晕溢出光斑_HalationFilmBloom.setting",
        """{
	Tools = ordered() {
		HalationFilmBloom = MacroOperator {
			Inputs = ordered() {
				MainInput1 = InstanceInput { SourceOp = "HalationPipe", Source = "Input" },
				Input1 = InstanceInput { SourceOp = "RedHighlightGlow", Source = "Threshold", Name = "Halation Threshold", Default = 0.72 },
				Input2 = InstanceInput { SourceOp = "RedHighlightGlow", Source = "Gain", Name = "Red-Orange Spill Gain", Default = 1.35 },
				Input3 = InstanceInput { SourceOp = "RedHighlightGlow", Source = "XGlowSize", Name = "Halation Spread", Default = 18.0 },
				Input4 = InstanceInput { SourceOp = "HalationMerge", Source = "Blend", Name = "Overall Mix", Default = 0.65 },
			},
			Outputs = {
				MainOutput1 = InstanceOutput { SourceOp = "HalationMerge", Source = "Output" },
			},
			ViewInfo = GroupInfo { Pos = { 0, 0 } },
			Tools = ordered() {
				HalationPipe = PipeRouter {},
				RedHighlightGlow = SoftGlow {
					Inputs = {
						Input = Input { SourceOp = "HalationPipe", Source = "Output" },
						Filter = Input { Value = FuID { "Gaussian" } },
						Threshold = Input { Value = 0.72 },
						Gain = Input { Value = 1.35 },
						XGlowSize = Input { Value = 18.0 },
						RedScale = Input { Value = 1.45 },
						GreenScale = Input { Value = 0.42 },
						BlueScale = Input { Value = 0.10 },
						Blend = Input { Value = 1.0 },
					},
				},
				HalationMerge = Merge {
					Inputs = {
						Background = Input { SourceOp = "HalationPipe", Source = "Output" },
						Foreground = Input { SourceOp = "RedHighlightGlow", Source = "Output" },
						ApplyMode = Input { Value = FuID { "Screen" } },
						Blend = Input { Value = 0.65 },
					},
				},
			},
		},
	},
	ActiveTool = "HalationFilmBloom",
}
""",
    ),
    (
        "fusion_12_径向极速推拉动感模糊_RadialSpeedZoomBlur.setting",
        """{
	Tools = ordered() {
		RadialSpeedZoomBlur = MacroOperator {
			Inputs = ordered() {
				MainInput1 = InstanceInput { SourceOp = "ZoomBlurCore", Source = "Input" },
				Input1 = InstanceInput { SourceOp = "ZoomBlurCore", Source = "Length", Name = "Zoom Blur Amount", Default = 0.045 },
				Input2 = InstanceInput { SourceOp = "ZoomBlurCore", Source = "Center", Name = "Focal Point" },
				Input3 = InstanceInput { SourceOp = "EdgeMask", Source = "SoftEdge", Name = "Center Sharpness Feather", Default = 0.28 },
				Input4 = InstanceInput { SourceOp = "ZoomPunch", Source = "Size", Name = "Impact Punch Scale", Default = 1.06 },
			},
			Outputs = {
				MainOutput1 = InstanceOutput { SourceOp = "ZoomPunch", Source = "Output" },
			},
			ViewInfo = GroupInfo { Pos = { 0, 0 } },
			Tools = ordered() {
				EdgeMask = EllipseMask {
					Inputs = {
						Invert = Input { Value = 1 },
						Width = Input { Value = 0.58 },
						Height = Input { Value = 0.58 },
						SoftEdge = Input { Value = 0.28 },
					},
				},
				ZoomBlurCore = DirectionalBlur {
					Inputs = {
						Type = Input { Value = 2 },
						Length = Input { Value = 0.045 },
						Center = Input { Value = { 0.5, 0.5 } },
						EffectMask = Input { SourceOp = "EdgeMask", Source = "Mask" },
					},
				},
				ZoomPunch = Transform {
					Inputs = {
						Input = Input { SourceOp = "ZoomBlurCore", Source = "Output" },
						Size = Input { Value = 1.06 },
						Edges = Input { Value = 3 },
					},
				},
			},
		},
	},
	ActiveTool = "RadialSpeedZoomBlur",
}
""",
    ),
    (
        "fusion_13_双色调电影风格化_DualToneDuotoneStylizer.setting",
        """{
	Tools = ordered() {
		DualToneDuotoneStylizer = MacroOperator {
			Inputs = ordered() {
				MainInput1 = InstanceInput { SourceOp = "LumaExtract", Source = "Input" },
				Input1 = InstanceInput { SourceOp = "DuoGrade", Source = "ColorRanges", Name = "Tone Range" },
				Input2 = InstanceInput { SourceOp = "ShadowTint", Source = "TopLeftRed", Name = "Shadow Red", Default = 0.06 },
				Input3 = InstanceInput { SourceOp = "ShadowTint", Source = "TopLeftBlue", Name = "Shadow Blue", Default = 0.22 },
				Input4 = InstanceInput { SourceOp = "DuoMix", Source = "Blend", Name = "Duotone Intensity", Default = 0.85 },
			},
			Outputs = {
				MainOutput1 = InstanceOutput { SourceOp = "DuoMix", Source = "Output" },
			},
			ViewInfo = GroupInfo { Pos = { 0, 0 } },
			Tools = ordered() {
				LumaExtract = ColorCorrector {
					Inputs = {
						WheelSaturation1 = Input { Value = 0.0 },
						MasterRGBContrast = Input { Value = 1.18 },
					},
				},
				ShadowTint = Background {
					Inputs = {
						Width = Input { Value = 1920 },
						Height = Input { Value = 1080 },
						TopLeftRed = Input { Value = 0.06 },
						TopLeftGreen = Input { Value = 0.14 },
						TopLeftBlue = Input { Value = 0.22 },
					},
				},
				DuoGrade = ColorGain {
					Inputs = {
						Input = Input { SourceOp = "LumaExtract", Source = "Output" },
						GainRed = Input { Value = 1.18 },
						GainGreen = Input { Value = 0.88 },
						GainBlue = Input { Value = 0.56 },
						LiftRed = Input { Value = 0.04 },
						LiftGreen = Input { Value = 0.10 },
						LiftBlue = Input { Value = 0.16 },
					},
				},
				DuoMix = Merge {
					Inputs = {
						Background = Input { SourceOp = "ShadowTint", Source = "Output" },
						Foreground = Input { SourceOp = "DuoGrade", Source = "Output" },
						ApplyMode = Input { Value = FuID { "Screen" } },
						Blend = Input { Value = 0.85 },
					},
				},
			},
		},
	},
	ActiveTool = "DualToneDuotoneStylizer",
}
""",
    ),
    (
        "fusion_14_磨砂冰霜暗角边框_FrostVignetteBorder.setting",
        """{
	Tools = ordered() {
		FrostVignetteBorder = MacroOperator {
			Inputs = ordered() {
				MainInput1 = InstanceInput { SourceOp = "FrostPipe", Source = "Input" },
				Input1 = InstanceInput { SourceOp = "FrostBlur", Source = "XBlurSize", Name = "Frost Blur Radius", Default = 14.0 },
				Input2 = InstanceInput { SourceOp = "VignetteRing", Source = "Width", Name = "Clear Inner Width", Default = 0.78 },
				Input3 = InstanceInput { SourceOp = "VignetteRing", Source = "SoftEdge", Name = "Frost Feather", Default = 0.18 },
				Input4 = InstanceInput { SourceOp = "FrostMerge", Source = "Blend", Name = "Frost Opacity", Default = 0.82 },
			},
			Outputs = {
				MainOutput1 = InstanceOutput { SourceOp = "FrostMerge", Source = "Output" },
			},
			ViewInfo = GroupInfo { Pos = { 0, 0 } },
			Tools = ordered() {
				FrostPipe = PipeRouter {},
				VignetteRing = EllipseMask {
					Inputs = {
						Invert = Input { Value = 1 },
						Width = Input { Value = 0.78 },
						Height = Input { Value = 0.82 },
						SoftEdge = Input { Value = 0.18 },
					},
				},
				FrostBlur = Blur {
					Inputs = {
						Input = Input { SourceOp = "FrostPipe", Source = "Output" },
						XBlurSize = Input { Value = 14.0 },
						EffectMask = Input { SourceOp = "VignetteRing", Source = "Mask" },
					},
				},
				FrostTint = BrightnessContrast {
					Inputs = {
						Input = Input { SourceOp = "FrostBlur", Source = "Output" },
						Gain = Input { Value = 1.08 },
						Saturation = Input { Value = 0.72 },
						EffectMask = Input { SourceOp = "VignetteRing", Source = "Mask" },
					},
				},
				FrostMerge = Merge {
					Inputs = {
						Background = Input { SourceOp = "FrostPipe", Source = "Output" },
						Foreground = Input { SourceOp = "FrostTint", Source = "Output" },
						Blend = Input { Value = 0.82 },
					},
				},
			},
		},
	},
	ActiveTool = "FrostVignetteBorder",
}
""",
    ),
    (
        "fusion_15_电流边缘故障闪动_ElectricGlitchEdge.setting",
        """{
	Tools = ordered() {
		ElectricGlitchEdge = MacroOperator {
			Inputs = ordered() {
				MainInput1 = InstanceInput { SourceOp = "EdgePipe", Source = "Input" },
				Input1 = InstanceInput { SourceOp = "EdgeDetect", Source = "Filter", Name = "Edge Sobel Filter" },
				Input2 = InstanceInput { SourceOp = "ElectricGlow", Source = "Gain", Name = "Electric Glow Gain", Default = 2.4 },
				Input3 = InstanceInput { SourceOp = "EdgeDisplace", Source = "RefractionStrength", Name = "Jitter Amount", Default = 0.022 },
				Input4 = InstanceInput { SourceOp = "ElectricMix", Source = "Blend", Name = "Overlay Intensity", Default = 0.78 },
			},
			Outputs = {
				MainOutput1 = InstanceOutput { SourceOp = "ElectricMix", Source = "Output" },
			},
			ViewInfo = GroupInfo { Pos = { 0, 0 } },
			Tools = ordered() {
				EdgePipe = PipeRouter {},
				EdgeDetect = Filter {
					Inputs = {
						Input = Input { SourceOp = "EdgePipe", Source = "Output" },
						FilterType = Input { Value = 4 },
					},
				},
				JitterNoise = FastNoise {
					Inputs = {
						Width = Input { Value = 1920 },
						Height = Input { Value = 1080 },
						XScale = Input { Value = 2.5 },
						YScale = Input { Value = 60.0 },
						SeetheRate = Input { Value = 3.2 },
					},
				},
				EdgeDisplace = Displace {
					Inputs = {
						Input = Input { SourceOp = "EdgeDetect", Source = "Output" },
						Foreground = Input { SourceOp = "JitterNoise", Source = "Output" },
						Type = Input { Value = 1 },
						RefractionStrength = Input { Value = 0.022 },
					},
				},
				ElectricGlow = SoftGlow {
					Inputs = {
						Input = Input { SourceOp = "EdgeDisplace", Source = "Output" },
						Gain = Input { Value = 2.4 },
						XGlowSize = Input { Value = 12.0 },
						RedScale = Input { Value = 0.25 },
						GreenScale = Input { Value = 1.15 },
						BlueScale = Input { Value = 1.65 },
					},
				},
				ElectricMix = Merge {
					Inputs = {
						Background = Input { SourceOp = "EdgePipe", Source = "Output" },
						Foreground = Input { SourceOp = "ElectricGlow", Source = "Output" },
						ApplyMode = Input { Value = FuID { "Screen" } },
						Blend = Input { Value = 0.78 },
					},
				},
			},
		},
	},
	ActiveTool = "ElectricGlitchEdge",
}
""",
    ),
    (
        "fusion_16_视差微距镜头漂移_ParallaxSubtleCameraDrift.setting",
        """{
	Tools = ordered() {
		ParallaxSubtleCameraDrift = MacroOperator {
			Inputs = ordered() {
				MainInput1 = InstanceInput { SourceOp = "DriftTransform", Source = "Input" },
				Input1 = InstanceInput { SourceOp = "DriftTransform", Source = "Size", Name = "Overscan Scale", Default = 1.08 },
				Input2 = InstanceInput { SourceOp = "DriftTransform", Source = "Angle", Name = "Micro Tilt (Deg)", Default = 0.0 },
				Input3 = InstanceInput { SourceOp = "DriftTransform", Source = "MotionBlur", Name = "Enable Motion Blur", Default = 1 },
			},
			Outputs = {
				MainOutput1 = InstanceOutput { SourceOp = "DriftTransform", Source = "Output" },
			},
			ViewInfo = GroupInfo { Pos = { 0, 0 } },
			Tools = ordered() {
				DriftTransform = Transform {
					Inputs = {
						Center = Input {
							Value = { 0.5, 0.5 },
							Expression = "Point(0.5 + 0.012 * sin(time * 0.045), 0.5 + 0.008 * cos(time * 0.032))",
						},
						Size = Input {
							Value = 1.08,
							Expression = "1.06 + 0.025 * sin(time * 0.02)",
						},
						Angle = Input {
							Value = 0.0,
							Expression = "0.45 * sin(time * 0.038)",
						},
						Edges = Input { Value = 3 },
						MotionBlur = Input { Value = 1 },
						Quality = Input { Value = 4 },
					},
				},
			},
		},
	},
	ActiveTool = "ParallaxSubtleCameraDrift",
}
""",
    ),
    (
        "fusion_17_高光柔滚电影柔焦_SoftGlowHighlightRollOff.setting",
        """{
	Tools = ordered() {
		SoftGlowHighlightRollOff = MacroOperator {
			Inputs = ordered() {
				MainInput1 = InstanceInput { SourceOp = "RollOffPipe", Source = "Input" },
				Input1 = InstanceInput { SourceOp = "ProMistGlow", Source = "Threshold", Name = "Diffusion Threshold", Default = 0.58 },
				Input2 = InstanceInput { SourceOp = "ProMistGlow", Source = "XGlowSize", Name = "Soft Diffusion Radius", Default = 22.0 },
				Input3 = InstanceInput { SourceOp = "HighlightCompress", Source = "Gain", Name = "Highlight Ceiling", Default = 0.94 },
				Input4 = InstanceInput { SourceOp = "RollOffMix", Source = "Blend", Name = "Black Pro-Mist Blend", Default = 0.42 },
			},
			Outputs = {
				MainOutput1 = InstanceOutput { SourceOp = "RollOffMix", Source = "Output" },
			},
			ViewInfo = GroupInfo { Pos = { 0, 0 } },
			Tools = ordered() {
				RollOffPipe = PipeRouter {},
				HighlightCompress = BrightnessContrast {
					Inputs = {
						Input = Input { SourceOp = "RollOffPipe", Source = "Output" },
						Gain = Input { Value = 0.94 },
						Lift = Input { Value = 0.012 },
						Gamma = Input { Value = 1.04 },
					},
				},
				ProMistGlow = SoftGlow {
					Inputs = {
						Input = Input { SourceOp = "HighlightCompress", Source = "Output" },
						Threshold = Input { Value = 0.58 },
						Gain = Input { Value = 0.92 },
						XGlowSize = Input { Value = 22.0 },
						RedScale = Input { Value = 1.04 },
						GreenScale = Input { Value = 1.00 },
						BlueScale = Input { Value = 0.94 },
					},
				},
				RollOffMix = Merge {
					Inputs = {
						Background = Input { SourceOp = "HighlightCompress", Source = "Output" },
						Foreground = Input { SourceOp = "ProMistGlow", Source = "Output" },
						ApplyMode = Input { Value = FuID { "Screen" } },
						Blend = Input { Value = 0.42 },
					},
				},
			},
		},
	},
	ActiveTool = "SoftGlowHighlightRollOff",
}
""",
    ),
    (
        "fusion_18_三栏分屏几何网格_SplitScreen3ColGrid.setting",
        """{
	Tools = ordered() {
		SplitScreen3ColGrid = MacroOperator {
			Inputs = ordered() {
				MainInput1 = InstanceInput { SourceOp = "MergeMid", Source = "Background", Name = "Left Column Media" },
				MainInput2 = InstanceInput { SourceOp = "MidTransform", Source = "Input", Name = "Center Column Media" },
				MainInput3 = InstanceInput { SourceOp = "RightTransform", Source = "Input", Name = "Right Column Media" },
				Input1 = InstanceInput { SourceOp = "DividerLeft", Source = "Width", Name = "Divider Thickness", Default = 0.004 },
			},
			Outputs = {
				MainOutput1 = InstanceOutput { SourceOp = "MergeDividers", Source = "Output" },
			},
			ViewInfo = GroupInfo { Pos = { 0, 0 } },
			Tools = ordered() {
				MidMask = RectangleMask {
					Inputs = { Center = Input { Value = { 0.5, 0.5 } }, Width = Input { Value = 0.333 }, Height = Input { Value = 1.0 } },
				},
				RightMask = RectangleMask {
					Inputs = { Center = Input { Value = { 0.833, 0.5 } }, Width = Input { Value = 0.334 }, Height = Input { Value = 1.0 } },
				},
				MidTransform = Transform {
					Inputs = { EffectMask = Input { SourceOp = "MidMask", Source = "Mask" }, Size = Input { Value = 1.0 } },
				},
				RightTransform = Transform {
					Inputs = { EffectMask = Input { SourceOp = "RightMask", Source = "Mask" }, Size = Input { Value = 1.0 } },
				},
				MergeMid = Merge {
					Inputs = { Foreground = Input { SourceOp = "MidTransform", Source = "Output" } },
				},
				MergeRight = Merge {
					Inputs = {
						Background = Input { SourceOp = "MergeMid", Source = "Output" },
						Foreground = Input { SourceOp = "RightTransform", Source = "Output" },
					},
				},
				DividerLeft = RectangleMask {
					Inputs = { Center = Input { Value = { 0.333, 0.5 } }, Width = Input { Value = 0.004 }, Height = Input { Value = 1.0 } },
				},
				DividerRight = RectangleMask {
					Inputs = {
						EffectMask = Input { SourceOp = "DividerLeft", Source = "Mask" },
						PaintMode = Input { Value = FuID { "Add" } },
						Center = Input { Value = { 0.666, 0.5 } },
						Width = Input { Value = 0.004 },
						Height = Input { Value = 1.0 },
					},
				},
				DividerBars = Background {
					Inputs = {
						Width = Input { Value = 1920 },
						Height = Input { Value = 1080 },
						TopLeftRed = Input { Value = 0.92 },
						TopLeftGreen = Input { Value = 0.86 },
						TopLeftBlue = Input { Value = 0.72 },
						EffectMask = Input { SourceOp = "DividerRight", Source = "Mask" },
					},
				},
				MergeDividers = Merge {
					Inputs = {
						Background = Input { SourceOp = "MergeRight", Source = "Output" },
						Foreground = Input { SourceOp = "DividerBars", Source = "Output" },
					},
				},
			},
		},
	},
	ActiveTool = "SplitScreen3ColGrid",
}
""",
    ),
    (
        "fusion_19_温暖烛火微光闪烁_WarmCandlelightFlicker.setting",
        """{
	Tools = ordered() {
		WarmCandlelightFlicker = MacroOperator {
			Inputs = ordered() {
				MainInput1 = InstanceInput { SourceOp = "CandleGain", Source = "Input" },
				Input1 = InstanceInput { SourceOp = "CandleGlow", Source = "Gain", Name = "Warm Glow Gain", Default = 0.85 },
				Input2 = InstanceInput { SourceOp = "CandleGlow", Source = "XGlowSize", Name = "Candle Glow Radius", Default = 24.0 },
				Input3 = InstanceInput { SourceOp = "CandleGain", Source = "Blend", Name = "Flicker Intensity", Default = 0.75 },
			},
			Outputs = {
				MainOutput1 = InstanceOutput { SourceOp = "CandleGlow", Source = "Output" },
			},
			ViewInfo = GroupInfo { Pos = { 0, 0 } },
			Tools = ordered() {
				CandleGain = BrightnessContrast {
					Inputs = {
						Gain = Input {
							Value = 1.02,
							Expression = "1.0 + 0.055 * sin(time * 0.63) + 0.03 * cos(time * 1.47)",
						},
						Gamma = Input { Value = 1.03 },
						Blend = Input { Value = 0.75 },
					},
				},
				WarmShift = ColorGain {
					Inputs = {
						Input = Input { SourceOp = "CandleGain", Source = "Output" },
						GainRed = Input { Value = 1.12 },
						GainGreen = Input { Value = 0.98 },
						GainBlue = Input { Value = 0.82 },
					},
				},
				CandleGlow = SoftGlow {
					Inputs = {
						Input = Input { SourceOp = "WarmShift", Source = "Output" },
						Threshold = Input { Value = 0.55 },
						Gain = Input { Value = 0.85 },
						XGlowSize = Input { Value = 24.0 },
						RedScale = Input { Value = 1.25 },
						GreenScale = Input { Value = 0.88 },
						BlueScale = Input { Value = 0.42 },
						Blend = Input { Value = 0.55 },
					},
				},
			},
		},
	},
	ActiveTool = "WarmCandlelightFlicker",
}
""",
    ),
    (
        "fusion_20_棱镜色散边缘分光_ChromaticPrismEdgeSplit.setting",
        """{
	Tools = ordered() {
		ChromaticPrismEdgeSplit = MacroOperator {
			Inputs = ordered() {
				MainInput1 = InstanceInput { SourceOp = "PrismPipe", Source = "Input" },
				Input1 = InstanceInput { SourceOp = "ScaleRed", Source = "Size", Name = "Red Radial Spread", Default = 1.012 },
				Input2 = InstanceInput { SourceOp = "ScaleBlue", Source = "Size", Name = "Blue Radial Spread", Default = 0.988 },
				Input3 = InstanceInput { SourceOp = "OuterRingMask", Source = "SoftEdge", Name = "Edge Falloff Feather", Default = 0.25 },
				Input4 = InstanceInput { SourceOp = "PrismMix", Source = "Blend", Name = "Prism Blend", Default = 0.88 },
			},
			Outputs = {
				MainOutput1 = InstanceOutput { SourceOp = "PrismMix", Source = "Output" },
			},
			ViewInfo = GroupInfo { Pos = { 0, 0 } },
			Tools = ordered() {
				PrismPipe = PipeRouter {},
				OuterRingMask = EllipseMask {
					Inputs = { Invert = Input { Value = 1 }, Width = Input { Value = 0.62 }, Height = Input { Value = 0.62 }, SoftEdge = Input { Value = 0.25 } },
				},
				ScaleRed = Transform {
					Inputs = { Input = Input { SourceOp = "PrismPipe", Source = "Output" }, Size = Input { Value = 1.012 } },
				},
				ScaleBlue = Transform {
					Inputs = { Input = Input { SourceOp = "PrismPipe", Source = "Output" }, Size = Input { Value = 0.988 } },
				},
				JoinRG = ChannelBooleans {
					Inputs = {
						Background = Input { SourceOp = "PrismPipe", Source = "Output" },
						Foreground = Input { SourceOp = "ScaleRed", Source = "Output" },
						ToRed = Input { Value = 0 },
						ToGreen = Input { Value = 6 },
						ToBlue = Input { Value = 7 },
					},
				},
				JoinRGB = ChannelBooleans {
					Inputs = {
						Background = Input { SourceOp = "JoinRG", Source = "Output" },
						Foreground = Input { SourceOp = "ScaleBlue", Source = "Output" },
						ToRed = Input { Value = 5 },
						ToGreen = Input { Value = 6 },
						ToBlue = Input { Value = 2 },
					},
				},
				PrismMix = Merge {
					Inputs = {
						Background = Input { SourceOp = "PrismPipe", Source = "Output" },
						Foreground = Input { SourceOp = "JoinRGB", Source = "Output" },
						EffectMask = Input { SourceOp = "OuterRingMask", Source = "Mask" },
						Blend = Input { Value = 0.88 },
					},
				},
			},
		},
	},
	ActiveTool = "ChromaticPrismEdgeSplit",
}
""",
    ),
]


def main() -> None:
    NLE_DIR.mkdir(parents=True, exist_ok=True)
    for fname, body in FUSION_MACROS:
        p = NLE_DIR / fname
        p.write_text(body, encoding="utf-8")
        print(f"  OK {fname} ({p.stat().st_size} B)")


if __name__ == "__main__":
    main()

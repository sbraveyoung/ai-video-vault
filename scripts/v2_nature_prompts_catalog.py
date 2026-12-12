#!/usr/bin/env python3
"""Catalog of 60 strictly non-human, text-free universal nature, scenery, architecture & texture prompts (Waves 1-6)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
NATURE_DIR = ROOT / "01_images_图片素材" / "nature_scenery_自然风光与通用空镜"
ARTIFACT_DIR = Path("/Users/sbraveyoung/.gemini/antigravity-cli/brain/3bd30486-a67a-4e2d-9226-05d299113bfc")

# Tuple format: (code_key, target_filename, aspect_str, target_wh, title_zh, tags, usage_zh, prompt_en)
CATALOG: list[tuple[str, str, str, tuple[int, int], str, list[str], str, str]] = [
    # ==================== WAVE 1 (10 Iconic Natural Wonders) ====================
    (
        "nat_01", "nat_01_日照金山云海翻涌_9x16.png", "9:16", (1080, 1920),
        "日照金山云海翻涌（9:16）", ["自然风光", "雪山日出", "通用空镜"],
        "适合励志大片、文旅航拍、史诗开场或推镜过渡底图",
        "Majestic snow-capped Himalayan alpine peaks glowing bright golden-orange under first sunrise light (Alpenglow), rising above an endless rolling sea of white clouds in deep indigo dawn sky, dramatic volumetric light rays, shot on medium format cinema camera, ultra-detailed, vertical 9:16 composition, strictly no people, no humans, no faces, no text, no watermark."
    ),
    (
        "nat_02", "nat_02_迷雾森林丁达尔晨光_9x16.png", "9:16", (1080, 1920),
        "迷雾森林丁达尔晨光（9:16）", ["自然风光", "森林晨雾", "丁达尔效应"],
        "适合治愈系短视频、悬疑前奏、生态与古风过渡空镜",
        "Ancient misty primeval evergreen pine forest at dawn, luminous golden Tyndall sunbeams piercing diagonally through swirling silver forest mist onto lush emerald moss and ferns, tranquil cinematic atmosphere, deep forest shadows and warm rim light, vertical 9:16 composition, strictly no people, no humans, no animals, no text, no watermark."
    ),
    (
        "nat_03", "nat_03_蔚蓝海岸悬崖白浪俯拍_9x16.png", "9:16", (1080, 1920),
        "蔚蓝海岸悬崖白浪俯拍（9:16）", ["航拍视角", "海浪悬崖", "情绪转场"],
        "适合海边旅拍、情绪释放空镜、搭配海浪底噪直接出片",
        "Dramatic high-angle aerial drone photograph of dark volcanic sea cliffs meeting deep turquoise ocean water, crisp foaming white waves crashing rhythmically against rugged basalt rocks, rich natural sunlight sparkling on clear coastal water, vertical 9:16 composition, strictly no people, no boats, no text, no watermark."
    ),
    (
        "nat_04", "nat_04_深山飞瀑碧潭青苔_9x16.png", "9:16", (1080, 1920),
        "深山飞瀑碧潭青苔（9:16）", ["自然风光", "山涧瀑布", "古风仙侠"],
        "适合古风仙侠空镜、治愈流水氛围、搭配溪流底噪",
        "Towering multi-tier silky mountain waterfall plunging into a crystal-clear emerald jade pool surrounded by wet mossy dark boulders and lush hanging ferns, soft rising mist spray catching warm afternoon sunlight, high-end nature cinema still, vertical 9:16 composition, strictly no people, no humans, no text, no watermark."
    ),
    (
        "nat_05", "nat_05_大漠孤烟金色沙丘落日_9x16.png", "9:16", (1080, 1920),
        "大漠孤烟金色沙丘落日（9:16）", ["自然风光", "大漠落日", "电影级构图"],
        "适合大漠史诗、商业孤勇叙事、落日流金调色底图",
        "Sweeping endless golden desert sand dunes curving gracefully into the distance at sunset, sharp S-curve wind-sculpted ripples catching warm amber low-angle sunlight against deep burnt-orange shadow slopes, glowing apricot horizon sky, cinematic wide lens, vertical 9:16 composition, strictly no people, no footprints, no text, no watermark."
    ),
    (
        "nat_06", "nat_06_极光雪原银河夜空_9x16.png", "9:16", (1080, 1920),
        "极光雪原银河夜空（9:16）", ["星空极光", "雪原冰湖", "治愈夜景"],
        "适合星空延时感画面、科技/哲学/情感类视频高级夜空底图",
        "Vivid emerald green and violet aurora borealis ribbons dancing across a crystal-clear starry Milky Way night sky, reflected cleanly on an untouched icy alpine lake framed by snow-covered mountain peaks, sharp astrophotography clarity, vertical 9:16 composition, strictly no people, no tents, no text, no watermark."
    ),
    (
        "nat_07", "nat_07_江南烟雨石桥水巷空镜_16x9.png", "16:9", (1920, 1080),
        "江南烟雨石桥水巷空镜（16:9）", ["国风建筑", "江南烟雨", "视频号横屏"],
        "适合人文中视频、古风叙事、历史/文学解说横屏空镜",
        "Tranquil classical Jiangnan ancient water town in gentle misty rain, weathered stone arch bridge spanning a calm jade-green canal lined with white-washed walls, dark grey tiled roofs and weeping willow branches, fine rain ripples on water surface, soft overcast poetic lighting, horizontal 16:9 widescreen cinema still, strictly no people, no lanterns with characters, no text, no watermark."
    ),
    (
        "nat_08", "nat_08_秋日层林尽染红叶山谷_16x9.png", "16:9", (1920, 1080),
        "秋日层林尽染红叶山谷（16:9）", ["四季风光", "秋日红叶", "视频号横屏"],
        "适合季节切换、情感治愈与旅行纪录片横屏空镜",
        "Breathtaking autumn mountain valley ablaze with fiery crimson maple trees and brilliant golden ginkgo foliage lining a winding crystal creek over smooth stones, soft morning mist lingering between distant layered hills, crisp warm sunlight, horizontal 16:9 cinema still, strictly no people, no buildings, no text, no watermark."
    ),
    (
        "nat_09", "nat_09_高原镜面盐湖晚霞倒影_16x9.png", "16:9", (1920, 1080),
        "高原镜面盐湖晚霞倒影（16:9）", ["天空之镜", "晚霞倒影", "视频号横屏"],
        "适合唯美大结局、情感抒情、高级视觉开篇空镜",
        "Vast high-altitude mirror-like salt flat covered in a thin glassy sheet of water, reflecting dramatic fiery magenta, coral orange and deep twilight-blue sunset clouds symmetrically like a sky mirror, distant minimalist mountain silhouette on horizon, horizontal 16:9 widescreen photograph, strictly no people, no vehicles, no text, no watermark."
    ),
    (
        "nat_10", "nat_10_樱花纷飞古道春光空镜_9x16.png", "9:16", (1080, 1920),
        "樱花纷飞古道春光空镜（9:16）", ["春季唯美", "樱花古道", "通用空镜"],
        "适合春日氛围、唯美转场、搭配樱花飘落动画叠层",
        "Romantic spring cherry blossom avenue forming a lush canopy of delicate pale pink blossoms over an empty mossy stone walkway, soft pink petals scattered across the stones and drifting gently in warm golden afternoon sunlight, dreamy shallow depth of field, vertical 9:16 photograph, strictly no people, no humans, no text, no watermark."
    ),

    # ==================== WAVE 2 (10 Weather, Empty Interior & Atmospheric B-Roll) ====================
    (
        "nat_11", "nat_11_雷暴乌云闪电旷野天际_9x16.png", "9:16", (1080, 1920),
        "雷暴乌云闪电旷野天际（9:16）", ["极端天气", "雷电悬疑", "冲突转场"],
        "适合剧情突变、高能反转前兆、搭配闪电动画与闷雷底噪",
        "Dramatic towering dark storm supercell clouds rolling across a vast windswept prairie horizon at dusk, a sharp branching silver-violet lightning bolt illuminating the ominous sky and distant clouds, moody high-contrast cinematic storm photography, vertical 9:16 framing, strictly no people, no buildings, no text, no watermark."
    ),
    (
        "nat_12", "nat_12_海底珊瑚阳光折射空镜_16x9.png", "16:9", (1920, 1080),
        "海底珊瑚阳光折射空镜（16:9）", ["深海奇观", "科普纪录片", "视频号横屏"],
        "适合自然科普、深海隐喻、冥想治愈类横屏背景",
        "Crystal-clear tropical underwater seascape looking upward toward shimmering turquoise ocean surface, luminous golden sun rays dancing down through deep azure water over vibrant natural coral reef formations and white sandy seabed, serene National Geographic photography, horizontal 16:9 widescreen, strictly no people, no divers, no text, no watermark."
    ),
    (
        "nat_13", "nat_13_雨夜车窗霓虹散景微距_9x16.png", "9:16", (1080, 1920),
        "雨夜车窗霓虹散景微距（9:16）", ["都市情绪", "雨夜微距", "字幕底图"],
        "适合都市情感、深夜感悟、独白金句极佳虚化底图",
        "Artistic cinematic close-up photograph of glistening raindrops and water trails clinging to a dark glass window at night, with lush softly blurred warm amber, crimson and cyan urban city bokeh lights glowing out of focus behind the wet glass, moody rainy night atmosphere, vertical 9:16 framing, strictly no people, no reflections of people, no text, no watermark."
    ),
    (
        "nat_14", "nat_14_古风朱红宫墙飞雪空镜_9x16.png", "9:16", (1080, 1920),
        "古风朱红宫墙飞雪空镜（9:16）", ["古风空镜", "红墙白雪", "短剧转场"],
        "适合古装权谋、宿命感冬季空镜，搭配飘雪特效叠层",
        "Poetic winter scene of classical Chinese imperial vermilion red courtyard wall topped with snow-dusted golden glazed roof tiles and curved eaves, delicate white snowflakes drifting through cold misty air against bare dark plum branches with subtle red buds, high-end period drama cinematography, vertical 9:16 framing, strictly no people, no text, no plaques with characters, no watermark."
    ),
    (
        "nat_15", "nat_15_翡翠竹海石阶迷雾空镜_9x16.png", "9:16", (1080, 1920),
        "翡翠竹海石阶迷雾空镜（9:16）", ["自然风光", "竹林石阶", "武侠禅意"],
        "适合武侠/禅意/国学内容过渡空镜",
        "Winding ancient mossy stone staircase disappearing gracefully upward into a towering dense emerald green bamboo forest shrouded in soft cool morning mist, filtered jade sunlight glowing through slender bamboo leaves, tranquil atmospheric depth, vertical 9:16 framing, strictly no people, no humans, no text, no watermark."
    ),
    (
        "nat_16", "nat_16_冰川蓝洞晶莹冰壁奇观_9x16.png", "9:16", (1080, 1920),
        "冰川蓝洞晶莹冰壁奇观（9:16）", ["极地奇观", "冰川蓝洞", "科技冷调"],
        "适合冷静理性观点、科普奇观、冷色系高级感背景",
        "Breathtaking natural interior of an ancient sapphire-blue glacier ice cave, sculpted translucent crystal ice walls glowing with deep cyan and cobalt refracted skylight, smooth rippled glacial textures and frozen floor reflections, crisp documentary photography, vertical 9:16 framing, strictly no people, no explorers, no text, no watermark."
    ),
    (
        "nat_17", "nat_17_侘寂禅意茶室竹影空镜_16x9.png", "16:9", (1920, 1080),
        "侘寂禅意茶室竹影空镜（16:9）", ["禅意美学", "侘寂室内", "视频号横屏"],
        "适合传统文化、茶道美学、深度思考类视频号背景",
        "Serene minimalist wabi-sabi wooden tearoom interior, weathered natural oak low tea table holding an artisanal dark stoneware teapot with wisps of delicate steam rising, warm afternoon sunlight casting crisp bamboo leaf shadows across a textured beige lime-plaster wall, calm editorial lighting, horizontal 16:9 widescreen, strictly no people, no text, no calligraphy scrolls, no watermark."
    ),
    (
        "nat_18", "nat_18_阳光白纱落地窗客厅空镜_16x9.png", "16:9", (1920, 1080),
        "阳光白纱落地窗客厅空镜（16:9）", ["居家生活", "治愈阳光", "视频号横屏"],
        "适合家居好物、生活方式、治愈情感类通用室内空镜",
        "Sun-drenched modern minimalist living room interior with tall floor-to-ceiling windows, translucent white linen sheer curtains billowing softly in warm golden afternoon light, clean warm oak floor with diagonal window sunlight patterns, neutral cream sofa and olive tree in ceramic pot, airy architectural digest style, horizontal 16:9 widescreen, strictly no people, no text, no watermark."
    ),
    (
        "nat_19", "nat_19_深夜跨海大桥车流光轨航拍_16x9.png", "16:9", (1920, 1080),
        "深夜跨海大桥车流光轨航拍（16:9）", ["城市夜景", "车流光轨", "商业财经"],
        "适合财经商业分析、城市发展、科技叙事大气开场",
        "Stunning high-angle aerial long-exposure night photograph of a grand illuminated modern cable-stayed suspension bridge spanning across a dark calm ocean bay toward a glittering metropolitan skyline, sleek flowing golden and crimson light trails along the highway deck, deep cobalt night sky, horizontal 16:9 widescreen, strictly no people, no text, no logos, no watermark."
    ),
    (
        "nat_20", "nat_20_静谧荷塘月色萤火空镜_9x16.png", "9:16", (1080, 1920),
        "静谧荷塘月色萤火空镜（9:16）", ["夏夜诗意", "荷塘月色", "国风治愈"],
        "适合夏夜抒情、助眠治愈、古风夜景空镜",
        "Enchanting moonlit summer lotus pond at night, blooming soft pink lotus flowers resting among dewy deep-green lily pads on dark glassy water reflecting silver moonlight, delicate warm golden fireflies glowing softly above the water mist, dreamy cinematic nocturnal photography, vertical 9:16 framing, strictly no people, no text, no watermark."
    ),

    # ==================== WAVE 3 (10 Seasons, Iconic Landscapes & Aerial Vistas) ====================
    (
        "nat_21", "nat_21_桂林漓江喀斯特烟雨峰林_9x16.png", "9:16", (1080, 1920),
        "桂林漓江喀斯特烟雨峰林（9:16）", ["中国山水", "水墨意境", "自然风光"],
        "适合国风大片、水墨转场、文旅诗词类视频背景",
        "Iconic misty Guilin karst limestone mountain peaks rising dramatically in layered ink-wash silhouettes along a calm glassy emerald river at dawn, drifting low white clouds wrapping around steep green cliffs, poetic Chinese landscape photography, vertical 9:16 framing, strictly no people, no boats, no text, no watermark."
    ),
    (
        "nat_22", "nat_22_盛夏向日葵花海蓝天白云_9x16.png", "9:16", (1080, 1920),
        "盛夏向日葵花海蓝天白云（9:16）", ["夏日治愈", "阳光花海", "情绪明快"],
        "适合青春励志、积极正能量、夏日好物开场空镜",
        "Vibrant endless field of blooming golden sunflowers stretching toward rolling green hills under a vivid azure summer sky filled with crisp billowing white cumulus clouds, bright warm natural sunlight, joyful cinematic landscape photograph, vertical 9:16 framing, strictly no people, no text, no watermark."
    ),
    (
        "nat_23", "nat_23_火山熔岩暗夜裂纹地貌_16x9.png", "16:9", (1920, 1080),
        "火山熔岩暗夜裂纹地貌（16:9）", ["奇观地貌", "暗黑能量", "高燃转场"],
        "适合高燃剪辑、冲突隐喻、搭配火星余烬动画叠加",
        "Dramatic aerial close-up of glowing incandescent orange-red molten lava rivers cracking through cooled jet-black basalt volcanic crust at twilight, wisps of glowing heat haze and embers rising into dark sky, intense cinematic earth texture, horizontal 16:9 widescreen, strictly no people, no text, no watermark."
    ),
    (
        "nat_24", "nat_24_云端群山日出俯瞰空镜_16x9.png", "16:9", (1920, 1080),
        "云端群山日出俯瞰空镜（16:9）", ["航拍视角", "日出云海", "视频号横屏"],
        "适合宏大格局开场、企业宣传、年度复盘横屏底片",
        "Breathtaking high-altitude panoramic drone view above an endless ocean of sunlit golden morning clouds with dark jagged mountain ridges emerging like islands into warm sunrise glow, radiant golden horizon gradient, IMAX documentary style, horizontal 16:9 widescreen, strictly no people, no planes, no text, no watermark."
    ),
    (
        "nat_25", "nat_25_紫色薰衣草花田夕阳微风_9x16.png", "9:16", (1080, 1920),
        "紫色薰衣草花田夕阳微风（9:16）", ["浪漫花海", "夕阳暖调", "治愈风光"],
        "适合浪漫情感、美妆香氛、轻松旅拍竖屏背景",
        "Endless symmetrical rows of fragrant vibrant purple lavender blooming across gentle rolling countryside hills under a warm golden-pink sunset sky, soft backlit sun rays skimming over the purple blossoms, dreamy cinematic color palette, vertical 9:16 framing, strictly no people, no text, no watermark."
    ),
    (
        "nat_26", "nat_26_川西雪山草甸溪流晴空_16x9.png", "16:9", (1920, 1080),
        "川西雪山草甸溪流晴空（16:9）", ["高原风光", "雪山溪流", "纪录片质感"],
        "适合自驾户外、治愈风景、清澈蓝天调色测试底图",
        "Pristine alpine highland meadow blanketed in wild green grass and scattered tiny yellow wildflowers, a clear winding silver stream flowing toward towering jagged snow-capped peaks under a deep crisp blue sky with wispy white clouds, Western Sichuan plateau scenery, horizontal 16:9 photograph, strictly no people, no tents, no animals, no text, no watermark."
    ),
    (
        "nat_27", "nat_27_金色白桦林秋日落叶大道_9x16.png", "9:16", (1080, 1920),
        "金色白桦林秋日落叶大道（9:16）", ["秋日森系", "白桦林", "情绪空镜"],
        "适合回忆叙述、情感电台、季节转场竖屏空镜",
        "Peaceful autumn silver birch forest with tall slender white bark trees glowing with luminous yellow-gold foliage, an empty quiet woodland path thickly carpeted in crisp fallen golden leaves, warm slanted late-afternoon sunlight, shallow depth of field, vertical 9:16 framing, strictly no people, no text, no watermark."
    ),
    (
        "nat_28", "nat_28_梯田云雾日出航拍镜面_16x9.png", "16:9", (1920, 1080),
        "梯田云雾日出航拍镜面（16:9）", ["中国风光", "梯田航拍", "人文地理"],
        "适合三农文旅、人文历史、东方美学横屏空镜",
        "Spectacular aerial sunrise view over layered curved highland rice terraces flooded with water, reflecting warm peach, gold and lavender dawn sky colors like stained glass mosaics while wisps of white valley mist float across the hillsides, Yuanyang terrace aesthetic, horizontal 16:9 widescreen, strictly no people, no text, no watermark."
    ),
    (
        "nat_29", "nat_29_星空沙漠银河拱桥夜空_16x9.png", "16:9", (1920, 1080),
        "星空沙漠银河拱桥夜空（16:9）", ["天文星空", "银河拱桥", "科技哲思"],
        "适合宇宙科普、深度思考、睡前故事与片尾致谢背景",
        "Magnificent ultra-wide astrophotography panorama of the glowing luminous Milky Way galactic arch curving completely across a crystal-clear jet-black desert night sky over dark sculpted sandstone canyon formations, countless sharp stars and subtle warm amber nebula core, horizontal 16:9 widescreen, strictly no people, no lights, no text, no watermark."
    ),
    (
        "nat_30", "nat_30_热带棕榈海滩琥珀夕阳_9x16.png", "9:16", (1080, 1920),
        "热带棕榈海滩琥珀夕阳（9:16）", ["海岛度假", "热带落日", "情绪氛围"],
        "适合假期放松、生活分享、音乐电台竖屏背景",
        "Idyllic empty tropical sandy beach at golden sunset, graceful dark silhouettes of leaning palm fronds framing a glowing amber sun dipping toward a calm rippling turquoise sea with liquid gold reflections along the wet shoreline, warm cinematic travel photography, vertical 9:16 framing, strictly no people, no chairs, no text, no watermark."
    ),

    # ==================== WAVE 4 (10 Universal Empty Architectural Sets & Abstract Macro Backdrops) ====================
    (
        "nat_31", "nat_31_豪门挑高水晶灯宴会厅空镜_9x16.png", "9:16", (1080, 1920),
        "豪门挑高水晶灯宴会厅空镜（9:16）", ["通用空镜", "奢华宴会厅", "短剧场景"],
        "无人空镜，适合任意豪门/晚宴/盛典短剧开场定场镜头",
        "Opulent double-height luxury grand marble ballroom interior, soaring vaulted ceilings with glittering cascading crystal chandeliers, polished cream marble floor reflecting warm golden sconces and tall arched draped windows, prestigious architectural photography, vertical 9:16 framing, completely empty hall with strictly no people, no text, no watermark."
    ),
    (
        "nat_32", "nat_32_古风藏书阁木架烛光空镜_9x16.png", "9:16", (1080, 1920),
        "古风藏书阁木架烛光空镜（9:16）", ["古风场景", "藏书阁", "悬疑历史"],
        "无人空镜，适合历史揭秘、古装探案、国学解读背景",
        "Atmospheric ancient Chinese wooden imperial library pavilion interior, towering dark carved rosewood shelves lined with neatly stacked blank cloth-bound scrolls and ancient thread-bound volumes, warm flickering candlelight casting deep dramatic shadows and floating dust motes, vertical 9:16 framing, strictly no people, no legible characters, no text, no watermark."
    ),
    (
        "nat_33", "nat_33_赛博纯白未来实验室走廊_16x9.png", "16:9", (1920, 1080),
        "赛博纯白未来实验室走廊（16:9）", ["AI科技", "未来走廊", "视频号横屏"],
        "无人空镜，适合人工智能科普、前沿科技评测横屏背景",
        "Sleek futuristic minimalist sci-fi laboratory corridor in gleaming matte white panels and brushed aluminum, symmetrical perspective lined with crisp recessed cool-cyan linear LED light strips reflecting cleanly off a glossy pale floor, clean high-tech architectural cinema still, horizontal 16:9 widescreen, strictly no people, no screens with text, no letters, no watermark."
    ),
    (
        "nat_34", "nat_34_雪夜复古木屋壁炉暖火空镜_16x9.png", "16:9", (1920, 1080),
        "雪夜复古木屋壁炉暖火空镜（16:9）", ["冬日治愈", "壁炉暖火", "助眠背景"],
        "搭配壁炉柴火底噪，适合深夜谈心、读书音频视觉背景",
        "Cozy rustic timber cabin interior at snowy winter night, crackling warm orange flames glowing inside a stone hearth fireplace, soft knit throw blanket on an armchair beside a frosted wooden window showing falling blue-tinted snow outside, rich warm-vs-cool cinema lighting, horizontal 16:9 widescreen, strictly no people, no text, no watermark."
    ),
    (
        "nat_35", "nat_35_极简光影美术馆白墙展厅_16x9.png", "16:9", (1920, 1080),
        "极简光影美术馆白墙展厅（16:9）", ["高级极简", "建筑光影", "品牌视觉"],
        "干净留白构图，极适合叠加产品图、金句大字或数据图表",
        "Minimalist contemporary concrete and white plaster art gallery interior, dramatic geometric afternoon sunlight beams slicing cleanly through high skylights onto smooth architectural walls and polished pale terrazzo floor, serene museum emptiness ideal for typography overlay, horizontal 16:9 widescreen, strictly no people, no paintings, no text, no watermark."
    ),
    (
        "nat_36", "nat_36_微距液态流金丝绸质感背景_9x16.png", "9:16", (1080, 1920),
        "微距液态流金丝绸质感背景（9:16）", ["抽象背景", "奢华流金", "片头底图"],
        "适合高端品牌片头、年度榜单、重磅通知字幕底图",
        "Abstract macro studio photograph of flowing liquid champagne-gold and dark obsidian satin silk fabric waves, lustrous metallic specular highlights gliding smoothly across graceful curved folds, rich dark luxury studio lighting, vertical 9:16 background texture, strictly no people, no text, no watermark."
    ),
    (
        "nat_37", "nat_37_微距黑金大理石高级纹理_16x9.png", "16:9", (1920, 1080),
        "微距黑金大理石高级纹理（16:9）", ["抽象纹理", "黑金大理石", "商业PPT/片头"],
        "适合商业财经片头、产品规格卡片、高端黑金视觉底板",
        "Top-down macro fine texture photograph of luxury Nero Portoro deep obsidian black marble stone traversed by delicate organic shimmering gold and warm amber mineral veins, subtle satin sheen under soft directional lighting, horizontal 16:9 seamless background plate, strictly no text, no watermark."
    ),
    (
        "nat_38", "nat_38_微距碧波水面阳光焦散纹理_16x9.png", "16:9", (1920, 1080),
        "微距碧波水面阳光焦散纹理（16:9）", ["自然纹理", "夏日水波", "清凉底图"],
        "适合夏日清凉主题、护肤水润感展示与清新标题背景",
        "Crisp top-down photograph of crystal-clear shallow turquoise pool water surface rippling gently in bright summer sunlight, dancing luminous golden-white caustic light networks projected onto clean pale sand below, refreshing translucent aesthetic, horizontal 16:9 widescreen, strictly no people, no text, no watermark."
    ),
    (
        "nat_39", "nat_39_微距清晨翠叶晶莹露珠_9x16.png", "9:16", (1080, 1920),
        "微距清晨翠叶晶莹露珠（9:16）", ["自然微距", "生机露珠", "养生护肤"],
        "适合清晨问候、健康养生、天然护肤与环保科普空镜",
        "Ultra-sharp macro nature photograph of pristine crystal-clear morning dew drops glistening like diamonds along the veins of a vibrant deep-emerald tropical leaf, soft dreamy golden sunrise bokeh in dark green background, fresh atmospheric beauty, vertical 9:16 framing, strictly no people, no insects, no text, no watermark."
    ),
    (
        "nat_40", "nat_40_深邃星空紫蓝星云抽象背景_9x16.png", "9:16", (1080, 1920),
        "深邃星空紫蓝星云抽象背景（9:16）", ["宇宙星云", "AI科幻底图", "通用背景"],
        "适合 AI 科技、星座心理、哲学思辨与知识卡片竖屏背景",
        "Breathtaking deep-space cosmic nebula photography, swirling luminous teal, royal violet and warm stardust gold interstellar gas clouds illuminated by pinpoint distant stars against velvety deep space black, majestic James Webb telescope aesthetic, vertical 9:16 background, strictly no planets with text, no people, no text, no watermark."
    ),

    # ==================== WAVE 5 (10 More Natural Landscapes & Moody Atmospheric Backdrops) ====================
    (
        "nat_41", "nat_41_挪威峡湾青蓝静水倒影_16x9.png", "16:9", (1920, 1080),
        "挪威峡湾青蓝静水倒影（16:9）", ["北欧风光", "峡湾倒影", "纪录片空镜"],
        "适合大气开场、极简北欧风与高质感旅行纪录片",
        "Majestic Nordic fjord at quiet blue-hour dawn, sheer dark granite cliffs streaked with thin waterfalls plunging into mirror-still slate-blue water, low wispy silver fog gliding along the cliff faces, serene cold cinematic tones, horizontal 16:9 widescreen, strictly no people, no boats, no houses, no text, no watermark."
    ),
    (
        "nat_42", "nat_42_苍翠高山茶园云雾梯垄_16x9.png", "16:9", (1920, 1080),
        "苍翠高山茶园云雾梯垄（16:9）", ["东方自然", "高山茶园", "治愈清新"],
        "适合茶饮好物、乡村美学、东方生活美学视频号空镜",
        "Sweeping aerial photograph of lush terraced emerald-green highland tea plantation curves winding across misty hills at sunrise, warm golden morning light skimming fresh tea leaves while soft clouds drift in the valley below, peaceful East Asian pastoral beauty, horizontal 16:9 widescreen, strictly no people, no text, no watermark."
    ),
    (
        "nat_43", "nat_43_冰岛黑沙滩白浪玄武岩_9x16.png", "9:16", (1080, 1920),
        "冰岛黑沙滩白浪玄武岩（9:16）", ["高级冷调", "黑沙滩", "极简情绪"],
        "适合冷峻情绪、先锋设计、高级极简审美竖屏背景",
        "Moody Icelandic volcanic black sand beach under dramatic overcast mist, striking hexagonal dark basalt rock columns beside lacy foaming white North Atlantic surf washing across wet jet-black sand, ultra-clean minimalist monochrome-accented cinematography, vertical 9:16 framing, strictly no people, no text, no watermark."
    ),
    (
        "nat_44", "nat_44_敦煌雅丹地貌月夜星河_9x16.png", "9:16", (1080, 1920),
        "敦煌雅丹地貌月夜星河（9:16）", ["大西北奇观", "星夜戈壁", "史诗氛围"],
        "适合丝路历史、奇幻探险、大气磅礴竖屏背景",
        "Surreal wind-carved Yardang desert rock formations in Northwest China standing solemnly beneath a brilliant starry midnight sky with soft silver moonlight illuminating ochre sandstone ridges, epic silent wilderness atmosphere, vertical 9:16 framing, strictly no people, no text, no watermark."
    ),
    (
        "nat_45", "nat_45_深红枫叶近景雨滴禅意庭院_9x16.png", "9:16", (1080, 1920),
        "深红枫叶近景雨滴禅意庭院（9:16）", ["秋日微距", "红叶雨滴", "古风空镜"],
        "适合古风情绪、秋日物语、诗词配乐空镜",
        "Artistic shallow-depth-of-field photograph of vibrant crimson Japanese maple leaves glistening with fresh rain droplets in the foreground, softly blurred ancient dark wooden temple eaves and misty stone garden in the background, poetic autumnal lighting, vertical 9:16 framing, strictly no people, no text, no watermark."
    ),
    (
        "nat_46", "nat_46_清晨麦浪金色田野逆光_16x9.png", "16:9", (1920, 1080),
        "清晨麦浪金色田野逆光（16:9）", ["治愈田园", "逆光麦浪", "温暖情绪"],
        "适合温暖治愈故事、成长回忆、品牌温情片尾空镜",
        "Golden sunlit wheat field gently swaying in warm morning breeze, radiant low-angle golden hour backlighting illuminating silky awns with dreamy lens flare warmth and soft pastel morning haze on the horizon, nostalgic filmic tone, horizontal 16:9 widescreen, strictly no people, no text, no watermark."
    ),
    (
        "nat_47", "nat_47_神秘钟乳石地下溶洞荧光蓝潭_9x16.png", "9:16", (1080, 1920),
        "神秘钟乳石地下溶洞荧光蓝潭（9:16）", ["秘境奇观", "仙侠溶洞", "奇幻场景"],
        "适合仙侠秘境、探险科普、奇幻短剧定场空镜",
        "Mysterious subterranean limestone cave cavern with dramatic sculpted stalactites hanging over a serene glowing turquoise underground pool, natural skylight shaft pouring softly down from a hidden ceiling opening into cool blue cave mist, cinematic fantasy-documentary look, vertical 9:16 framing, strictly no people, no artificial colored floodlights, no text, no watermark."
    ),
    (
        "nat_48", "nat_48_现代摩天楼玻璃幕墙晚霞倒影_9x16.png", "9:16", (1080, 1920),
        "现代摩天楼玻璃幕墙晚霞倒影（9:16）", ["都市商业", "几何建筑", "金融职场"],
        "适合职场干货、商业案例、都市节奏快切空镜",
        "Dramatic low-angle architectural photograph looking up at sleek modern steel-and-glass skyscrapers reflecting fiery crimson and amber sunset clouds across crisp geometric facade grids, dynamic leading lines into twilight sky, high-end commercial cinema style, vertical 9:16 framing, strictly no people, no brand logos, no text, no watermark."
    ),
    (
        "nat_49", "nat_49_水墨青绿抽象流动渐变背景_16x9.png", "16:9", (1920, 1080),
        "水墨青绿抽象流动渐变背景（16:9）", ["国风底图", "千里江山色调", "标题底板"],
        "无干扰留白艺术底图，适合国风标题、目录页与诗词金句",
        "Elegant fine-art abstract background inspired by Song Dynasty blue-green ink wash painting, translucent mineral malachite green, azurite blue and subtle gold-leaf powder clouds swirling softly across textured cream Xuan rice paper, serene ample breathing room for titles, horizontal 16:9 background plate, strictly no calligraphy, no seals, no text, no watermark."
    ),
    (
        "nat_50", "nat_50_深邃极简暗青科技磨砂波浪底图_16x9.png", "16:9", (1920, 1080),
        "深邃极简暗青科技磨砂波浪底图（16:9）", ["科技底图", "数据大屏背景", "视频号横屏"],
        "适合 AI 教程、PPT 转视频、财经图表与科技口播通用背景",
        "Sleek modern dark obsidian and deep midnight-teal abstract 3D frosted glass wave backdrop, subtle luminous cyan and soft violet edge highlights curving gracefully across smooth matte minimalist layers, clean corporate tech keynote background, horizontal 16:9 widescreen, strictly no text, no icons, no watermark."
    ),

    # ==================== WAVE 6 (10 Reserve Universal Scenery & Studio Plates) ====================
    (
        "nat_51", "nat_51_雪松雾凇林海清晨蓝调_9x16.png", "9:16", (1080, 1920),
        "雪松雾凇林海清晨蓝调（9:16）", ["冬日奇观", "雾凇雪林", "治愈风景"],
        "适合冬季主题、冷静情绪与新年氛围竖屏空镜",
        "Ethereal winter wonderland of tall pine trees heavily frosted with sparkling white rime frost and fresh snow under a soft pastel pink-and-blue dawn sky, untouched powdery snow drifts in crisp morning silence, serene Nordic/Northeast winter cinematography, vertical 9:16 framing, strictly no people, no footprints, no text, no watermark."
    ),
    (
        "nat_52", "nat_52_黄昏雨后湿地倒影金云_16x9.png", "16:9", (1920, 1080),
        "黄昏雨后湿地倒影金云（16:9）", ["生态风光", "湿地晚霞", "视频号横屏"],
        "适合环保自然、抒情散文与片尾收束横屏空镜",
        "Tranquil marshland wetland after summer rain at sunset, calm winding water channels nestled between lush green reed beds reflecting glowing golden and lavender cumulus clouds, peaceful atmospheric distance haze, horizontal 16:9 landscape photograph, strictly no people, no text, no watermark."
    ),
    (
        "nat_53", "nat_53_蜿蜒盘山公路航拍秋色_9x16.png", "9:16", (1080, 1920),
        "蜿蜒盘山公路航拍秋色（9:16）", ["航拍视角", "盘山公路", "旅拍转场"],
        "适合自驾旅行、人生路径隐喻与律动卡点空镜",
        "Stunning top-down vertical drone photograph of an empty sinuous dark asphalt mountain highway winding in dramatic hairpin curves through a dense mosaic of autumn orange, gold and evergreen forest canopy, crisp geometric contrast, vertical 9:16 framing, strictly no cars, no people, no road markings with text, no watermark."
    ),
    (
        "nat_54", "nat_54_古寺青石台阶银杏满地_9x16.png", "9:16", (1080, 1920),
        "古寺青石台阶银杏满地（9:16）", ["国风秋景", "银杏古阶", "禅意治愈"],
        "适合秋日国风、文化随笔与情感回忆空镜",
        "Poetic quiet autumn courtyard of an ancient East Asian sanctuary, weathered grey stone steps blanketed in vivid bright yellow fan-shaped ginkgo leaves beneath towering ancient golden ginkgo trees, warm afternoon dappled sunlight, vertical 9:16 framing, strictly no people, no signage, no text, no watermark."
    ),
    (
        "nat_55", "nat_55_红岩大峡谷晨光立体层理_16x9.png", "16:9", (1920, 1080),
        "红岩大峡谷晨光立体层理（16:9）", ["地质奇观", "红岩峡谷", "大气横屏"],
        "适合地理科普、户外探险与硬朗商业视觉底片",
        "Grand sweeping red sandstone canyon vistas illuminated by dramatic warm sunrise light revealing rich terracotta, ochre and deep violet layered rock strata curving along a distant canyon gorge, crisp National Geographic clarity, horizontal 16:9 widescreen, strictly no people, no text, no watermark."
    ),
    (
        "nat_56", "nat_56_柔和奶油杏色石膏极简弧墙_9x16.png", "9:16", (1080, 1920),
        "柔和奶油杏色石膏极简弧墙（9:16）", ["极简底图", "奶油风背景", "带货/文案卡"],
        "适合小红书/抖音好物卡片、文案排版、产品抠图合成背景",
        "Minimalist studio architectural background featuring smooth curved warm cream-apricot matte plaster arches bathed in soft warm morning sunlight with gentle organic botanical leaf shadow across the lower corner, calm clean negative space for product or text overlay, vertical 9:16 framing, strictly no people, no objects, no text, no watermark."
    ),
    (
        "nat_57", "nat_57_碧蓝冰湖松林航拍鸟瞰_16x9.png", "16:9", (1920, 1080),
        "碧蓝冰湖松林航拍鸟瞰（16:9）", ["航拍视角", "碧蓝湖泊", "治愈自然"],
        "适合治愈系航拍、生态环保与视频号清新开场",
        "Crystal-clear glacial turquoise mountain lake surrounded by dark emerald pine forest shoreline photographed from high aerial drone perspective, delicate pale mineral sandbars glowing beneath translucent cyan water, ultra-clean natural palette, horizontal 16:9 widescreen, strictly no people, no docks, no text, no watermark."
    ),
    (
        "nat_58", "nat_58_暗夜暴雨城市高空俯瞰光影_9x16.png", "9:16", (1080, 1920),
        "暗夜暴雨城市高空俯瞰光影（9:16）", ["悬疑都市", "雨夜高空", "短剧空镜"],
        "适合现代悬疑、都市商战短剧转场空镜",
        "Moody high-altitude view overlooking a sprawling modern metropolis in heavy night rain, towers shrouded in low dark rain clouds glowing with muted cyan and warm amber window lights, atmospheric noir thriller mood, vertical 9:16 framing, strictly no people, no readable signs or billboards, no text, no watermark."
    ),
    (
        "nat_59", "nat_59_清晨粉色朝霞云海窗外视角_9x16.png", "9:16", (1080, 1920),
        "清晨粉色朝霞云海窗外视角（9:16）", ["梦幻天空", "粉色朝霞", "治愈情绪"],
        "适合温柔情感、日出希望感、音乐电台竖屏背景",
        "Dreamy serene skyscape of cotton-soft clouds bathed in delicate rose pink, peach gold and pale periwinkle blue dawn light stretching to an endless peaceful horizon, soft ethereal atmospheric glow, vertical 9:16 framing, strictly no people, no airplanes, no text, no watermark."
    ),
    (
        "nat_60", "nat_60_深海蓝金光线水下抽象光幕_16x9.png", "16:9", (1920, 1080),
        "深海蓝金光线水下抽象光幕（16:9）", ["抽象光效", "深海光幕", "视频号片头"],
        "适合深度纪录片、高端科技发布会风格片头背景",
        "Minimalist cinematic underwater open-ocean vista of deep royal sapphire water pierced by graceful shimmering curtains of silver-blue sunlight rays descending into mysterious tranquil depths, subtle sparkling micro-bubbles, clean negative space, horizontal 16:9 widescreen, strictly no fish, no people, no text, no watermark."
    ),
]


def ingest_files(pairs_json: str) -> None:
    """Convert generated artifact JPG/PNG files to exact target PNG sizes in NATURE_DIR."""
    NATURE_DIR.mkdir(parents=True, exist_ok=True)
    pairs: dict[str, str] = json.loads(pairs_json)
    by_code = {row[0]: row for row in CATALOG}
    done = 0
    for code, src_str in pairs.items():
        if code not in by_code:
            raise KeyError(f"Unknown code: {code}")
        _, dst_name, _, size_wh, *_ = by_code[code]
        src = Path(src_str)
        if not src.exists():
            raise FileNotFoundError(f"Missing generated file: {src}")
        img = Image.open(src).convert("RGB")
        fitted = ImageOps.fit(img, size_wh, method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
        dst = NATURE_DIR / dst_name
        fitted.save(dst, format="PNG", optimize=True)
        print(f"[OK] {dst.name}: {img.size} -> {fitted.size} ({dst.stat().st_size // 1024} KB)")
        done += 1
    print(f"[DONE] Ingested {done} nature/scenery PNG(s) into {NATURE_DIR}")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--ingest":
        ingest_files(sys.argv[2])
    else:
        print(f"Catalog ready: {len(CATALOG)} universal non-human prompts.")

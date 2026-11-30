# 15-Category Film Style Encyclopedia (`STYLE.md` System)

Inspired by code-driven film studio libraries, `opus-film-studio` organizes procedural film aesthetics across **15 visual categories**. Select a preset below or author a custom `STYLE.md` inside `~/my-film-styles/<style-slug>/STYLE.md`.

---

## The 15 Signature Film Style Presets

### 1. Painting & Illustration: `watercolor-brush` (水彩手绘叙事)
- **Palette**: Cold-pressed cotton paper `#F6EFE2`, burnt umber `#8C4A27`, sage wash `#4A6B53`, ochre `#D97736`, sepia ink `#2B2623`.
- **Procedural Rendering**: Multi-pass translucent polygon washes (`alpha 0.14–0.28`) with perturbed sinusoidal edges (simulating wet pigment bleed), soft paper grain overlay, dry-brush sepia line accents.
- **Music Mode**: `pentatonic` (`220 Hz` A3), gentle acoustic plucks, `72 BPM`.

### 2. Painting & Illustration: `impasto-oil` (厚涂油画电影)
- **Palette**: Warm linen `#231F1D`, cadmium gold `#EAB308`, ultramarine `#1E3A8A`, Venetian red `#991B1B`, titanium cream `#F5F0E6`.
- **Procedural Rendering**: Directional bristle-stroke capsules aligned along flow fields with top-edge specular ridge highlights.
- **Music Mode**: `lydian` (`196 Hz` G3), rich cello/pad sustain + slow harp arpeggio.

### 3. Print & Printmaking: `ukiyo-woodblock` (浮世绘木版画)
- **Palette**: Washi paper `#F3E8D2`, Prussian bokashi blue `#1B4965`, vermilion `#C84B31`, pine `#3D5A45`, sumi black `#1A1918`.
- **Procedural Rendering**: Crisp `2.5px` sumi outlines, vertical linear bokashi ink gradients, subtle woodgrain horizontal texture striations.
- **Music Mode**: `hirajoshi` / `pentatonic` (`246.94 Hz` B3), crisp koto-like plucks (`decay 0.994`).

### 4. Edit & Documentary: `archival-documentary` (档案纪录片 / Ken Burns)
- **Palette**: Archival sepia `#161412`, warm silver gelatin `#E7E2D8`,highlighter amber `#D97706`, stamp red `#B91C1C`, muted slate `#78716C`.
- **Procedural Rendering**: Slow `1.00x -> 1.07x` Ken Burns pan/zoom framing archival plates, 35mm film grain (`4%`), subtle vignette, typewriter date/location lower-thirds, redaction/highlighter sweeps.
- **Music Mode**: `dorian` (`164.81 Hz` E3), minimalist documentary piano/guitar pulse.

### 5. Sketch & Board: `chalk-blackboard` (学院黑板粉笔推演)
- **Palette**: Slate blackboard `#1B2421`, chalk white `#F4F4F0`, chalk yellow `#FDE047`, chalk coral `#FDA4AF`, chalk cyan `#7DD3FC`.
- **Procedural Rendering**: Stippled dashed stroke textures, dusty smudge halo behind formulas/diagrams, progressive stroke-dashoffset drawing.
- **Music Mode**: `major` (`261.63 Hz` C4), light curious pizzicato plucks.

### 6. Traditional Crafts: `cut-paper-collage` (剪纸定格拼贴)
- **Palette**: Kraft card `#EFE5D5`, cobalt construction `#2563EB`, coral `#F43F5E`, mustard `#EAB308`, forest `#15803D`, charcoal `#1F2937`.
- **Procedural Rendering**: Stepped `12fps` stop-motion quantized frame timing (`Math.floor(t * 12) / 12`), polygonal paper cutouts with `6px` soft drop shadows indicating stacked physical layers.
- **Music Mode**: `pentatonic` (`293.66 Hz` D4), playful acoustic guitar thumb-plucks.

### 7. Graphic & Type: `swiss-kinetic-type` (瑞士国际主义动态海报)
- **Palette**: Stark off-white `#F5F5F0`, carbon `#111111`, international orange `#FF3B1D`, warm gray `#A3A39E`.
- **Procedural Rendering**: Exposed hairline modular grid, oversized grotesque numerals, razor-sharp geometric masks (`easeOutExpo`).
- **Music Mode**: `dorian` (`110 Hz` A2), taut minimalist rhythmic pulse.

### 8. Line Diagrams: `blueprint-patent` (工程蓝图专利拆解)
- **Palette**: Prussian cyanotype `#0C2340`, drafting white `#F8FAFC`, construction cyan `#38BDF8`, dimension amber `#FBBF24`.
- **Procedural Rendering**: `24px` coordinate grid, animated compass arcs, leader callouts, cross-section hatching.
- **Music Mode**: `lydian` (`220 Hz` A3), clean crystalline harmonic plucks.

### 9. Cartoons & Cel: `cel-anime-scenic` (赛璐珞新海诚风空镜)
- **Palette**: Sky cerulean `#1D4ED8`, twilightsakura `#F472B6`, sunlit cloud `#FEF3C7`, deep shadow indigo `#1E1B4B`.
- **Procedural Rendering**: Flat 2-tone cel shading with crisp shadow edge, drifting atmospheric light motes, subtle anamorphic lens flare bloom.
- **Music Mode**: `lydian` (`261.63 Hz` C4), emotional upper-register arpeggios.

### 10. Games & Pixel: `pixel-diorama` (16-Bit 像素微缩剧场)
- **Palette**: Night indigo `#1A1C2C`, warm torch `#FFCD75`, emerald `#38B764`, crimson `#B13E53`, slate `#566C86`.
- **Procedural Rendering**: Low-res offscreen buffer (`320x180`) scaled `6x` with `imageSmoothingEnabled = false` (`nearest-neighbor`), Bayer dithering gradients, parallax tile layers.
- **Music Mode**: `pentatonic` (`261.63 Hz` C4), crisp chiptune/plucked arpeggios.

### 11. Film & Tape: `noir-ink-cinema` (黑色电影高反差墨影)
- **Palette**: Pitch black `#09090B`, stark silver `#F4F4F5`, Venetian blind shadow `#27272A`, single crimson accent `#DC2626`.
- **Procedural Rendering**: Diagonal venetian-blind light shafts, rain streaks, `16:9` or `2.39:1` letterbox bars, heavy silver-halide grain.
- **Music Mode**: `minor` (`146.83 Hz` D3), moody slow low-register strings.

### 12. Screens & Interfaces: `retro-crt-terminal` (复古琥珀/绿磷 CRT 终端)
- **Palette**: Phosphor black `#070B08`, P31 green `#33FF66` (or P3 amber `#FFB000`), dim grid `#12351B`.
- **Procedural Rendering**: Horizontal `2px` scanline mask, barrel curvature vignette, phosphor glow shadowBlur, character-by-character terminal cursor stream.
- **Music Mode**: `dorian` (`130.81 Hz` C3), warm analog synth drone + data ticks.

### 13. Light & Lines: `lidar-point-cloud` (LiDAR 激光点云测绘)
- **Palette**: Void `#05080F`, elevation cyan `#06B6D4`, elevation emerald `#10B981`, elevation amber `#F59E0B`, laser white `#F8FAFC`.
- **Procedural Rendering**: Thousands of projected 3D `(x,y,z)` points colored by height `z`, sweeping scanning plane wave illuminating points in real time, HUD telemetry coordinates.
- **Music Mode**: `ambient` (`110 Hz` A2), deep spatial harmonic resonance.

### 14. Instruments & Evidence: `forensic-evidence-board` (调查取证线索板)
- **Palette**: Cork/slate `#1C1917`, Polaroid border `#FAF8F5`, red string `#EF4444`, manila folder `#E7CBA9`, marker black `#111111`.
- **Procedural Rendering**: Pinned evidence cards connected by taut catenary red strings, magnifying lens zoom focus, stamped classification tags.
- **Music Mode**: `minor` (`164.81 Hz` E3), tense investigative ostinato.

### 15. Data & Maps: `satellite-cartography` (卫星情报与等高线地图)
- **Palette**: Deep ocean `#0B192C`, landmass `#1E293B`, contour `#334155`, route gold `#F59E0B`, radar ping `#EF4444`.
- **Procedural Rendering**: Topographic isolines, animated great-circle flight/trade arcs, pulsing coordinate reticles, scale bar and lat/lon graticule.
- **Music Mode**: `dorian` (`196 Hz` G3), steady geopolitical briefing pulse.

---

## Authoring Custom Styles (`~/my-film-styles/<slug>/STYLE.md`)

When a user asks to save or invent a custom brand/artistic film style, create `~/my-film-styles/<slug>/STYLE.md` with YAML frontmatter:

```markdown
---
name: my-brand-editorial
category: Custom
paper: "#FAF7F2"
ink: "#18181B"
primary: "#C2410C"
secondary: "#0F766E"
accent: "#F59E0B"
scale: dorian
root_hz: 220.0
bpm: 80
---

# Visual & Motion Rules
- Describe surface texture, stroke geometry, typography, and camera movement rules here.
```

`scripts/opus_studio.py styles` automatically discovers and lists all custom styles stored in `~/my-film-styles/`.

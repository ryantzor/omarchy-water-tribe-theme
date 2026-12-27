# Water Tribe

A deep-ink Omarchy theme in the blue of the Water Tribe: a 12 second
waterbending startup animation that ends on a wave seal, and a dark navy
palette with ice-white text and aqua accents. Pair it with the **Liquid
Workspaces** bar plugin for the waterbending desktop switcher from the
showcase video.

When the theme starts, a waterbender pulls a ribbon of water from the rain,
coils it overhead into a whirlpool, and the ink bleeds out into a white wave
seal that stays as the wallpaper.

[![Water Tribe - click to watch the showcase video](preview.png)](https://github.com/ryantzor/omarchy-water-tribe-theme/releases/download/v1.0/water-tribe-showcase.mp4)

▶ **[Watch the showcase video](https://github.com/ryantzor/omarchy-water-tribe-theme/releases/download/v1.0/water-tribe-showcase.mp4)**

## Install

```bash
omarchy theme install https://github.com/ryantzor/omarchy-water-tribe-theme
```

Or paste the URL into *Install > Theme* in the Omarchy menu.

### Liquid Workspaces

The desktop switcher in the showcase video is the companion **Liquid
Workspaces** bar plugin, which turns the active workspace into the Water Tribe
emblem and sends a ribbon of water across the bar when you switch.

```bash
omarchy plugin add https://github.com/ryantzor/omarchy-liquid-workspaces --enable
```

## Layout

- `colors.toml` - palette; Omarchy generates every app config from it
- `backgrounds/1-tideseal.png` - 2256x1504 still wallpaper (last frame of the intro)
- `backgrounds/intros/1-tideseal.mp4` - 12 s intro (24 fps), played at startup
- `src/` - the script that builds the still and the intro
  - `build.py` - fits the clip to the screen and bleeds the water into the seal
  - `ink-motion.mp4`, `ink-end.webp` - source motion and final seal
- `preview.png` - desktop screenshot (2256x1269) with btop, fastfetch and Neovim

## Re-render

Needs Python 3, numpy and ffmpeg.

```bash
cd src
python3 build.py
```

`build.py` writes `tideseal.mp4` and `tideseal.png` next to itself.

## Credits and license

All artwork here is original to this theme: the wave seal, the waterbender
intro and the wallpaper were made for it, with no third-party images or
footage. The theme is released under the MIT license; see `LICENSE`.

# Timing, Spring Presets, and Lighting Reference

## Frame Timing Table

| Beat Type | Duration (ms) | @24 fps | @30 fps | @60 fps | Recommended Curve |
| :--- | ---: | ---: | ---: | ---: | :--- |
| UI tick / toggle | 140–220 | 3–5 f | 4–7 f | 8–13 f | `spring:micro` |
| Standard card enter | 380–540 | 9–13 f | 11–16 f | 23–32 f | `arrival` or `spring:silky` |
| Exit / dismiss | 220–320 | 5–8 f | 7–10 f | 13–19 f | `departure` |
| Hero reveal | 520–780 | 12–19 f | 16–23 f | 31–47 f | `heavy-land` |
| Cross-screen travel | 600–1100 | 14–26 f | 18–33 f | 36–66 f | `glide` + `ArcPath` |
| Reading hold (pose) | 350–650 | 8–16 f | 10–20 f | 21–39 f | subtle `1–2%` drift |
| Group stagger step | 35–75 | 1–2 f | 1–2 f | 2–5 f | cascade via index |

## Spring Presets (`motion_math.py` & `fluidframe.js`)

| Name | Stiffness `k` | Damping `c` | Mass `m` | Feel | Best Used For |
| :--- | ---: | ---: | ---: | :--- | :--- |
| `silky` | 155 | 25 | 1.0 | Smooth settle, almost zero bounce | Modals, hero cards, camera tracks |
| `taut` | 310 | 28 | 1.0 | Fast snap, tiny settle | Tooltips, popovers, active tabs |
| `buoyant` | 220 | 16 | 1.0 | Noticeable playful overshoot | Organic turns, badges, bouncy icons |
| `weighted` | 135 | 22 | 1.6 | Heavy inertia, slow calm rest | Big panels, 3D slabs, banners |
| `micro` | 420 | 34 | 0.9 | Immediate tactile response | Buttons, checkboxes, sliders |

## Lighting Angles & Shadow Pairing

Angle convention (standard screen coordinates, `y` down): `0°` = light coming from right, `90°` = bottom, `180°` = left, `225°` = upper-left (classic studio default — casts shadow to bottom-right), `270°` = directly above.

| Scene Palette | Recommended `shadow_tint_hex` | Cast Opacity | Blur / Offset Ratio |
| :--- | :--- | ---: | :--- |
| Deep navy / night | `#08111f` | 36–46% | 2.0–2.6× offset |
| Aquatic teal / pond | `#0d2926` | 32–42% | 1.8–2.4× offset |
| Warm cream / paper | `#3d352e` | 16–24% | 1.5–2.0× offset |
| Dark obsidian / slate | `#0a0f12` | 34–44% | 2.0–2.5× offset |
| Sunset / terracotta | `#2c1614` | 26–34% | 1.8–2.2× offset |

**Dual-pass shadow recipe:**
1. Tight **contact shadow** close to the subject (`offset * 0.35`, small blur, higher alpha) to glue it onto the plane.
2. Wide **cast shadow** further along the light vector (`offset * 1.0`, `2.2×` blur, softer alpha) to communicate elevation.

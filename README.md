<p align="center">
  <a href="https://ait-community.github.io/code-to-video/"><img src="docs/assets/code-to-video.svg" width="100%" alt="Code to Video · AIT Community"></a>
</p>

<p align="center">
  <strong>English</strong> · <a href="README.zh-CN.md">简体中文</a> · <a href="https://ait-community.github.io/code-to-video/"><strong>Film gallery</strong></a> · <a href="#miniatures">Miniatures</a> · <a href="#quick-start">Quick start</a> · <a href="#wechat-group">WeChat group</a> · <a href="#credits">Credits</a>
</p>

<p align="center">Short films made with code. Select a GIF to see the prompt behind the shot.</p>

<p align="center">
  <a href="#miniatures"><img src="docs/assets/loops.svg" alt="20 GIF previews across the collection"></a>
  <a href="#sky-voyage"><img src="docs/assets/audio.svg" alt="Watch 2 Sky Voyage clips with sound"></a>
  <a href="#creative-skills"><img src="docs/assets/skills.svg" alt="Explore 12 creative Skills"></a>
</p>

## The Shadow and the 24 Solar Terms

**Why does the same pole cast a longer shadow at noon in winter?** Use GPT-6.3 and two Skills to recreate this animated explainer. In a Beijing courtyard, a rabbit measures the shadow of a one-metre bamboo pole at solar noon. It stretches about 0.3 metres at the summer solstice and about 2 metres at the winter solstice.

<p align="center">
  <a href="works/solar-terms/prompt.md"><img src="works/solar-terms/spring-catch.gif" width="480" alt="A rabbit in a red scarf leaps to catch a blossom in a courtyard"></a>
</p>

The loop shows all 76 frames of the spring blossom scene at normal speed. Open this repository in a GPT-6.3 workspace and try this prompt.

> Use `blender-picturebook` to recreate *The Shadow and the 24 Solar Terms*. Return to the same courtyard for both measurements. Keep the pole, ground markings and camera in place. As the narrator says “the higher the sun,” draw a ray through the tip of the pole. On “the shorter the shadow,” move a red dot along the scale toward the pole. Use `video-music-direction` to score the four seasons and lower the music during the measurements. Export an MP4 with Mandarin narration and Chinese subtitles.

To explain how shadows change over a single day, keep the date fixed and have the rabbit measure the same pole in the morning, at solar noon and in the late afternoon.

[Recreation guide in Chinese](works/solar-terms/README.md) · [Copy the full prompt](works/solar-terms/prompt.md) · [Watch 10 seconds of the original film](https://ait-community.github.io/code-to-video/films/solar-terms/)

## Miniatures

**Open the book and a seaside village rises from the page.** Unroll the scroll to see a mountain emerge from ink. Drop the needle and watch a bell pavilion take shape before the record finishes its first turn.

<table>
  <tr>
    <td width="33%" align="center" valign="top">
      <a href="works/miniatures/aegean-breeze/prompt.md"><img src="works/miniatures/aegean-breeze/aegean-breeze.gif" width="100%" alt="A blue door and a sail in the bay"></a><br>
      <a href="works/miniatures/aegean-breeze/prompt.md"><strong>Aegean Breeze</strong></a><br>
      <sub>A blue door and a sail in the bay</sub>
    </td>
    <td width="33%" align="center" valign="top">
      <a href="works/miniatures/jade-snow/prompt.md"><img src="works/miniatures/jade-snow/jade-snow.gif" width="100%" alt="Ink spreads and clouds part above the bridge"></a><br>
      <a href="works/miniatures/jade-snow/prompt.md"><strong>Jade Dragon Snow Mountain</strong></a><br>
      <sub>Ink spreads and clouds part above the bridge</sub>
    </td>
    <td width="33%" align="center" valign="top">
      <a href="works/miniatures/snow-vinyl/prompt.md"><img src="works/miniatures/snow-vinyl/snow-vinyl.gif" width="100%" alt="A snowy garden appears as the record turns"></a><br>
      <a href="works/miniatures/snow-vinyl/prompt.md"><strong>Snow on Vinyl</strong></a><br>
      <sub>A snowy garden appears as the record turns</sub>
    </td>
  </tr>
</table>

<p align="center">
  <a href="works/miniatures/README.md"><strong>Explore all 13 miniatures and their prompts →</strong></a><br>
  <sub>5 pop-up books · 6 handscrolls · 2 tabletop scenes · <a href="works/miniatures/README.md#素材署名">Credits</a></sub>
</p>

## Winter in Changchun

**Keep an eye on the four pavilions.** As the camera dives into the map, gold flecks trace the railings and climb to the eaves. By the time the light fades, the camera is gliding toward the first pavilion.

<p align="center">
  <a href="works/changchun-winter/prompt.md"><img src="works/changchun-winter/changchun-winter.gif" width="480" alt="The map of Changchun opens onto Nanhu Park. Gold flecks outline the snowy roofs and red columns of Four Pavilions Bridge."></a><br>
  <sub>Nanhu Park · Three.js · 64s film · 32.5–38.3s at full speed</sub><br>
  <sub>Map data © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a></sub>
</p>

<p align="center">
  <a href="https://www.bilibili.com/video/BV1zjUuzAEWX/">▶ Full film on Bilibili</a> · <a href="https://www.bilibili.com/video/BV1zjUuzAEWX/?t=32">Map dive at 00:32</a><br>
  <a href="works/changchun-winter/prompt.md">Prompt</a> · <a href="works/changchun-winter/shot.mjs">Camera path</a> · <a href="works/changchun-winter/reveal.mjs">Particle shader</a> · <a href="skills/photoreal-tourism/SKILL.md">Tourism Skill</a>
</p>

## BOP! Sound Soda

**Can you spot the beat with the sound off?** Watch the bottom of the orange can. Its base touches the record just as the kick drum hits. The two cans beside it bounce about **88 ms** later.

<p align="center">
  <a href="works/bop-soda/prompt.md"><img src="works/bop-soda/bop-soda.gif" width="480" alt="Seven cans spin to a stop. The camera pushes in on a smile before three cans bounce on a vinyl record."></a><br>
  <sub>BOP! SOUND SODA · Astra 6.3 · 64 beats in 30s · 128 BPM</sub>
</p>

<p align="center">
  <a href="https://www.bilibili.com/video/BV1FRC9z7EzF/?t=30">▶ Ad at 00:30</a> · <a href="https://www.bilibili.com/video/BV1FRC9z7EzF/">Bilibili tutorial</a><br>
  <a href="works/bop-soda/prompt.md">Prompt</a> · <a href="works/bop-soda/shot.py">8-beat demo</a> · <a href="works/bop-soda/music.py">Music code</a>
</p>

The loop shows **13.2–16.8s** of the ad at full speed. Listen at **15s** in the film to hear the kick return in sync with the pop of the can.

## Tracking shots

One island, thirteen shots. One mountain town, ten shots. Each film uses a single Three.js map. Watch the windows against the background to see how the camera moves.

<table>
  <tr>
    <td width="50%" align="center">
      <strong>Summer Wind</strong><br>
      <sub>Coastal train · 39–43s</sub><br><br>
      <a href="works/summer-wind/prompt.md"><img src="works/summer-wind/summer-wind.gif" width="100%" alt="A red train races across a sea bridge as the piers and spray sweep past."></a><br>
      <a href="https://www.bilibili.com/video/BV1EfC9zyEkz/?t=80">▶ 01:20</a> · <a href="https://www.bilibili.com/video/BV1EfC9zyEkz/">Guide</a><br>
      <a href="works/summer-wind/prompt.md" title="Prompt and 13-shot storyboard">Prompt</a> · <a href="works/summer-wind/shot.mjs">Code</a>
    </td>
    <td width="50%" align="center">
      <strong>Cloud Valley</strong><br>
      <sub>Cable car · 25–29s</sub><br><br>
      <a href="works/cloud-valley/prompt.md"><img src="works/cloud-valley/cloud-valley.gif" width="100%" alt="A red cable car crosses a bay, revealing a clock tower and a hillside town."></a><br>
      <a href="https://www.bilibili.com/video/BV1P2C9zXE5H/?t=55">▶ 00:55</a> · <a href="https://www.bilibili.com/video/BV1P2C9zXE5H/">Guide</a><br>
      <a href="works/cloud-valley/prompt.md" title="Prompt and 10-shot storyboard">Prompt</a> · <a href="works/cloud-valley/shot.mjs">Code</a>
    </td>
  </tr>
</table>

**The train overtakes the camera** as they travel along the bridge. **The cable car stays in frame** as the camera matches its speed, then glides sideways to reveal the red rooftops. Both loops play at full speed.

Turning a short into a tutorial? See [how to time narration, keywords, and visuals](skills/motion-language-studio/SKILL.md).

## Sky Voyage

Same fishing boat, same score, two destinations. Astra 6.2 climbs through a storm to reveal islands at sunset. Astra 6.3 heads for a garden city in the sky.

<table>
  <tr>
    <td width="50%" align="center">
      <strong>Astra 6.2</strong><br>
      <sub>Sunset islands</sub><br><br>
      <a href="works/sky-voyage/astra-6.2/prompt.md"><img src="works/sky-voyage/astra-6.2/sky-voyage-astra-6.2.gif" width="100%" alt="An airship drifts toward a chain of islands at sunset."></a><br>
      <a href="works/sky-voyage/astra-6.2/sky-voyage-astra-6.2-preview.mp4?raw=1">▶ 10s MP4</a><br>
      <a href="https://www.bilibili.com/video/BV1dNCRzzEwV/" title="迟来的 6.2 Astra">Film</a> · <a href="works/sky-voyage/astra-6.2/prompt.md">Prompt</a>
    </td>
    <td width="50%" align="center">
      <strong>Astra 6.3</strong><br>
      <sub>Sky gardens · Cut G</sub><br><br>
      <a href="works/sky-voyage/astra-6.3/prompt.md"><img src="works/sky-voyage/astra-6.3/sky-voyage-astra-6.3.gif" width="100%" alt="The camera banks around a sunlit stone arch into a garden above the clouds."></a><br>
      <a href="works/sky-voyage/astra-6.3/sky-voyage-astra-6.3-preview.mp4?raw=1">▶ 10s MP4</a><br>
      <a href="https://www.bilibili.com/video/BV1fZC9z5Eig/">Cut F</a> · <a href="works/sky-voyage/astra-6.3/prompt.md">Prompt</a>
    </td>
  </tr>
</table>

**Astra 6.3 has two cuts.** Cut F on Bilibili keeps the city in the distance. The GIF, clip, and prompt here follow cut G. The camera starts climbing one second in and ends with a close pass around the arches and courtyards.

**Pause both clips at 00:03.** Compare the gap between the airship and the islands with the way the arch slides past the treetops. Both the scene and the camera path change between films.

Both clips cover **20–30s** of the original films and play at full speed with sound (720p, 24 fps).

## Quick start

Each Sky Voyage prompt maps out a 30-second shot. In cut G, try starting the climb a second later. Keep the flight path and field of view fixed, then watch when the city appears above the clouds.

Run any example from the repository root to print motion data for your own scene.

<details>
<summary><strong>Node.js · Follow the dive into Nanhu Park</strong></summary>

```sh
node --input-type=module -e "import {shot} from './works/changchun-winter/shot.mjs'; console.log(shot(33), shot(35.7), shot(37.1))"
```

At 35.7s, the camera is 49 m above the scene origin with a 38° vertical field of view. The two views of the bridge already line up, but the reveal is only 66% complete. [Try it in your scene](works/changchun-winter/prompt.md#接入自己的场景).

</details>

<details>
<summary><strong>Python 3 · Find the beat where the can lands</strong></summary>

Uses the Python standard library.

```sh
python works/bop-soda/shot.py
```

Watch the rotation at beat 31, the camera position at 31.75, and the jump height at 32. At 128 BPM, beat 32 lands exactly at 15 seconds.

</details>

<details>
<summary><strong>Node.js · Compare the two tracking shots</strong></summary>

You only need Node.js to calculate the camera positions.

```sh
node --input-type=module -e "import {shot} from './works/summer-wind/shot.mjs'; console.log(shot(39), shot(42))"
node --input-type=module -e "import {shot} from './works/cloud-valley/shot.mjs'; console.log(shot(25), shot(28))"
```

Subtract `subject` from `eye` at each timestamp to see how the camera moves relative to the vehicle. `aim` is the look-at point and `fov` is the vertical field of view in degrees.

</details>

## Creative Skills

Start with the [full Skills index](skills/README.md) or jump to a task below. The prompts, Skills, and Bilibili tutorials are in Chinese.

| Task | Skills |
| --- | --- |
| Make an animated explainer | [Animate the story](skills/blender-picturebook/SKILL.md) · [Score the film](skills/video-music-direction/SKILL.md) |
| Recreate a real place | [Photo matching and map transitions](skills/photoreal-tourism/SKILL.md) |
| Build a scene | [Geometry](skills/threejs-living-book/SKILL.md) · [Trees](skills/threejs-breeze-trees/SKILL.md) · [Materials](skills/threejs-scenic-materials/SKILL.md) |
| Direct the motion | [Camera paths](skills/threejs-scenic-camera/SKILL.md) · [Wind & waves](skills/threejs-nature-motion/SKILL.md) · [Music & timing](skills/video-music-direction/SKILL.md) |
| Finish the film | [Playback review](skills/scenic-film-review/SKILL.md) · [Tutorial graphics](skills/motion-language-studio/SKILL.md) |
| Design a cover | [Cover design](skills/wechat-article-cover/SKILL.md) · [Aspect ratios](skills/wechat-cover-reframe/SKILL.md) |

## WeChat group

<p align="center">
  Join AIT Community on WeChat to share how you make videos with code.<br><br>
  <a href="docs/assets/wechat-group.png"><img src="docs/assets/wechat-group.png" width="300" alt="WeChat QR code for 小雨AI验货局 &amp; AIT社区 1 群"></a><br>
  <sub>Scan before December 22, 2026. Click the image for the full-size QR code.</sub>
</p>

## Credits

- [Boat](https://poly.pizza/m/d2QPCNGeGp3) by Poly by Google · [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Adapted the geometry, colors, and cabin glass, with lighting and material changes for the later version.
- [Airship Blimp](https://www.innerscene.com/tools/library/3d-parts/airship-blimp-c24324d5) by Innerscene Corp · CC0. Adapted the hull, colors, and motion.
- Third-party licenses for the Skills are included with [Three.js](skills/threejs-breeze-trees/assets/tree/LICENSE) and [ReelCue](skills/video-music-direction/references/reelcue/LICENSE).

## License

This project is licensed under the [MIT License](LICENSE). Third-party code and assets retain their original licenses.

---

<p align="center">
  <a href="https://github.com/AIT-Community">AIT Community</a> · <a href="https://github.com/AIT-Community/code-to-video/issues">Feedback</a> · <a href="README.zh-CN.md">简体中文</a>
</p>

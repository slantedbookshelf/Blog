# 关键帧与图生视频提示词

[逐字提示词归档](scripts/prompts.json) 包含六格视觉手册、关键帧、四张去除前景的底图、纸艺卡面和供后续选用的动态提示词。静帧通过会话内置 ImageGen 制作。动态提示词没有发送给外部服务。本地成片由 [render.py](scripts/render.py) 合成。

## 参考资产

用 `bible` 生成 [六格参考](reference/bible.png)，然后每次传这张参考，输入下面的共用前缀与一条镜头指令。按顺序输出 01.png 到 08.png。清底指令以编号相同的关键帧为输入，另存为 NN-clean.png。纸艺卡面用 `windows` 和六格参考生成。

### 关键帧共用前缀

Use case photorealistic-natural. The attached contact sheet is for visual continuity only. Output ONE single edge-to-edge 16:9 landscape 2048x1152 film still. No grid, borders, captions, readable text, logos or watermark. Match the visual bible's physical props and cinematography meticulously. High-end live action on fine grain 35mm film, deep natural black-green shadows, glowing warm amber light from the right, cream paper highlights with soft halation, muted gold, deep walnut and forest green, true material textures and dimensionality, gentle contrast, rich color, no sepia filter. Shot

### 动态镜头共用前缀

Use the supplied keyframe as reference for framing, light, material and identity. A single 16:9 shot at 24 fps with lifelike miniature textures, fine 35mm grain and a 180 degree shutter. Amber light from camera right, deep green shadows, creamy paper and dark walnut. Slow ease in and out. No text, logos, faces, extra hands, new props, artificial camera shake, flicker, pulsating textures or melting edges.

## 01 · 6 秒 · 144 帧

[参考帧](keyframes/01.png)

**静帧**

01. Recreate the TOP LEFT panel as a wide 32mm establishing shot in the writer's study at dusk. Left third restful shadowed space with edge of leather reading chair. Middle right a very clear slanted dark walnut bookshelf (four parallel shelves slope upwards to the right, vertical supports, vintage books leaning, brass armillary, tiny framed valley landscape, trailing vine). Lower right desk and glowing brass dome lamp with pencil cup and loose ivory paper. Keep the green star book tucked on the shelf, not on the desk. Slightly out of focus edge in foreground, volume in the light through the window on far right. Let the room feel inhabited and thoughtful. No people.

**动态**

Slow 32mm dolly in. Enter the quiet study from the dark left. Near desk travels slightly faster than shelf. A few dust motes drift in the light. Hold on the tiny green book on the lower shelf. Leave left third in shadow for post titles.

## 02 · 7 秒 · 168 帧

[参考帧](keyframes/02.png) · [合成底图](keyframes/02-clean.png)

**静帧**

02. 85mm macro, by the sloping walnut shelf seen in TOP RIGHT. From the right edge one anatomically correct adult hand, soft charcoal knit sleeve, only thumb and curled fingertips visible as they gently draw the pine green clothbound book about half way out towards us. Hero book near middle, already tilted towards us so the cover with its single tiny four-point gold star (like MIDDLE LEFT), cloth weave and ivory page block are clear. Ocher brown antique books still line the shelf. Intimate low raking sunlight from right on the knuckles and fibers, distant books dissolve into creamy bokeh. No face, no jewelry.

**动态**

85mm slider move to the right. Focus on worn brown spines, then rack to the gold star as the hand slowly draws the green volume forward, thumb steady on the front board. Page edges catch a last glint of amber. Keep neighboring books rigid.

## 03 · 7 秒 · 168 帧

[参考帧](keyframes/03.png) · [合成底图](keyframes/03-clean.png)

**静帧**

03. Extreme close low angle on the SAME forest-green hardcover from MIDDLE LEFT now lying OPEN on the walnut desk. Camera just above the front edge of the desk looking into the valley between the pages like a landscape. The cream blank deckle-edged pages in the center curl gracefully upwards like a cresting wave, backlit, revealing translucent fibers. A brilliant narrow shaft of warm white sun pours across the gutter from upper right like the first dawn, hazy dark study far behind. The dark green cloth board peeks out below. 90mm tilt macro, tangible, intimate. No hands.

**动态**

90mm macro push into the gutter as the cover opens. A thin page lifts from right to left, curls at its trailing edge, two more leaves follow. With each turn backlight reveals longer fibers. The center becomes a luminous canyon in the last second. Keep walnut dark below.

## 04 · 8 秒 · 192 帧

[参考帧](keyframes/04.png)

**静帧**

04. Recreate BOTTOM LEFT panel as a breathtaking live-action macro VFX shot looking through the vast, real physical miniature world made of folded sheets of cream paper. An epic grand canyon formed of thousands of layered ivory paper pages, sweeping curls folding into impossibly tall Roman arches spanning the chasm between paper cliffs, thinning lines of mist in the depth, brilliant morning sunlight streaming from a sun at upper center-right. Paper strata and frayed deckle edges clearly visible especially at foreground bottom, sweeping from left towards deep center. Wide 24mm. No room, no desk, no books, no people. Everything is sculpted from real paper.

**动态**

Continue the trajectory out of a translucent paper fiber. 24mm tracking through the canyon with early sun above the upper-right ridge. Foreground leaves pass faster than distant arches. Light moves through the mist. Keep the nearest arch at left for the photo cut.

## 05 · 8 秒 · 192 帧

[参考帧](keyframes/05.png) · [合成底图](keyframes/05-clean.png)

**静帧**

05. Direct overhead 50mm flat lay of the desk from MIDDLE RIGHT. Two anatomically correct adult hands in charcoal knit sleeves enter bottom of frame to arrange small vintage photographic prints of the paper canyon and mountain landscapes, real cotton fiber index cards on walnut. Left fingertips gently resting on one print, right hand lightly placing another just beside it. Relaxed, detailed, believable fingers. Blank ivory open journal on right side, two worn pencils, brass bowl with little gold paperclips, lamp at upper right. Golden low angled window light grazes the prints from upper right. Feel like a candid frame from a beautifully observed documentary. No other body parts.

**动态**

50mm, tilt from overhead toward 45 degrees. Both hands slide the canyon print a few centimeters up and right, then gently square the stack. Left fingertips stay on the paper, right thumb lifts away. Keep wood grain and pencils still. A breeze stirs one corner.

## 06 · 8 秒 · 192 帧

[参考帧](keyframes/06.png) · [合成底图](keyframes/06-clean.png)

**静帧**

06. A low angle 45mm view across the very same walnut writing desk towards an out of focus dark bookcase. Dreamlike, tactile, a few ivory landscape photographs (same mountain scenery as in MIDDLE RIGHT reference) and index cards are just lifting an inch off the desk and cast soft contact shadows on the desk. Leave plenty of empty defocused space in the upper two thirds of the shot to add further airborne cards later. A closed notebook bottom left, pencils and brass lamp glowing on far right. Window light shafts cross a dark green wall full of air. Strong separation, cinematic bokeh. No person.

**动态**

45mm slow orbit to the right. A canyon print lifts from the table, leading three smaller cards. Other cards drift in from below the lens. Shadows soften with height. Photographs show a sail, balloon, observatory and ascending paper stairs. End with cards drifting at several depths.

## 07 · 8 秒 · 192 帧

[参考帧](keyframes/07.png)

**静帧**

07. Recreate specifically the TOP RIGHT panel as a fully framed near-frontal portrait of the same slanted shelf. The four walnut shelves all run UPWARDS to the right about 10 degrees, on vertical supports. A gold armillary sphere and trailing plant on top shelf, miniature framed paper canyon picture, rows of books including the forest green star book below. See the whole shelf width in the frame, hero centered, leave ample breathing room on both sides. Dark green wall. Brass dome lamp out of focus intrudes just into the lower right corner. Striking chiaroscuro, stripe of late sun from the right. 40mm. No flying paper, no people, this is the moment AFTER everything settles.

**动态**

Slow 40mm pull back with two degrees of roll. Twenty-four prints settle into four upward-slanting rows and fold into the corresponding books and walnut rails. Reveal the original framed landscape, brass armillary and vine. Hold the completed shelf for one second.

## 08 · 8 秒 · 192 帧

[参考帧](keyframes/08.png)

**静帧**

08. Recreate the BOTTOM RIGHT panel as a 65mm intimate still life shot, close up of the same closed deep forest green book with one tiny gilded four-pointed star from MIDDLE LEFT. Positioned on the walnut table in lower right third. Velvety warm out-of-focus lamp dome in top right and the matching slanted shelf softly blurred in distant shadows. Shafts of amber light on dust. Leave center and entire left half in deep dark soft negative space. Low-key poetic and calm, final moment before the light goes off. No hands, no people.

**动态**

65mm gentle retreat. Begin with the green book partly open on the lower right of the desk. First second the cover falls quietly about its spine. The gilt star catches one last highlight. Dim the brass light and leave the last five seconds to dark negative space. No titles in camera.

## 可选的重新拍摄

若希望升级为连续实拍质感，可用上面的提示词在已获授权的服务分镜生成，或实拍后替换。优先考虑 02 的独立指节活动、03 从合拢到翻开的完整过程、05 两手分别拾起和放下纸卡。08 的闭合画面适合作尾帧。01、04、06、07 可沿用当前合成版。每镜按 1080p、24 fps 恒定帧率导出无声素材，保留头尾构图，先对比星形压印、书脊位置和投影方向。避免对已含转场的两段再次叠化。详见 [制作记录](production-notes.md)。

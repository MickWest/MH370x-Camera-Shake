# What 3D graphics After Effects could make in 2014

**In short.** This page lists the 3D graphics that Adobe After Effects, and the tools sold for it, could make when the
two videos were posted (the "satellite" video on 19 May 2014, the "drone" video on 12 June 2014), and says what that
means for the drone video. Facts come from dated sources, mostly copies in the Internet Archive's Wayback Machine, and
each is cited. Inferences are marked as such. The pictures are 12 archived images from 2012-2014 (in
[`archived/`](archived/), with their sources and SHA-256) and three figures of our own
([`tools/make_3d_figures.py`](../tools/make_3d_figures.py)).

- **After Effects itself (CS6 2012, CC 12.0-12.2.1 2013-2014)** had real 3D: 3D layers, cameras with zoom and depth of
  field, lights and shadows, a ray-traced renderer (it makes the picture by following rays of light) that extrudes
  text and shapes (gives flat letters and shapes depth, as solid blocks), bevels them (slants their edges) and bends
  footage, a 3D camera tracker, and, from June 2013, CINEMA 4D Lite with CINEWARE, which renders a whole CINEMA 4D
  scene inside an After Effects comp (a composition: one timeline of the program). It could **not** import a 3D model
  file (OBJ, FBX, 3DS) by itself; that came only in After Effects 24.1 (2023).
- **Plug-ins filled that gap.** Video Copilot's Element 3D (July 2012) rendered imported OBJ and C4D models on the
  graphics card inside After Effects. Its **JetStrike** pack (8 October 2013) held about ten rigged jets, two of them
  commercial: "Airliner" (a twin-engine wide-body jet) and "Jumbo Jet" (a 747). Its Flight Kit (same day) added a heat
  distortion plug-in, aerial explosions and sky maps. Ready-made **Boeing 777 models** with OBJ and C4D files were on
  sale on TurboSquid from February-March 2013.
- **For the drone video.** Its camera shake is `wiggle()` on X and Y Rotation with the noise of the versions before
  CC 2014 (13.0), which came out on 18 June 2014, six days after the video (the [README](../README.md)). A wiggle on a
  3D camera's rotation moves the picture by more pixels when the camera zooms in (a small turn moves the picture by
  about Zoom x angle; section 1.2, and the first figure of section 3.1 draws it), and the shake's pixel size in the
  drone video grows about 40 times between the wide shot and the close views ([`STABILIZE.md`](STABILIZE.md)). That
  fits a 3D camera that zooms, or a shaken picture enlarged afterwards; it does not fit a shake added at one pixel
  size, which would have the same size in every shot. Whether the airliner itself is a 3D model was not tested here.

![Timeline of After Effects versions and 3D tools, 2011-2014, with the dates of the two videos](figures/ae3d_timeline.png)

## 1. What After Effects could do by itself

### 1.1 Versions and dates

Two rows matter most for the drone video: CC 12.2.1, the version whose `wiggle()` was rebuilt
([`ALGORITHM.md`](ALGORITHM.md)), and CC 2014 (13.0), the first version with the fixed noise, released six days after
the video. CINEWARE is explained in section 1.5. OptiX and CUDA are the NVIDIA graphics-card software that the
ray-traced renderer uses (section 1.3).

| Version | Date | 3D features added | Source |
|---|---|---|---|
| CS5.5 (10.5) | April 2011 (Adobe post of 11 April) | camera depth of field and iris properties, Camera Lens Blur, light falloff, stereo 3D rig, Create Orbit Null | [Adobe blog, archived](https://web.archive.org/web/20121128055810/http://blogs.adobe.com/aftereffects/2011/04/after-effects-cs5-5-whats-new-and-changed.html) |
| CS6 (11.0) | 7 May 2012 | the Ray-traced 3D renderer (extrusion, bevels, bending, reflections, environment maps, new materials); the old renderer renamed "Classic 3D"; the 3D Camera Tracker; Live Photoshop 3D removed | [Adobe blog, archived](https://web.archive.org/web/20121031002928/http://blogs.adobe.com/aftereffects/2012/04/after-effects-cs6-whats-new-and-changed.html) |
| CC 12.0 | June 2013 (day not checked) | CINEMA 4D Lite R14 and the CINEWARE plug-in; import of .c4d scenes; extraction of cameras and lights; the camera tracker's ground plane to CINEMA 4D | [Adobe blog, archived](https://web.archive.org/web/20131109142159/http://blogs.adobe.com/aftereffects/2013/04/whats-new-changed-after-effects-next.html) |
| CC 12.1 | 31 October 2013 | CINEWARE can render with R14 or R15; OptiX 3 / CUDA 5 for the ray tracer; faster camera tracker | [Adobe blog](https://blog.adobe.com/en/publish/2013/09/08/after-effects-cc-12-1-whats-new-and-changed), [Maxon, archived](https://web.archive.org/web/20131204002710/http://www.maxon.net/en/news/singleview-default/article/after-effects-cc-update-including-updated-cineware-now-available.html) |
| CC 12.2 | 13 December 2013 | new OptiX library; snapping of cameras and lights | [Adobe blog, archived](https://web.archive.org/web/20141222032453/http://blogs.adobe.com/aftereffects/2013/12/after-effects-cc-12-2-december-2013-update.html) |
| CC 12.2.1 | announced 13 February 2014; its expression library is signed by Adobe on 29 January 2014 at 05:27 GMT (28 January in California; [`REVERSE_ENGINEERING.md`](REVERSE_ENGINEERING.md), section 1.3) | bug fixes only | [Adobe blog, archived](https://web.archive.org/web/20150221095908/http://blogs.adobe.com/aftereffects/2014/02/after-effects-cc-12-2-1-bug-fix-update.html) |
| CC 2014 (13.0) | 18 June 2014 | no 3D features; **"fixed bug in implementation of Perlin noise algorithm"**: "the wiggle expression method ... will render differently" (already in the preview of April 2014) | [Adobe blog, captured 6 April 2014](https://web.archive.org/web/20140406110749/http://blogs.adobe.com/aftereffects/2014/04/new-changed-after-effects-cc-2014.html), [and 15 July 2014](https://web.archive.org/web/20140715030049/http://blogs.adobe.com/aftereffects/2014/04/new-changed-after-effects-cc-2014.html) |
| CC 2014.1 (13.1) | October 2014 | CINEWARE 2.0, CINEMA 4D Lite R16 | [Adobe blog](https://blog.adobe.com/en/publish/2014/09/07/after-effects-cc-2014-1-13-1) |
| 24.1 | late 2023 | native import of GLB, glTF and OBJ models (FBX later, as a beta) | [Adobe help](https://helpx.adobe.com/after-effects/using/faq-3d-model-import-in-after-effects.html) |

This repository writes "After Effects CC 12.2.1 (January 2014)": January is when Adobe built and signed the program.
Adobe announced the update on 13 February 2014, and its installer carries the date 12 February 2014
([`SOURCES.md`](SOURCES.md)).

### 1.2 3D layers, cameras and lights (the Classic 3D renderer)

Any layer can be made 3D: it then has a position in depth, X, Y and Z Rotation and Orientation, and can cast and take
shadows. A comp can have cameras (one-node or two-node, with Zoom, Angle of View, Focal Length and depth of field) and
lights (spot, point, parallel, ambient). Layers stay flat cards in space: a picture of an airliner on a 3D layer is
still a flat picture. This matters for section 3: a flat picture keeps the one perspective in which it was made
(section 3.3).

![Adobe help: a camera, its point of interest and frame](archived/adobe_help_camera_2014.png)

*Adobe help, captured August 2014: a camera (C), its point of interest (A) and its frame (B), looking at a layer.*

**A camera's Zoom.** In short: the higher the Zoom, the more pixels a small turn of the camera moves the picture. With
the default 50 mm camera in a 1280-px-wide comp, 1° moves it about 31 px.

Think of the picture as a screen at a distance Zoom (counted in pixels) in front of the camera. When the camera turns
by a small angle, the picture slides across that screen by about Zoom x angle. The farther the screen, the farther the
picture slides, as the dot of a laser pointer moves farther on a far wall than on a near one for the same turn of the
hand.

Adobe's help defines Zoom as "the distance from the lens to the image plane"; a layer at that distance "appears at its
full size", and the expression `cameraLayer.zoom` "returns the zoom values of a camera in pixels"
([help, captured 29 March 2014](https://web.archive.org/web/20140329114129/http://helpx.adobe.com/after-effects/using/cameras-lights-points-interest.html);
[expression reference, captured 19 November 2013](https://web.archive.org/web/20131119192249/http://helpx.adobe.com/after-effects/using/expression-language-reference.html)).
So a point at an angle θ from the camera's axis lands at Zoom x tan θ pixels from the center of the frame, and a small
turn of the camera by an angle a moves the picture by about Zoom x a (a in radians). The default 50 mm camera in a
1280-px-wide comp has a Zoom of 1280 x 50 / 36 = 1,778 px, so 1° moves the picture about 31 px (1° is 0.01745
radians, and 1,778 x 0.01745 = 31). (Our calculation from Adobe's definition.)

### 1.3 The Ray-traced 3D renderer (CS6, 2012)

It extrudes and bevels text and shape layers, bends footage layers into curves, and renders reflections,
transparency, refraction and an environment layer (a spherical map, seen as a backdrop or in reflections).

![Adobe CS6: an extruded, beveled shape rendered by the ray-traced renderer](archived/adobe_cs6_raytraced_text_2012.jpg)

*Adobe's CS6 feature page, captured June 2012: an extruded, beveled shape with its 3D axes.*

![Adobe blog, May 2012: extruded chrome CS6 lettering](archived/adobe_cs6_plastic_material_2012.png)

*Adobe's After Effects blog, May 2012: extruded lettering with reflections.*

Limits ([help, captured October 2014](https://web.archive.org/web/20141018234702/http://helpx.adobe.com/after-effects/using/extruding-text-shapes.html);
[tech specs, captured May 2012](https://web.archive.org/web/20120525120950/http://www.adobe.com/products/aftereffects/tech-specs.html)):

- It renders no blending modes, track mattes, layer styles or Preserve Underlying Transparency, and no masks or effects
  on text, shape and collapsed layers. 3D shapes have no gradient fills or strokes.
- A bent footage layer cannot be beveled. It can only extrude text and shapes: it cannot render an imported model.
- It runs fast only on listed NVIDIA cards (CUDA / OptiX, at least 1 GB of memory). Otherwise it renders on the
  processor, which Adobe calls "rather slow". By June 2014 the list included the GTX 590, 680MX, 760-780 and TITAN,
  and the Quadro K2000-K6000.

### 1.4 The 3D Camera Tracker (CS6, 2012)

It analyzes footage, solves the camera's motion, and creates a 3D camera and track points, so that 3D layers or text
can be placed into a real shot.

![Adobe CS6: 3D Camera Tracker points on footage](archived/adobe_cs6_camera_tracker_2012.jpg)

*Adobe's CS6 feature page, captured June 2012.*

### 1.5 CINEMA 4D Lite and CINEWARE (CC 12.0, June 2013)

**In short: yes, a bought 3D model could reach After Effects in 2014 this way.** CINEMA 4D is a separate 3D program,
made by Maxon.

After Effects CC came with CINEMA 4D Lite R14 ("comparable to CINEMA 4D Prime R14"). A .c4d scene can be footage in an
After Effects comp; the CINEWARE plug-in renders it there, and can use the After Effects camera or extract the
CINEMA 4D cameras, lights and object positions into After Effects. Per Maxon's FAQ
([captured July 2014](https://web.archive.org/web/20140720034951/http://www.maxon.net/products/cineware-cinema-4d-lite/faq.html)):

- Lite has no polygon modeling, no particles and no character tools, and only some deformers and shaders.
- Lite can import Alembic, FBX, COLLADA and OBJ models (common file formats of 3D models), so **a bought model could
  reach After Effects through Lite**, saved as a .c4d scene.
- Renders inside Lite are limited to 800 x 600 and cannot be saved; renders through CINEWARE in After Effects have no
  such limit. CINEWARE renders neither the Physical renderer nor Sketch and Toon.
- In After Effects the scene is a 2D footage layer: the 3D happens inside CINEMA 4D's renderer. After Effects gets
  the finished picture, as it gets a video clip.

![Maxon CINEWARE: a lighthouse model in After Effects CC](archived/maxon_cineware_ae_2013.png)
![Maxon CINEWARE: the same model in CINEMA 4D](archived/maxon_cineware_c4d_2013.png)

*Maxon's CINEWARE page, captured October 2013: the same scene in After Effects CC (first) and in CINEMA 4D (second).*

## 2. Plug-ins and models

### 2.1 What existed by 12 June 2014

For an airliner, the rows that matter most are Element 3D, which renders imported 3D models inside After Effects, and
its JetStrike pack, which held two airliner models (section 2.2). Plexus, Trapcode Form and 3D Invigorator Pro also
import model files. ("No cast shadows" means that the models threw no shadows on other things.)

| Tool | Version and date | What it did in 3D | Source |
|---|---|---|---|
| Video Copilot Element 3D | 1.0: 10 July 2012; 1.5: 22 January 2013; 1.6: 26 March 2013; 1.6.1: July 2013; 1.6.2: by October 2013 | renders imported OBJ and C4D models (C4D without animation) on the graphics card (OpenGL) inside After Effects, with textures; arrays of objects; extruded text and masks with bevels; uses After Effects lights and cameras; depth of field, motion blur, ambient occlusion; **no cast shadows** in version 1 | [Video Copilot product page, archived October 2012](https://web.archive.org/web/20121001131409/https://www.videocopilot.net/products/element/); videocopilot.net blog posts of [June 2012](https://www.videocopilot.net/blog/2012/06/element-3d-release-date), [March 2013](https://www.videocopilot.net/blog/2013/03/element-3d-v1-6-now-available) |
| Element 3D model packs | July 2012 (six packs and Pro Shaders); Metropolitan, January 2013 | ready-made models and materials; none of these held an aircraft | as above |
| **Video Copilot JetStrike** | **8 October 2013** | about 10-11 rigged jets with 4K textures and decals, as OBJ, FBX, MAX and C4D files; two are commercial jets, **"Airliner"** and **"Jumbo Jet"** | [Video Copilot blog](https://www.videocopilot.net/blog/2013/10/jetstrike-flight-kit-now-available), [all the jets](https://www.videocopilot.net/blog/2013/10/all-the-jets-in-jetstrike), [Digital Production, 9 October 2013](https://www.digitalproduction.com/2013/10/09/so-viele-flugzeuge/) |
| Video Copilot Flight Kit | 8 October 2013 | Heat Distortion plug-in, 12 aerial explosions, more than 200 aircraft sounds, 25 sky maps | as above |
| Video Copilot Optical Flares | 1.2: May 2010; 1.3.3: November 2012 | lens flares driven by After Effects 3D lights | videocopilot.net blog |
| Red Giant Trapcode Suite 12 | 31 July 2012 (12.1 on sale in June 2014) | Particular 2 (3D particles with the After Effects camera and lights), Form 2 (particle grids, also from OBJ models), Mir 1 (a 3D polygon mesh in OpenGL), 3D Stroke, Shine, Lux, Horizon (a sky map tied to the camera) | [Red Giant page, archived 16 June 2014](https://web.archive.org/web/20140616175458/http://www.redgiant.com/products/all/trapcode-suite/) |
| Rowbyte Plexus | 1.0: February 2011; 2.0: September 2012; 2.0.8: December 2013 | 3D points, lines and facets; imports OBJ files and OBJ sequences | [aescripts, archived 2 June 2014](https://web.archive.org/web/20140602162025/http://aescripts.com:80/plexus/) |
| Zaxwerks 3D Invigorator Pro | 7: December 2013 | extruded text and logos; imports 3D models (forum reports: 3DS and OBJ without textures) | [MacTech, 11 December 2013](https://www.mactech.com/2013/12/11/zaxwerks-releases-3d-invigorator-pro-7) |
| Boris BCC 9 | 7 April 2014 | extruded text, EPS and splines, with the After Effects camera and lights | [Boris FX release notes](https://borisfx.com/blogs/release-notes/bcc-ae-premiere-pro-9-0-0-release-notes) |

**Not available yet** on 12 June 2014: Element 3D 2.0 (3 December 2014, the first with shadows and physically based
shaders), the final Trapcode Mir 2 (October 2015; a public beta from April 2014), Trapcode Tao (October 2015), Video
Copilot Saber (March 2016). Newton 2 (February 2013) is 2D physics only.

![Element 3D release graphic, July 2012](archived/vc_element3d_release_2012.jpg)

*Video Copilot, 2012: Element 3D and its Motion Design pack.*

![Element 3D: an armored truck composited into a garage, before and during an explosion](archived/vc_element3d_truck_2012.jpg)

*Video Copilot, 2012: an Element 3D model composited into live footage.*

### 2.2 Airliners in October 2013: JetStrike

![JetStrike "Airliner": three renders of a twin-engine wide-body jet](archived/vc_jetstrike_airliner_2013.jpg)

*Video Copilot blog, October 2013: the JetStrike "Airliner" model, a twin-engine wide-body jet (one view in an
American Airlines-style livery).*

![JetStrike "Jumbo Jet": three renders of a 747, one as Air Force One](archived/vc_jetstrike_jumbojet_2013.jpg)

*Video Copilot blog, October 2013: the JetStrike "Jumbo Jet" model, a four-engine 747 (one view as Air Force One).*

No Video Copilot page that we found names the type of the "Airliner". Its renders show a twin-engine wide-body jet;
we have not compared its shape with a Boeing 777 or with the airliner in the videos.

### 2.3 Boeing 777 models for sale before June 2014

On TurboSquid, archived before June 2014, both from the vendor BlueGreen, both under an editorial license:

- "Boeing 777 Collection" (ID 724203): published 14 February 2013, $490, files in MAX, **OBJ**, 3DS, **C4D** and LWO
  ([captured 20 September 2013](https://web.archive.org/web/20130920213131/http://www.turbosquid.com:80/3d-models/boeing-777-max/724203)).
- "Boeing 777-300 Emirates" (ID 727843): published 4 March 2013, $325, 258,129 polygons, files including **OBJ** and
  **C4D** ([captured 23 November 2013](https://web.archive.org/web/20131123121623/http://www.turbosquid.com:80/3d-models/boeing-777-300-plane-emirates-3ds/727843)).

A Japan Airlines 777-300 (ID 697477) page was captured on 28 January 2014 (not opened). Element 3D, Plexus and Trapcode
Form import OBJ, and CINEMA 4D Lite imports OBJ, so any of these models could be used in After Effects in 2014.
Malaysia Airlines 777 models are on sale today; their upload dates were not found.

### 2.4 Other examples

![Trapcode Mir: a 3D mesh with wireframe](archived/rg_mir_2012.jpg)

*Red Giant, 2012: Trapcode Mir, a 3D polygon mesh rendered inside After Effects.*

![Plexus 2: the Import OBJ dialog](archived/plexus2_obj_2012.jpg)

*aescripts, 2012: Plexus 2 imports OBJ files and OBJ sequences.*

## 3. What this means for the drone video

### 3.1 The camera shake points to a 3D camera, or to a picture enlarged after the shake

The shake of the drone video is `wiggle(12, ...)` on X Rotation and `wiggle(13, ...)` on Y Rotation (the
[README](../README.md)). X and Y Rotation are properties of 3D layers and cameras. On a camera they tilt and pan it, so
the picture moves by about Zoom x angle (section 1.2). The stabilization ([`STABILIZE.md`](STABILIZE.md)) measured the
pixel size of the same wiggle in every stretch of the video. Counted relative to the wide shot, it grows from 1 there
to about 40 in the close views of the airliner.

![Camera rotation geometry, and the measured pixel size of the shake through the video](figures/ae3d_camera_zoom_shake.png)

![Three frames of the drone video at three magnifications](figures/ae3d_drone_frames.png)

*Frames 100, 620 and 1110 of the drone video (picture area). The pixel size of the same wiggle there is 1, 17 and 37
times that of the wide shot.*

**Inference.** Two set-ups give this:

1. **A 3D camera that zooms.** The wiggle is on the camera's rotation, and the camera's Zoom grows about 40 times in
   the close views. Illustration only, because the wide shot's Zoom is not known: with the default 50 mm camera (Zoom
   1,778 px in a 1280-px comp) the wide shot's 2.43 px (how far the picture moves up-down for one unit of the wiggle;
   [`STABILIZE.md`](STABILIZE.md)) is a wiggle of about 0.08°, and 40 times the zoom is a 2,000 mm lens.
2. **A shaken picture that is enlarged afterwards.** The shake is made on a wide picture (for example a pre-comp: a
   composition that is used as one layer of another), and that picture is then scaled up for the close views: the
   shake is scaled up with it.

A shake added to the finished picture at one pixel size would have the same size in pixels in every stretch, so it
does not fit the measurement. It could fit only if its amplitude was changed by hand for each stretch; amplitudes set
by hand could imitate either set-up. The shake's noise is that of the versions before CC 2014 (13.0, 18 June 2014, six
days after the video), and CC 2014.2 still holds the old noise behind a debug setting (the [README](../README.md),
"What this shows, and what it does not show").

### 3.2 An airliner in 3D was possible, but not shown

In June 2014 an airliner could be rendered in After Effects from a bought model: through Element 3D (with JetStrike's
"Airliner", or a TurboSquid 777 as OBJ), or through CINEMA 4D Lite and CINEWARE. The ray-traced renderer could not
render a model. Nothing on this page tests whether the airliner of either video is a 3D render or a photograph.
Earlier findings about the videos concern 2D elements: stock cloud photos in the satellite video, a stock explosion
element as the portal of the drone video, and an airliner pasted from frame 1132 into frame 1083 of the drone video
(the grain repository, [README](https://github.com/MickWest/MH370-Noise-Generator#timeline) and
[`docs/PASTE.md`](https://github.com/MickWest/MH370-Noise-Generator/blob/main/docs/PASTE.md)).

### 3.3 Tests that could decide

Three tests could show whether the airliner is a 3D render. None of them has been run here (section 3.2).

- **Compare the airliner's outline with the models.** The drone video's close views (frames 1055-1200) show the
  airliner large. Render JetStrike's "Airliner" and a 2013 TurboSquid 777 at the same view and compare outlines,
  engine positions and wing shape. This needs the models (bought) and a person to render them.
- **Look for 3D-render signatures.** A rendered model shows perspective that changes with the view, lighting that
  follows the camera, and no camera noise of its own. A photograph pasted in 2D keeps one perspective.
- **Fit the camera.** If a 3D camera zooms, the airliner's size, its position and the shake's pixel size are tied by
  one camera Zoom per frame. The airliner's length grows about 15 times from frames 360-432 to frame 1104, while the
  shake grows about 7.5 times ([`STABILIZE.md`](STABILIZE.md), "What did not work"), so the airliner also comes nearer
  to the camera, or is scaled apart from it. (The shake's 7.5 is smaller than the 40 of section 3.1 because it starts
  at frames 360-432, where the shake is already about 5 times its size in the wide shot; at frame 1104 it is about 37
  times, [`data/zoom_curve.csv`](../data/zoom_curve.csv).) Inference: a 3D scene with one camera would make these
  numbers consistent with a path of the airliner.

## Sources

- Adobe: After Effects blog posts for CS5.5, CS6, CC (12.0), 12.1, 12.2, 12.2.1, CC 2014 (13.0) and 2014.1; help pages
  on cameras, the expression language and extrusion; tech specs (archived links in the tables above).
- Maxon: CINEWARE and CINEMA 4D Lite FAQ, July 2014; news of the CINEWARE update, 2013.
- Video Copilot: product page (archived 2012 and 5 June 2014) and blog posts of 2012-2014 on Element 3D, the model
  packs, JetStrike and Flight Kit; Digital Production, 9 October 2013.
- Red Giant: Trapcode Suite and Mir pages (archived June 2014); Digital Production, 1 April 2014 (Mir 2 beta).
- aescripts: Plexus pages (archived 2011 and June 2014). MacTech: 3D Invigorator Pro 7. Boris FX: BCC 9 release notes.
- TurboSquid: archived model pages of 2013.
- This repository: the [README](../README.md), [`METHOD.md`](METHOD.md), [`STABILIZE.md`](STABILIZE.md) and
  [`data/zoom_curve.csv`](../data/zoom_curve.csv).

Not confirmed: the exact release days of CS5.5, CC 12.0 and 13.1; the version that introduced one-node cameras; the
CINEMA 4D Lite version in 13.0; the date of Optical Flares 1.0; the exact days of Particular 2.2 and Element 3D 1.6.2;
the type of JetStrike's "Airliner".

**Who did this, and status.** Claude (Anthropic's AI), directed by the author, on 30 November 2026: two Claude agents
searched the web and the Wayback Machine, and a third assembled their reports into this page, downloaded and viewed
each archived image before use, and made the three figures. Draft: no person has checked it.

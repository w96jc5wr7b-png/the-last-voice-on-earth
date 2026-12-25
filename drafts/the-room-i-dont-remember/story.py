"""THE ROOM I DON'T REMEMBER - single source of truth for voice, visuals and edit.
line = (speaker, text, pause_after_seconds, shot_id)
"""
TITLE = "THE ROOM I DON'T REMEMBER"

NORA = ("Nora, a 36-year-old woman with shoulder-length wavy dark copper-red hair, pale freckled skin, "
        "grey-green eyes, thin natural eyebrows, a slightly tired oval face, wearing a charcoal grey chunky knit sweater")
WREN = ("Wren, an 8-year-old girl with long straight copper-red hair with bangs, freckles, grey-green eyes, "
        "round face, wearing a pale blue wool sweater and a bright yellow braided bracelet on her right wrist")
COLE = ("Dr. Cole, a 55-year-old Black woman with short cropped silver-grey hair, deep brown skin, calm sad eyes, "
        "wearing a white medical coat over a dark navy turtleneck")
STYLE = ("Photorealistic 3D CGI render, next-generation AAA video game cinematic cutscene, Unreal Engine 5, realistic human "
         "proportions, detailed skin pores, subsurface scattering, strand-based hair, ray-traced global illumination, "
         "shallow depth of field, cinematic teal and amber colour grade, moody low-key lighting, vertical film frame. ")

# shot_id: (prompt, camera move, atmosphere)
SHOTS = {
 # ---------------- EPISODE 1
 "1a": (f"Medium shot from inside a dark child's bedroom looking at the open doorway: {NORA}, standing frozen in the doorway holding a flashlight, shocked expression, a small bed with yellow blanket in the foreground, rainy night.", "in", "dust"),
 "1b": ("Wide establishing shot of a lonely old two-storey wooden suburban house at dusk in heavy rain, one window lit warm, wet empty street with reflections, bare trees.", "in", "rain"),
 "1c": (f"View through a rain-streaked upstairs window across a narrow street in grey morning light: in the lit window of the house opposite stands a small girl with long copper-red hair in a pale blue sweater, waving, a yellow bracelet on her wrist.", "in", "rain"),
 "1d": (f"{NORA}, seen from the side, straining to push a heavy antique dark wooden wardrobe along a bedroom wall, revealing the edge of a hidden white painted door behind it, water dripping from ceiling, dim lamp light.", "right", "dust"),
 "1e": ("Interior of a small abandoned child's bedroom at night, neat small bed with yellow blanket, pale yellow curtains, dozens of children's crayon drawings covering the wall up to the ceiling, a flashlight beam cutting through the dark.", "in", "dust"),
 "1f": (f"Extreme close-up of {NORA}, lifting two fingertips in front of her eyes and staring at them, her fingertips clean, flashlight glow on her face, uneasy expression, dark background.", "in", "dust"),
 "1g": ("Close-up of a child's crayon drawing on white paper taped to a wall: a tall stick-figure woman with long red hair holding hands with a small stick-figure girl with red hair, a yellow sun and a house, flashlight beam lighting the paper, realistic paper texture.", "in", "dust"),
 "1h": ("Close-up of a woman's hand holding the blank back of a sheet of paper, on it black marker tally marks: two groups of five strokes and one single stroke, flashlight light, dark room.", "in", "dust"),
 "1i": ("A bedroom wall with torn peeling wallpaper at night, large rough handwritten black marker capital letters on bare plaster that read \"STOP LOOKING FOR HER\", harsh flashlight beam, frightening shadows.", "in", "dust"),
 "1j": (f"Tight close-up portrait of {NORA}, horrified, eyes wide and wet, hand covering her mouth, lit from below by flashlight, black background.", "in", "dust"),
 "1k": ("Close-up of an old yellow plastic toy walkie-talkie lying on a white pillow on a child's bed in darkness, a small red light glowing on it, red glow spilling on the fabric.", "in", "dust"),
 # ---------------- EPISODE 2
 "2a": (f"{NORA}, standing in front of a bathroom mirror at night, looking down with a troubled frown, one hand resting flat on the front of her sweater at her waist, cold fluorescent light, tiled wall, her reflection visible.", "in", "none"),
 "2b": (f"{NORA}, sitting on the edge of a bathtub, head in her hands, a dark thought on her face, cold light, seen through a half-open door.", "in", "none"),
 "2c": ("Close-up of a hand pulling a yellowed paper receipt out of a small wooden school desk drawer full of crayons, the paper is printed with the words \"HALDEN MEMORY CLINIC\", flashlight light, dark room.", "in", "dust"),
 "2d": ("A lone car driving at night on a wet forest road toward a stark modern concrete clinic building with one glowing white entrance, heavy rain, headlights, wide shot.", "in", "rain"),
 "2e": (f"{COLE}, standing in the bright glass doorway of a concrete clinic at night in the rain, looking straight ahead with a quiet knowing sadness, white light behind her.", "in", "rain"),
 "2f": (f"Rear view over the shoulder of {NORA}, sitting in a dark room facing a wall of eleven glowing video monitors, every monitor showing the same red-haired woman sitting in a white chair.", "in", "none"),
 "2g": (f"A video monitor screen filling the frame in a dark room, showing {NORA}, sitting in a white medical chair, crying, slight scan lines on the picture.", "in", "glitch"),
 "2h": (f"Close-up video recording frame: {NORA}, looking directly into the camera, tear-stained face, desperate and serious, plain white clinical room behind her.", "in", "glitch"),
 "2i": ("Close-up video recording frame: an adult woman's hand in a charcoal grey knit sleeve resting on the arm of a white medical chair, a small child's hand holding it, the child's wrist wears a bright yellow braided bracelet.", "in", "glitch"),
 "2j": (f"Close-up of {NORA}, face lit by the cold blue glow of a screen in the dark, stunned realization, lips parted, a tear on her cheek.", "in", "none"),
 "2k": (f"{WREN}, standing behind a rainy window at night in a warmly lit room, one palm raised against the glass, looking straight at the camera with a hopeful sad face, raindrops on the glass in the foreground.", "in", "rain"),
 # ---------------- EPISODE 3
 "3a": (f"{NORA}, standing in the rain at night in the middle of an empty street, wet hair, looking up toward a warmly lit upstairs window of a house, seen from behind and to the side, wide shot.", "in", "rain"),
 "3b": ("A quiet dim hospital room at night, a small child with copper-red hair asleep in a hospital bed with a bandage around her head, monitors glowing softly, an empty chair beside the bed, wide shot.", "in", "none"),
 "3c": (f"{COLE}, sitting in a dim clinic office, speaking gently, hands folded, soft lamp light, medium close-up.", "in", "none"),
 "3d": (f"{NORA}, sitting in a white medical reclining chair in a dark clinical room with a thin halo-shaped metal ring device glowing soft gold around her head, eyes closed, a peaceful tear, golden light particles drifting away from the ring.", "in", "gold"),
 "3e": (f"{NORA}, smiling softly and kneeling on a sunny lawn, hugging {WREN}, warm golden late afternoon sunlight, dreamlike faded memory, soft glow.", "in", "gold"),
 "3f": (f"{COLE}, close-up portrait, eyes glistening with tears, looking at someone with admiration, dim clinic light.", "in", "none"),
 "3g": (f"Side view, wide shot: {NORA}, sitting down alone in a white medical reclining chair under a single overhead light in a large dark clinical room, resolute.", "in", "dust"),
 "3h": (f"{WREN}, standing beside a white medical chair in a dark clinic room, holding the hand of a seated woman in a charcoal grey sweater, looking up at her with a gentle brave smile, soft warm light on her face.", "in", "dust"),
 "3i": (f"Close-up of {NORA}, crying, looking down at someone small with guilt and tenderness, soft warm light.", "in", "dust"),
 "3j": (f"Close-up portrait of {WREN}, kind steady smile, wet eyes, warm soft light, dark blurred background.", "in", "gold"),
 "3k": (f"{NORA}, and {WREN}, sitting side by side on a small bed with a yellow blanket in a child's bedroom full of crayon drawings, morning sunlight pouring through yellow curtains, the woman holding the girl's open hand and touching her fingers, both smiling through tears.", "out", "gold"),
}

EPISODES = {
 1: {"name": "The Door", "lines": [
  ("nora", "There's a child's bedroom in my house.", .35, "1a"),
  ("nora", "I don't have a child.", .75, "1a"),
  ("nora", "I've lived here nine years. Alone.", .4, "1b"),
  ("nora", "The girl across the street waves at me every morning. That's all the company I get.", .5, "1c"),
  ("nora", "Last night a pipe burst, and I had to move the wardrobe. There was a door behind it.", .6, "1d"),
  ("nora", "A small bed. Yellow curtains. Drawings, all the way up the wall.", .45, "1e"),
  ("nora", "It should have been thick with dust. There wasn't any.", .6, "1f"),
  ("nora", "Every drawing was the same. A little girl, holding hands with a woman. A woman with my hair.", .5, "1g"),
  ("nora", "I turned one over. Someone had been keeping count. Eleven marks.", .6, "1h"),
  ("nora", "And under the wallpaper, four words. Stop looking for her.", .7, "1i"),
  ("nora", "I know that handwriting. It's mine.", 1.1, "1j"),
  ("nora", "Then, on the pillow, something switched on.", .7, "1k"),
  ("wren_radio", "Mommy? Is it you this time?", 1.6, "1k"),
 ]},
 2: {"name": "Eleven Times", "lines": [
  ("nora", "I have never been pregnant. So explain the scar.", .5, "2a"),
  ("nora", "They told me it was my appendix. But the voice on that radio called me Mommy.", .6, "2b"),
  ("nora", "In the girl's desk, I found a receipt. Halden Memory Clinic. One memory, removed. Signed, by me.", .6, "2c"),
  ("nora", "I got there at two in the morning. The doctor was already at the door.", .5, "2d"),
  ("cole", "Hello, Nora. You're early this time.", .8, "2e"),
  ("nora", "She sat me in front of a wall of screens. Eleven recordings. And in every one of them, me.", .5, "2f"),
  ("nora", "Same chair. Same tears. I played the last one.", .8, "2g"),
  ("nora_tape", "If you're watching this, you want her back. Don't. A memory can only live in one of us. If you take her back, she dies.", .9, "2h"),
  ("nora", "Then a small hand reached into the frame, and held mine.", .5, "2i"),
  ("nora", "I knew that yellow bracelet.", .6, "2j"),
  ("nora", "I see it every morning. Waving at me, from across the street.", 1.6, "2k"),
 ]},
 3: {"name": "Enough", "lines": [
  ("nora", "For two years, my daughter has lived across the street. And I waved back, like a stranger.", .6, "3a"),
  ("nora", "Her name is Wren. There was an accident. It took her words. Her name. Everything.", .5, "3b"),
  ("cole", "A mind that empty needs something to hold on to. The memory of being loved.", .5, "3c"),
  ("nora", "So I gave her mine. Her first steps. Her first word. All of it, until I had none left.", .5, "3d"),
  ("cole", "But you kept finding that room. You'd meet her, and love her all over again.", .4, "3e"),
  ("cole", "And every time, you gave her that, too.", .8, "3f"),
  ("nora", "Eleven times. So I sat down in the chair. Twelve.", .8, "3g"),
  ("wren", "You can stop now, Mom. I have enough.", .8, "3h"),
  ("nora", "I'm so sorry. I don't remember you.", .7, "3i"),
  ("wren", "It's okay. I do.", .6, "3j"),
  ("wren", "The day I was born, you were so scared. You counted my fingers twice.", .7, "3k"),
  ("nora", "So I took her hand. And I counted them again.", 2.6, "3k"),
 ]},
}

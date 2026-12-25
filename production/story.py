"""THE LAST VOICE ON EARTH - single source of truth for voice, visuals and edit.
line = (speaker, text, pause_after_seconds, shot_id)

The twist: nobody vanished. Evelyn did. The thing on the radio took her and wears her brother's voice to keep her;
the man outside is the real Daniel. "You are not alone" (every screen, and the siblings' three-knock code) is the rescue.
"""
TITLE = "THE LAST VOICE ON EARTH"

EVE = ("Evelyn, a 27-year-old adult woman with loose wavy black hair cut to her collarbones, natural realistic almond-shaped brown "
       "eyes of normal size, light olive skin, defined cheekbones, a small dark mole on her left cheek, "
       "wearing a long rust-red wool coat over a cream turtleneck sweater")
DAN = ("Daniel, a slim boyish 24-year-old man with short curly black hair, natural brown eyes, light olive skin, faint stubble, "
       "clean unbruised skin, wearing a navy blue rain jacket")
STYLE = ("Photorealistic 3D CGI render, next-generation AAA video game cinematic cutscene, Unreal Engine 5, realistic human "
         "proportions, realistic adult facial anatomy, detailed skin pores, subsurface scattering, strand-based hair, ray-traced global illumination, "
         "shallow depth of field, cinematic cold teal and amber colour grade, moody lighting, vertical film frame. ")

# for shots with no character: nothing about faces or skin, or the model adds a stranger
STYLE_ENV = ("Photorealistic 3D CGI environment render, next-generation AAA video game cinematic, Unreal Engine 5, detailed realistic "
             "materials, ray-traced global illumination, cinematic cold teal and amber colour grade, moody lighting, vertical film frame. ")
def full_prompt(k):
    """what we see comes first, look comes second"""
    p=SHOTS[k][0]; people="Evelyn" in p or "Daniel" in p or k=="3b"
    return p+" "+(STYLE if people else STYLE_ENV+"There are no people's faces anywhere in the picture.")

# shot_id: (prompt, camera move, atmosphere)
SHOTS = {
 # ---------------- EPISODE 1 - THE EMPTY WORLD
 "1a": (f"Extreme wide establishing shot, camera far away: a tiny lone woman with black hair in a long rust-red coat seen from behind, small in the frame, standing in the middle of a gigantic deserted city avenue between towering skyscrapers, dozens of abandoned cars with doors hanging open, papers drifting, cold morning mist, total emptiness.", "in", "fog"),
 "1b": (f"Wide shot of a small messy apartment bedroom at dawn: a woman has just woken and is sitting bolt upright in bed under rumpled grey blankets, listening nervously toward the window, no coat, she wears a plain grey t-shirt as sleepwear. The woman is "+EVE.replace("wearing a long rust-red wool coat over a cream turtleneck sweater","in a plain grey t-shirt")+".", "in", "dust"),
 "1c": ("Completely deserted cafe interior, empty chairs pulled out, steaming coffee cups abandoned on every table, a half-eaten croissant, coats left hanging on empty chairs, cold morning light through big windows, nobody there, still life of a vanished crowd.", "right", "dust"),
 "1d": (f"{EVE}, on an empty street holding up a smartphone, searching for signal, worried face, medium close-up.", "in", "fog"),
 "1e": ("Deserted electronics shop window at dusk on an empty street, filled with a wall of many television screens, each screen black with glowing white capital letters reading \"YOU ARE NOT ALONE\", white glow reflecting on the empty wet pavement.", "in", "glitch"),
 "1f": (f"Over-the-shoulder shot in a pitch-dark ransacked police station: a woman aims a flashlight, its bright beam hits an old metal emergency radio standing on a dusty desk in the centre of the frame, scattered case files, overturned chairs, police badge emblem on the wall. The woman, seen partly from behind at the edge of the frame, is {EVE}.", "in", "dust"),
 "1g": (f"{EVE}, sitting at a kitchen table at night in a dim apartment, leaning toward an old metal emergency radio with a glowing amber dial, exhausted.", "in", "dust"),
 "1h": (f"Extreme close-up of {EVE}, eyes suddenly wide with shock and hope, amber radio light on her face, dark background.", "in", "dust"),
 "1i": (f"Close-up of a wooden picture frame standing on a dusty shelf. Inside the frame is a printed photograph of two smiling siblings side by side, both faces fully visible: on the left {EVE}, on the right her 21-year-old brother with short curly black hair in a navy blue rain jacket. Dim room around the frame, dust on the glass.", "in", "dust"),
 "1j": ("Extreme close-up still life of an old metal emergency radio with a brightly glowing amber dial and speaker grille on a dark wooden kitchen table, needle trembling, thin dust in the air, pure darkness behind it, no people.", "in", "glitch"),
 "1k": (f"A terrified woman stands right beside a tall dark rain-streaked window at night, back pressed to the wall, eyes wide with fear, slowly turning to look out through the glass, cold blue light from outside on half of her face, old radio glowing amber in her hand. She is {EVE}.", "in", "rain"),
 "1l": ("High angle view looking down from an upper floor through a rain-streaked window onto a deserted wet street at night. Far below, one single small black human silhouette stands perfectly still in the cone of light of one streetlight, casting a long shadow. Empty road, dark buildings, no faces.", "in", "rain"),
 # ---------------- EPISODE 2 - THE VOICE
 "2a": ("Street level at night in heavy rain: the pure black silhouette of a man standing motionless under a streetlight in the middle distance, strongly backlit by mist, completely featureless black shape, long reflection on the wet empty road.", "in", "rain"),
 "2b": (f"High angle shot of a dark apartment: a woman crouches on the floor hiding directly below a window, hugging an old metal emergency radio with a glowing amber dial to her chest, looking up toward the window, terrified, streetlight stripes on the wall above her. She is {EVE}.", "in", "rain"),
 "2c": (f"{EVE}, pulling heavy curtains closed at night, the last strip of streetlight falling across her frightened face.", "in", "dust"),
 "2d": (f"{EVE}, sitting in darkness lit only by the amber dial of an old metal emergency radio in her hands, whispering to it, tears in her eyes, close-up.", "in", "dust"),
 "2e": ("A long dark apartment building hallway at night ending in an old rusted metal door standing slightly open, pure blackness behind it, one flickering ceiling light.", "in", "glitch"),
 "2f": (f"Full-length shot down a long dark apartment hallway: a woman stands still and small under a single ceiling light, dread on her face, darkness on both sides. She is {EVE}.", "in", "dust"),
 "2g": ("Close-up of two hands in rust-red wool coat sleeves turning an old metal emergency radio around, its rear battery compartment is open and completely empty with bare metal springs, amber glow leaking from the front, dark room, only the hands are visible.", "in", "dust"),
 "2h": (f"Close-up of {EVE}, backing away in the dark, staring down in horror at a glowing amber light below frame.", "out", "dust"),
 "2i": ("Low angle view of the inside of a closed wooden apartment front door in a dark hallway, chain lock fastened, bright cold light in the gap under the door broken by the shadow of two feet of someone standing outside, nobody inside.", "in", "dust"),
 "2j": (f"Tight close-up of {EVE}, holding her breath, looking sideways toward a door, a tear on her cheek, amber light on one side of her face and cold blue light on the other.", "in", "dust"),
 # ---------------- EPISODE 3 - DON'T OPEN THE DOOR
 "3a": (f"A woman stands close to the inside of an apartment front door with her palm flat against the wood, listening with her ear near the door, cold light shining from the gap under it, dark hallway. She is {EVE}.", "in", "dust"),
 "3b": ("Warm faded memory: a 9-year-old girl with wavy black hair and a 6-year-old curly-haired boy sitting on either side of a bedroom wall, the boy knocking on the wall, golden night-light glow.", "in", "gold"),
 "3c": (f"{EVE}, holding an old metal emergency radio close to her face in the dark, suspicious and brave, amber light.", "in", "dust"),
 "3d": ("An old metal emergency radio on a dark floor, its amber dial glowing red and flaring, black smoke-like shadow spreading out of the speaker grille across the floor.", "in", "glitch"),
 "3l": ("The radio on the hallway floor, black shadow creeping out of it toward her.", "in", "dust"),
 "3e": (f"Close-up of {EVE}, sudden realization, lifting her chin, wet eyes shining, white screen light on her face.", "in", "dust"),
 "3f": ("Dark empty living room at night, an old television glowing in the corner, its black screen shows large white capital letters reading \"YOU ARE NOT ALONE\", white light flooding across the empty sofa and floor.", "in", "glitch"),
 "3g": (f"Wide shot from behind: a woman in a long rust-red coat with black hair pulls open an apartment front door, brilliant warm golden light bursts in around her silhouette, black smoky darkness reaching for her from behind in the hallway.", "in", "gold"),
 "3h": (f"{DAN}, standing in an apartment doorway, soaked by rain, exhausted, crying with relief, warm bright light behind him, medium close-up.", "in", "gold"),
 "3i": ("A brick city wall covered edge to edge with hundreds of identical weathered paper posters, rain-stained and torn, each poster has the big printed word \"MISSING\" and a small photo of a woman with black hair and a red coat, one lit candle on the ground.", "out", "rain"),
 "3j": (f"Wide shot on a busy sunny city street full of walking people and yellow taxis: a sister and brother hug tightly in the centre of the crowd, crying with relief, warm morning sunlight. She is {EVE}. He is {DAN}.", "out", "gold"),
 "3k": ("An old metal emergency radio alone on a kitchen table in a dark empty apartment, its amber dial glowing on by itself, the front door standing wide open in the background with light outside, nobody there.", "in", "glitch"),
 # ---------------- SERIES COVER (shared by all parts; gives nothing away)
 "thumb": (f"Dramatic movie poster key art: waist-up shot of {EVE}, centred in the lower half of the frame, looking straight at the camera with wide frightened eyes, clutching an old metal emergency radio with a brightly glowing amber dial against her chest, amber light on her face. Behind her a tall rain-streaked apartment window at night with the black silhouette of a man standing right outside the glass, cold blue backlight, dark empty upper third of the frame, high contrast.", "in", "rain"),
}

SPOKEN = {'2d','3c','3e','3h'}   # shots where Evelyn's line is said aloud, so her lips move
EPISODES = {
 1: {"name": "The Empty World", "lines": [
  ("eve", "Every person on Earth is gone. Except me.", .5, "1a"),
  ("eve", "I woke up at seven. No traffic. No birds. Nothing.", .5, "1b"),
  ("eve", "The coffee was still warm. Nobody was there to drink it.", .5, "1c"),
  ("eve", "My phone had no signal. But every screen in the city was on.", .4, "1d"),
  ("eve", "And they all said the same thing. You are not alone.", .8, "1e"),
  ("eve", "I searched for four days. On the fifth, in the police station, I found a radio.", .5, "1f"),
  ("eve", "I carried it home. For hours, only static.", .9, "1g"),
  ("dan_radio", "Evie? It's Danny.", .8, "1h"),
  ("eve", "My little brother. He disappeared three years ago.", .5, "1i"),
  ("dan_radio", "Listen carefully. Whatever happens, do not look outside your window.", .7, "1j"),
  ("eve", "But I was already standing at the window.", .6, "1k"),
  ("eve", "And something in the street was looking straight at me.", 1.8, "1l"),
 ]},
 2: {"name": "The Voice", "lines": [
  ("eve", "There's a man in the street. He hasn't moved in an hour.", 1.3, "2a"),
  ("dan_radio", "They look like people, Evie. They're not. And they're searching for you.", 1.0, "2b"),
  ("eve", "So I did what my brother told me. Curtains closed. Lights out.", 1.1, "2c"),
  ("eve", "Danny, where have you been?", 1.5, "2d"),
  ("dan_radio", "Close. There's a door in your basement. I'm right behind it. Come to me.", 1.5, "2e"),
  ("eve", "I've lived here for six years. My building doesn't have a basement.", 1.5, "2f"),
  ("eve", "I turned the radio over. There were no batteries inside.", 1.7, "2g"),
  ("dan_radio", "Evie? Why did you stop talking?", 1.6, "2h"),
  ("eve", "Then, at my front door.", 2.4, "2i"),
  ("dan_whisper", "That's not me outside.", 2.6, "2j"),
 ]},
 3: {"name": "Don't Open the Door", "lines": [
  ("eve", "Three knocks.", .4, "3a"),
  ("eve", "When we were kids, that was our secret code.", .5, "3b"),
  ("eve", "So I asked the radio. Danny, what do three knocks mean?", 1.2, "3c"),
  ("dan_wrong", "It means, don't open the door.", .8, "3d"),
  ("eve", "Wrong. It means, you are not alone.", .8, "3e"),
  ("eve", "The message on every screen. It was never a threat. It was for me.", .6, "3f"),
  ("dan_wrong", "Stay. It's so quiet here without you.", .6, "3l"),
  ("eve", "I opened the door.", 1.2, "3g"),
  ("dan", "Three years, Evie. We've been looking for you for three years.", 1.1, "3h"),
  ("eve", "Danny never disappeared. Nobody did. I did.", .8, "3i"),
  ("eve", "I took his hand, and the whole world came back.", 1.3, "3j"),
  ("eve", "But behind me, the radio was still on. And now, it had my voice.", .8, "3k"),
  ("eve_radio", "Hello? If you can hear me, do not look outside.", 2.0, "3k"),
 ]},
}

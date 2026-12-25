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

# shot_id: (prompt, camera move, atmosphere)
SHOTS = {
 # ---------------- EPISODE 1 - THE EMPTY WORLD
 "1a": (f"Wide shot from behind: {EVE}, standing completely alone in the middle of a vast empty city avenue between tall buildings, abandoned cars with open doors, no other people, cold misty morning.", "in", "fog"),
 "1b": (f"{EVE}, sitting up in bed in a small apartment at dawn, listening, uneasy, pale window light.", "in", "dust"),
 "1c": ("Interior of an empty cafe, steaming coffee cups on every table, chairs pulled out, coats left on chairs, no people at all, cold morning light.", "right", "dust"),
 "1d": (f"{EVE}, on an empty street holding up a smartphone, searching for signal, worried face, medium close-up.", "in", "fog"),
 "1e": ("Row of many television screens in a dark electronics shop window at dusk on an empty street, every screen black with white glowing capital letters that read \"YOU ARE NOT ALONE\", reflections on wet pavement.", "in", "glitch"),
 "1f": (f"{EVE}, inside a dark abandoned police station, flashlight beam lighting an old metal military-style emergency radio on a desk, papers scattered on the floor.", "in", "dust"),
 "1g": (f"{EVE}, sitting at a kitchen table at night in a dim apartment, leaning toward an old metal emergency radio with a glowing amber dial, exhausted.", "in", "dust"),
 "1h": (f"Extreme close-up of {EVE}, eyes suddenly wide with shock and hope, amber radio light on her face, dark background.", "in", "dust"),
 "1i": (f"Close-up of a framed photograph on a shelf showing {EVE}, laughing beside a curly-haired 21-year-old young man in a navy blue jacket, dim light, dust on the glass.", "in", "dust"),
 "1j": ("Close-up of an old metal emergency radio with a glowing amber dial on a dark kitchen table, needle trembling, black background.", "in", "glitch"),
 "1k": (f"{EVE}, standing beside a tall apartment window at night, frozen, turning her head slowly toward the glass, half her face in shadow.", "in", "rain"),
 "1l": ("View from a high apartment window down to an empty rainy street at night: one lone dark human silhouette standing perfectly still under a single streetlight, face hidden in shadow, looking up at the camera.", "in", "rain"),
 # ---------------- EPISODE 2 - THE VOICE
 "2a": ("Street level at night in the rain: a dark human silhouette of a man standing motionless under a streetlight, backlit, face completely hidden in black shadow, water running off his shoulders.", "in", "rain"),
 "2b": (f"{EVE}, crouching on the floor below a window in a dark apartment, holding an old metal emergency radio against her chest, terrified.", "in", "rain"),
 "2c": (f"{EVE}, pulling heavy curtains closed at night, the last strip of streetlight falling across her frightened face.", "in", "dust"),
 "2d": (f"{EVE}, sitting in darkness lit only by the amber dial of an old metal emergency radio in her hands, whispering to it, tears in her eyes, close-up.", "in", "dust"),
 "2e": ("A long dark apartment building hallway at night ending in an old rusted metal door standing slightly open, pure blackness behind it, one flickering ceiling light.", "in", "glitch"),
 "2f": (f"{EVE}, standing in a dark hallway, face draining with dread, staring at something ahead, one light above her.", "in", "dust"),
 "2g": ("Close-up of two hands holding the back of an old metal emergency radio, its battery compartment open and completely empty, amber glow from the front, dark room.", "in", "dust"),
 "2h": (f"Close-up of {EVE}, backing away in the dark, staring down in horror at a glowing amber light below frame.", "out", "dust"),
 "2i": ("Inside view of an apartment front door in the dark with a chain lock, a thin line of cold light under the door with the shadow of two feet standing outside.", "in", "dust"),
 "2j": (f"Tight close-up of {EVE}, holding her breath, looking sideways toward a door, a tear on her cheek, amber light on one side of her face and cold blue light on the other.", "in", "dust"),
 # ---------------- EPISODE 3 - DON'T OPEN THE DOOR
 "3a": (f"{EVE}, her palm resting against the inside of an apartment front door, listening, cold light from under the door.", "in", "dust"),
 "3b": ("Warm faded memory: a 9-year-old girl with wavy black hair and a 6-year-old curly-haired boy sitting on either side of a bedroom wall, the boy knocking on the wall, golden night-light glow.", "in", "gold"),
 "3c": (f"{EVE}, holding an old metal emergency radio close to her face in the dark, suspicious and brave, amber light.", "in", "dust"),
 "3d": ("An old metal emergency radio on a dark floor, its amber dial glowing red and flaring, black smoke-like shadow spreading out of the speaker grille across the floor.", "in", "glitch"),
 "3e": (f"Close-up of {EVE}, sudden realization, lifting her chin, wet eyes shining, white screen light on her face.", "in", "dust"),
 "3f": ("A dark apartment with an old television glowing, screen black with white capital letters that read \"YOU ARE NOT ALONE\", light flooding across an empty room.", "in", "glitch"),
 "3g": (f"Rear view of {EVE}, pulling open an apartment front door, brilliant warm white light pouring in around her silhouette, darkness reaching from behind.", "in", "gold"),
 "3h": (f"{DAN}, standing in an apartment doorway, soaked by rain, exhausted, crying with relief, warm bright light behind him, medium close-up.", "in", "gold"),
 "3i": ("A wall covered with hundreds of weathered missing person posters, each with the photo of the same 27-year-old woman with wavy black collarbone-length hair, rain-stained paper, the large word \"MISSING\" on each.", "out", "rain"),
 "3j": (f"{EVE}, and {DAN}, hugging tightly on a busy city street in warm morning sunlight, crowds of people and traffic moving around them, she cries on his shoulder.", "out", "gold"),
 "3k": ("An old metal emergency radio alone on a kitchen table in a dark empty apartment, amber dial slowly glowing on, front door standing open in the background.", "in", "glitch"),
 # ---------------- SERIES COVER (shared by all parts; gives nothing away)
 "thumb": (f"Dramatic movie poster key art: waist-up shot of {EVE}, centred in the lower half of the frame, looking straight at the camera with wide frightened eyes, clutching an old metal emergency radio with a brightly glowing amber dial against her chest, amber light on her face. Behind her a tall rain-streaked apartment window at night with the black silhouette of a man standing right outside the glass, cold blue backlight, dark empty upper third of the frame, high contrast.", "in", "rain"),
}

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
  ("eve", "There's a man in the street. He hasn't moved in an hour.", .5, "2a"),
  ("dan_radio", "They look like people, Evie. They're not. And they're searching for you.", .5, "2b"),
  ("eve", "So I did what my brother told me. Curtains closed. Lights out.", .5, "2c"),
  ("eve", "Danny, where have you been?", .6, "2d"),
  ("dan_radio", "Close. There's a door in your basement. I'm right behind it. Come to me.", .7, "2e"),
  ("eve", "I've lived here for six years. My building doesn't have a basement.", .8, "2f"),
  ("eve", "I turned the radio over. There were no batteries inside.", .9, "2g"),
  ("dan_radio", "Evie? Why did you stop talking?", .9, "2h"),
  ("eve", "Then, at my front door.", 2.2, "2i"),
  ("dan_whisper", "That's not me outside.", 1.8, "2j"),
 ]},
 3: {"name": "Don't Open the Door", "lines": [
  ("eve", "Three knocks.", .4, "3a"),
  ("eve", "When we were kids, that was our secret code.", .5, "3b"),
  ("eve", "So I asked the radio. Danny, what do three knocks mean?", 1.2, "3c"),
  ("dan_wrong", "It means, don't open the door.", .8, "3d"),
  ("eve", "Wrong. It means, you are not alone.", .8, "3e"),
  ("eve", "The message on every screen. It was never a threat. It was for me.", .6, "3f"),
  ("dan_wrong", "Stay. It's so quiet here without you.", .6, "3d"),
  ("eve", "I opened the door.", .8, "3g"),
  ("dan", "Three years, Evie. We've been looking for you for three years.", .7, "3h"),
  ("eve", "Danny never disappeared. Nobody did. I did.", .8, "3i"),
  ("eve", "I took his hand, and the whole world came back.", .9, "3j"),
  ("eve", "But behind me, the radio was still on. And now, it had my voice.", .8, "3k"),
  ("eve_radio", "Hello? If you can hear me, do not look outside.", 2.0, "3k"),
 ]},
}

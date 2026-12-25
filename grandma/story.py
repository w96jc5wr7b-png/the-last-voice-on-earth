"""GRANDMA COUNTS FOUR - single source of truth for voice, scenes and edit.
line = (speaker, text, pause_after_seconds, shot_id)

The twist: the "Grandma" in the doorway is not Grandma. She died last winter, and Mom never told the children. The cold hand in
the bed is the real Grandma, lying beside them so the count is always four; the thing can only come in when it counts three.
Clues: the hand under the blanket wears a gold ring, the one at the door wears none; it never crosses the threshold when it counts
four; the portrait with the black ribbon hangs in the house from Part 1; there is always a shape beside Lily in the bed.
"""
TITLE = "GRANDMA COUNTS FOUR"
SLUG = "grandma_counts_four"
SPOKEN = {'2i', '2k'}          # shots where Lily's own line is said aloud
ONE = "One. Two. Three. Four."

# name: (Kokoro voice, reference text, speed, pitch ratio)
REFS = {
 'lily': ('af_heart', "I remember the rain that night. I remember the sound of it on the roof, and how quiet the house was. I kept telling myself that nothing was wrong. But something was wrong. It had been wrong for a very long time.", .77, 1.25),
 'gma': ('bf_emma', "Come inside, sweetheart, it is getting cold out there. I have made your favourite soup, and your bed is all ready. You know I would never let anything happen to you. Now be a good girl, and close your eyes.", .92, .88),
 'mom': ('af_sarah', "Hey, sweetheart, it's me. I need you to listen to me very carefully. I have been calling everyone we know, and nobody has seen you. Please, just tell me where you are, and I will come and get you.", .95, .98),
}
# speaker: exaggeration, cfg, temperature, reference
PARAMS = {
 'lily': (.5, .4, .65, 'lily'), 'slow': (.4, .5, .6, 'lily'),
 'gma': (.45, .4, .6, 'gma'), 'gma_count': (.35, .5, .55, 'gma'), 'gma_wrong': (.5, .4, .6, 'gma'),
 'gran_whisper': (.35, .5, .6, 'gma'), 'gran': (.6, .4, .6, 'gma'), 'mom_phone': (.8, .35, .7, 'mom'), 'mom_count': (.35, .5, .55, 'mom'), 'mom_far': (.7, .4, .65, 'mom'),
}
EPISODES = {
 1: {"name": "One, Two, Three, Four", "lines": [
  ("lily", "Every night, Grandma counts us.", .5, "1a"),
  ("gma_count", ONE, .7, "1b"),
  ("lily", "But there are only three of us.", .9, "1c"),
  ("lily", "Mom said Grandma was too sick for visitors.", .3, "1d"),
  ("lily", "Then, on the last day of school, she was waiting at the gate.", .6, "1d"),
  ("lily", "She took us to her old house, far away from everyone.", .5, "1e"),
  ("lily", "Me, Sam, and little Ben. All in one big bed.", .5, "1f"),
  ("lily", "Every night, she stopped at the door. She never came in.", .8, "1g"),
  ("lily", "And every night, under the blanket, a cold hand held mine.", .6, "1h"),
  ("lily", "I thought it was Ben.", .7, "1h"),
  ("lily", "But Ben was asleep on the other side of the bed.", .8, "1i"),
  ("lily", "So I lifted the blanket, and I counted the feet.", .6, "1j"),
  ("feet", "Two. Four. Six.", 1.0, "1k"),
  ("feet", "Eight.", 1.9, "1k"),
 ]},
 2: {"name": "Something in the Bed", "lines": [
  ("lily", "Three children in the bed. Eight feet.", .7, "2a"),
  ("lily", "In the morning, I told Grandma.", .5, "2b"),
  ("gma", "Something is sleeping in your bed, Lily. Push it out for me. Then I can come in.", .9, "2c"),
  ("lily", "She never ate. She only watched us eat.", .6, "2d"),
  ("lily", "And every mirror in the house was covered.", .8, "2e"),
  ("lily", "That night, the cold hand squeezed mine. And it whispered.", .7, "2f"),
  ("gran_whisper", "Don't let her count three.", 1.1, "2g"),
  ("lily", "Then, downstairs, the old phone rang. The one with no wire.", .7, "2h"),
  ("mom_phone", "Lily? Where are you? Everyone is looking for you!", .5, "2i"),
  ("lily", "We're at Grandma's house, Mom.", 1.1, "2i"),
  ("mom_phone", "Lily, Grandma died last winter.", 1.6, "2j"),
  ("gma_wrong", "Who are you talking to, sweetheart?", 2.0, "2k"),
 ]},
 3: {"name": "Don't Let Her Count Three", "lines": [
  ("lily", "I ran back to bed, and I pulled the blanket over us.", .5, "3a"),
  ("lily", "Then the door opened.", .9, "3b"),
  ("gma_count", "One. Two. Three.", 1.3, "3c"),
  ("lily", "This time, there was no four.", .8, "3d"),
  ("gma_wrong", "Only three. Now I can come in.", 1.0, "3e"),
  ("lily", "Then a cold hand took mine.", .7, "3f"),
  ("gran", "Four!", 1.0, "3g"),
  ("lily", "It was Grandma. The real one. She had slept beside us every night, to keep that thing out.", .6, "3h"),
  ("gran", "Run, my darlings. Run!", .5, "3i"),
  ("lily", "We ran until we saw Mom's headlights.", .8, "3j"),
  ("lily", "Now we're home. And Mom checks on us every night.", .6, "3k"),
  ("mom_count", ONE, .8, "3l"),
  ("lily", "Four. I smiled. Grandma was still with us.", .9, "3m"),
  ("mom_far", "Lily? Who's up there with you?", 1.1, "3n"),
  ("silent", "", 2.3, "3o"),
 ]},
}
# single words read badly on their own, so the feet are counted in one take and cut apart by edit.py
EXTRA = {9: {"lines": [("slow", "Two. Four. Six. Eight.", 0, "")]}}

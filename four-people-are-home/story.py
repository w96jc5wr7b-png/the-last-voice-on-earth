"""FOUR PEOPLE ARE HOME - single source of truth for voice, timing and captions.
line = (speaker, text, pause_after_seconds, shot_id)

The twist (part 3): Ava is the one who is not human, and she is more than a robot: she IS the house. Dad gave the home system a body
so Theo would have a big sister. The voice that says good night is her own, and it never counts itself.
Clues planted from part 1: the house and Ava share one voice actor (only the speaker effect differs), Ava's plate stays full,
she sleeps in the same yellow hoodie, her eyes are the colour of the panel, lights flicker when she is upset, doors open before she touches them.
"""
TITLE = "FOUR PEOPLE ARE HOME"
SLUG = "four_people"
NARRATOR = "ava"
LEAD = {"2g": 1.15, "3m": .55}              # seconds a shot runs in silence before its first word
SPOKEN = set()                 # shots in which the narrator's line is said aloud, so her lips move
EPISODES = {
 1: {"name": "The Count", "lines": [
  ("ava", "There are five people in my family.", .35, "1a"),
  ("ava", "But every night, our house only counts four.", .75, "1b"),
  ("house", "Good night. Four people are home.", .7, "1b"),
  ("ava", "Dad. Mom. Grandma. My little brother, Theo. And me.", .7, "1c"),
  ("ava", "I asked Dad about it.", .35, "1d"),
  ("dad", "It's just a broken sensor, sweetheart.", .8, "1d"),
  ("ava", "But he wouldn't look at me when he said it.", .5, "1d"),
  ("ava", "So I asked again, at dinner.", 1.0, "1e"),
  ("ava", "Nobody answered. Nobody even moved.", .9, "1f"),
  ("ava", "That night, I waited for it to count.", .7, "1g"),
  ("house", "Good night. Four people are home.", .8, "1g"),
  ("ava", "Then I heard whispering in the hallway.", .8, "1h"),
  ("ava", "It was Theo. He was talking to the wall.", .8, "1i"),
  ("theo_whisper", "Please don't tell her.", 1.1, "1j"),
  ("house_low", "I won't, Theo.", 2.3, "1k"),
 ]},
 2: {"name": "One of Us", "lines": [
  ("ava", "My brother was keeping a secret with our house.", .4, "2a"),
  ("ava", "So on Saturday, I did a test. I sent them outside, one by one.", .7, "2b"),
  ("ava", "Grandma.", .85, "2c"),
  ("house", "Three people are home.", .6, "2c"),
  ("ava", "Mom.", .85, "2d"),
  ("house", "Two people are home.", .6, "2d"),
  ("ava", "And Dad.", 1.5, "2e"),
  ("ava", "Now it was only me and Theo. That's two people.", 1.9, "2f"),
  ("house", "One person is home.", 1.6, "2g"),
  ("ava", "One of us was not a person.", 1.3, "2h"),
  ("ava", "I thought about Theo. Awake every night. Whispering to the walls.", .7, "2i"),
  ("theo", "You weren't supposed to count, Ava.", 2.5, "2j"),
 ]},
 3: {"name": "Good Night, Ava", "lines": [
  ("ava", "I ran to the garage and locked the door.", .5, "3a"),
  ("ava", "I found a box of old photos. Theo as a baby. Theo at three. Theo at six.", .6, "3b"),
  ("ava", "He grew up in every picture. I never changed.", 1.1, "3c"),
  ("ava", "The same face. The same yellow hoodie. For eight years.", .9, "3d"),
  ("ava", "Theo was never the one the house didn't count.", .8, "3e"),
  ("dad", "He was so lonely, Ava. So I gave the house a body.", 1.0, "3f"),
  ("ava", "The voice that says good night. It was always mine.", 1.0, "3g"),
  ("ava", "The house wasn't ignoring me. It just never counts itself.", 1.0, "3h"),
  ("theo", "I didn't want you to be sad.", .9, "3i"),
  ("ava", "So that night, I said it myself.", .5, "3j"),
  ("ava_house", "Good night. Five people are home.", 1.4, "3k"),
  ("ava", "And then I felt the attic door open.", 1.5, "3l"),
  ("ava_house", "Six.", 2.9, "3m"),
 ]},
}

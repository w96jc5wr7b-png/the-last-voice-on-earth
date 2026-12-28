"""WHAT IF YOU COULD VISIT YOUR ALTERNATE LIVES? One-off STORYVOID short. line = (speaker, text, pause_after_seconds, shot_id)

Shape: the power is wonderful first (a-g2), the cost comes second (h-l), then everyone's regret (m-q), then the choice and the question.
Planted in shot b, paid off in k, l and r: the call from Dad.
"""
TITLE = "WHAT IF YOU COULD VISIT YOUR ALTERNATE LIVES?"
REFS = {'me': ('am_michael', "I remember that night. I remember how quiet it was, and I kept thinking about everything I could have done differently. And then I found something. Something I still can't explain. You wouldn't believe me if I told you.", .95, 1),
        'up': ('am_michael', "Oh my God, you guys, you will not believe this! I opened that door, and there it was! The most amazing thing I have ever seen in my entire life! Come on, come on, let's go! This is going to be incredible!", 1.12, 1)}
VOICES = {'me': (.6, .4, .65, 'me'), 'rich': (.8, .35, .7, 'me'), 'star': (.45, .45, .65, 'me'), 'hub': (.4, .5, .6, 'me'), 'sad': (.35, .5, .6, 'me'), 'up': (.85, .3, .75, 'up')}
EPISODES = {
 7: {"name": "Alternate Lives", "voice": {i: 'up' for i in (*range(4), *range(5, 10))}, "lines": [      # same narrator, but wide awake for the hook and the wish half
  ("me", "What if you could visit every life you never lived?", .45, "a"),
  ("me", "Last night, I ignored my dad's call. Again.", .4, "b"),
  ("me", "Then I found a key. And it turned my closet into a door.", .7, "b2"),
  ("me", "Behind the first door, I was rich.", .6, "c"),
  ("rich", "Take the red one! I have nine.", .35, "c2"),
  ("me", "Best drive of my life.", 1.1, "d"),
  ("me", "Behind the second door, I was famous. Fifty thousand people, screaming my name.", .9, "e"),
  ("me", "Behind the third, I had married Maya. The one I let get away.", .9, "f"),
  ("me", "I couldn't stop. One night, I was a pilot.", .7, "g1"),
  ("me", "The next, I was walking on the moon.", 1.2, "g2"),
  ("me", "Then I came home. And my real life looked so small.", .8, "h"),
  ("me", "So I went looking for the perfect one. The me who had the money, the fame, and Maya.", .5, "i"),
  ("me", "I found him sitting alone, in the dark.", 1.1, "j"),
  ("sad", "Is Dad still alive, where you live?", 1.5, "k"),
  ("sad", "I was too busy to pick up. Now I'd trade all of it, for one more call.", .9, "l"),
  ("me", "So I went back, and asked the others what they regret.", .4, "m"),
  ("rich", "Nobody ever calls me, unless they want something.", .5, "n"),
  ("star", "Everyone knows my name. Nobody knows me.", .5, "o"),
  ("hub", "I gave up my music. I still hear it.", .7, "p"),
  ("me", "Every one of them was missing something. And some of them were missing my life.", .9, "q"),
  ("me", "So I went home. And this time, I picked up.", .5, "r"),
  ("me", "Hey, Dad.", 1.0, "r"),
  ("me", "If you could see every life you could have lived, would you still be happy with the one you chose?", 2.2, "s"),
 ]},
}

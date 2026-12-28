"""WHAT IF YOU COULD BECOME INVISIBLE? - the script. The scenes are in blocky/partinvisible.js.

First half: the power is amazing (warm, bright, free). The turn comes in the cafe, when the secret he overhears is about him.
Second half: what it costs (colder, quieter), and he fades a little more in every scene until the bench is empty.
"""
TITLE = "What If You Could Become Invisible?"
TURN = "06"          # the shot where wonder becomes loneliness
# text, pause after it in seconds, shot
LINES = [
 ("What if you could become invisible?", .55, "01"),
 ("One morning, you look in the mirror. And nobody is there.", 1.5, "02"),
 ("You step outside, and not one person looks up. That's when you realize. You can go anywhere.", .6, "03"),
 ("A museum, after closing time. All yours.", 1.0, "04"),
 ("First class. No ticket.", .7, "04b"),
 ("The biggest stage in the world, and no one to stop you.", 1.0, "05"),
 ("You can even be someone's little miracle.", 1.0, "05b"),
 ("You have never felt so free.", 1.7, "05c"),
 ("You hear every secret people would never say in front of you. Until one of them is about you.", 1.2, "06"),
 ("Then the days pass. And your phone never rings.", 1.7, "07"),
 ("Nobody is even looking for you.", 1.0, "07b"),
 ("So you go home, to surprise your family.", 1.0, "08"),
 ("You say their names. You're standing right there.", 1.3, "09"),
 ("But your own mother looks straight past you.", 1.9, "10"),
 ("You can watch everyone in the world. And no one can see that you exist.", 1.0, "11"),
 ("So, would you choose to be invisible,", .5, "11b"),
 ("if it meant nobody could ever see you again?", 2.9, "12"),
]

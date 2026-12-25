"""What moves in every shot. Each prompt names the character's action first, then the background."""
# fast turns smear faces, so everything is asked to move slowly
LOOK="Photorealistic cinematic film scene, sharp high-definition detail, steady tripod camera, slow subtle natural movement, stable face, consistent anatomy. "
MOTION={
'1a':"Seen from behind, the woman in the red coat walks slowly forward down the middle of the deserted avenue, looking left and right, her coat and hair moving in the wind. Papers blow across the road, mist drifts between the towers, car doors sway. Slow camera follow.",
'1b':"The woman sits up in bed, breathing, blinks, slowly turns her head toward the window and listens, worried. Curtains move in the breeze, morning light shifts, dust floats.",
'1c':"Empty cafe with no people. Steam rises and curls from the coffee cups, a hanging lamp sways gently, a coat sways on a chair, light shifts through the window. Slow camera glide forward.",
'1d':"The woman looks at her phone, taps it, lifts it higher to search for signal, looks up and around the empty street, frowning with growing worry. Wind moves her hair and coat, mist drifts behind her.",
'1e':"The television screens flicker and flash, their white glow pulses on the wet street, light rain falls into puddles making ripples. Nobody is there. Slow camera push toward the screens.",
'1f':"The woman moves the flashlight beam slowly across the dark police station, steps closer to the desk and reaches toward the old radio, curious and nervous. The beam sweeps, dust floats in the light, papers flutter.",
'1g':"The woman sits at the kitchen table turning the radio dial with her fingers, listens closely, sighs, rubs her tired eyes. The amber dial flickers, shadows move on the wall.",
'1h':"The woman freezes, her eyes widen, she gasps and slowly leans closer, tears forming, her lips tremble with hope. Amber light flickers across her face.",
'1i':"The camera moves slowly closer to the framed photograph on the shelf, a passing light glides across the dusty glass, dust floats in the air. The picture inside the frame stays still.",
'1j':"The radio dial needle trembles and swings, the amber light pulses with each word, the speaker vibrates, dust jumps on the table. Slow camera push in.",
'1k':"The frightened woman by the rainy window breathes heavily, blinks, slowly turns her head toward the glass, her eyes widen in fear, her lips tremble. Rain runs down the window, the amber radio light flickers on her hands, her hair moves gently.",
'1l':"Far below under the streetlight the dark silhouette of a man slowly raises his head and looks up toward the camera, then takes one step forward. Heavy rain falls, water flows on the street, the streetlight flickers.",
'2a':"The black silhouette of the man stands in heavy rain under the streetlight, breathing slowly, then tilts his head. Rain pours, mist drifts, the light flickers, puddles ripple.",
'2b':"The woman crouches below the window hugging the glowing radio, breathing fast, looks up at the window, ducks lower and holds the radio tighter. Rain shadows run across the wall.",
'2c':"The woman pulls the heavy curtains closed quickly with both hands, the strip of light narrows across her frightened face, the fabric sways.",
'2d':"The woman whispers into the glowing radio, lips moving, tears in her eyes, she waits and listens for an answer, blinking. The amber dial flickers on her face.",
'2e':"Empty dark hallway with no people. The old metal door at the end slowly creaks open wider onto blackness, the ceiling light flickers, dust falls.",
'2f':"The woman stands in the hallway, slowly shakes her head and takes a step back, staring ahead with dread. The ceiling light flickers above her.",
'2g':"The hands turn the old radio around and fingers touch the empty battery compartment, trembling. The amber glow pulses.",
'2h':"The woman stares down in horror and backs away slowly, breathing fast, her hand rising to her mouth. The amber glow below flickers.",
'2i':"The closed front door shakes slightly with each knock, the chain lock rattles, the shadow of two feet shifts in the bright gap under the door, dust falls.",
'2j':"The woman holds her breath, her eyes move slowly toward the door, a tear rolls down her cheek, her lips tremble. The amber light flickers.",
'3a':"The woman presses her palm against the door and leans her ear close, listening, eyes moving, breathing softly. Light flickers under the door.",
'3b':"The little boy knocks three times on the wall and smiles, the little girl on the other side listens, laughs and knocks back. The warm night-light glows, soft dust floats.",
'3c':"The woman lifts the glowing radio close to her face and speaks to it firmly, lips moving, then narrows her eyes and waits. The amber light flickers.",
'3d':"The radio dial flares red, black smoke pours out of the speaker and spreads across the floor like reaching fingers, the light pulses violently.",
'3e':"The woman's eyes widen in realization, she takes a breath, lifts her chin and speaks with courage, a tear rolling down. White light grows brighter on her face.",
'3f':"The old television flickers and glows brighter, white light floods the empty dark room, dust floats, the curtains move.",
'3g':"The woman pulls the door wide open, brilliant golden light bursts in, wind blows her hair and red coat, black smoke behind her is pushed back.",
'3h':"The young man, soaked with rain, cries with relief, breathes heavily, speaks to someone in front of him and reaches out his hand. Rain drips from his hair, warm light glows behind him.",
'3i':"The wall of paper posters flutters in the wind, one poster tears loose, the candle flame flickers, light rain falls. Slow camera pull back.",
'3j':"The sister and brother hug tightly, she cries and closes her eyes, he strokes her hair. Crowds of people walk past, cars drive by, sunlight flickers between them.",
'3k':"Empty kitchen with no people. The old radio switches on by itself, the amber dial glows brighter and the needle swings, the open door in the background slowly sways. Slow camera push in.",
}
def shot_frames(ep,work):
    """frames each shot needs (24 fps) from the recorded lines, as 4n+1; long shots are capped and eased in the edit"""
    import story,soundfile as sf; d={}
    for i,(sp,tx,pa,sh) in enumerate(story.EPISODES[ep]['lines']): d[sh]=max(d.get(sh,0),0)+sf.info(f'{work}/vo/e{ep}_{i:02d}.wav').duration+pa
    return {k:min(97,max(49,(int((v+.3)*24)+6+3)//4*4+1)) for k,v in d.items()}

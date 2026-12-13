Raya's Garden Day: voices kit for ElevenLabs
=============================================

This folder makes all 904 spoken lines of the game (the garden and the
dollhouse) with ElevenLabs, using your own account. It needs only Python 3, with nothing to install. Your API key stays in
your terminal; the script never saves it anywhere.

All 904 lines come to about 15,600 characters. If you already made the
garden lines, "all" makes only the new ones (the dollhouse, plus Joylina's
"minus" lines), about 7,400 characters; "python3 make_voices.py count" shows
exactly what is left. The free plan gives 10,000 credits a month. If credits run
out, the script stops, keeps everything it made, and carries on next time.

Steps
-----
1. Unzip this folder and open a terminal in it.
2. Set your key for this terminal only:
     macOS / Linux:  export ELEVENLABS_API_KEY=your_key_here
     Windows:        set ELEVENLABS_API_KEY=your_key_here
3. Try one line per character first (about 140 characters):
     python3 make_voices.py sample
   Listen to the files in the samples folder. Check that "Raya" sounds like "Rai-a".
   "sample story" remakes just the narrator's test line (about 40 characters).
4. Not happy with a voice? Open make_voices.py and change the top settings:
     VOICES    a voice ID or voice name for each character
               ("python3 make_voices.py voices" lists what your account has,
               including any voice you make in ElevenLabs' Voice Design)
     MODEL     eleven_multilingual_v2 by default; eleven_v4 is newer and
               more expressive at the same price
     SPEED     speaking speed per character (narrator now 0.9, a bit slower)
     RAYA_SAY  how "Raya" is spelled for the voice (now "Rye-uh")
     PITCH_UP  how much higher a character is played (Joylina, Pip, Sprinkles,
               Lulu, Coral); changing it needs no remaking, only step 7
   Then run sample again.
5. Make every line:
     python3 make_voices.py all
   It skips lines already made, so it's safe to run again after a stop.
6. To remake a few lines, use their ids from lines.json:
     python3 make_voices.py redo raya-007 mama-048
   or every line of one character:
     python3 make_voices.py redo story
   or the spelled words with the letter A:
     python3 make_voices.py redo letter-a
   or every line that says Raya's name:
     python3 make_voices.py redo raya-name
   You can put several on one line: redo raya-name letter-a

Putting the voices into the game
--------------------------------
7. Run:
     python3 make_voices.py game
   This writes Rayas-Garden-Day.html in this folder, with all your new audio
   inside it. Open it in a browser; it works with no internet. No key needed.
   Any line you haven't made yet keeps its old voice.
   Some characters' clips play a little faster, which makes them higher and
   younger (Joylina about 19% faster). To change that, edit PITCH_UP at the top
   of make_voices.py (in semitones, 0 turns it off) and run "game" again.

Renaming the dollhouse friends
------------------------------
Their names are in Rayas-Garden-Day.html (search for "Dollhouse friends").
A renamed friend's name shows in the game, but lines that say the old name are
spoken by the computer voice until they are remade.
8. If you'd like Claude to publish it or keep improving it, attach
   Rayas-Garden-Day.html in the chat. Nothing needs to be sent back otherwise.

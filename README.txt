Raya's Garden Day: voices kit for ElevenLabs
=============================================

This folder makes all 1,320 spoken lines of the game (the garden, the
dollhouse and Doozie's Doghouse) with ElevenLabs, using your own account. It needs only Python 3, with nothing to install. Your API key stays in
your terminal; the script never saves it anywhere.

1,320 lines come to about 25,000 characters. If you already made earlier
lines, "all" makes only the new ones (Doozie's Doghouse: Doozie, Puggie Paws,
CreamPup, BoxPup and DreamPup, with the cupcake baking game, the draw-along
easel and the rhyming game), and "python3 make_voices.py count" shows exactly
what is left. The free plan gives 10,000 credits a month. If credits run out, the script stops, keeps
everything it made, and carries on next time.

Steps
-----
1. Unzip this folder and open a terminal in it.
2. Set your key for this terminal only:
     macOS / Linux:  export ELEVENLABS_API_KEY=your_key_here
     Windows:        set ELEVENLABS_API_KEY=your_key_here
3. Try one line per character first (about 140 characters):
     python3 make_voices.py sample
   Listen to the files in the samples folder. Check that "Raya" sounds like "Rye-uh" with no pause in the middle.
   "sample story" remakes just the narrator's test line (about 40 characters).
4. Not happy with a voice? Open make_voices.py and change the top settings:
     VOICES    a voice ID or voice name for each character
               ("python3 make_voices.py voices" lists what your account has,
               including any voice you make in ElevenLabs' Voice Design)
     MODEL     eleven_multilingual_v2 by default; eleven_v4 is newer and
               more expressive at the same price
     SPEED     speaking speed per character (narrator now 0.9, a bit slower)
     RAYA_PICK which way of writing "Raya" the voices get (A to E in
               RAYA_WAYS). Default A writes it "Rye-uh", which the voices read
               as RYE-uh; the narrator uses D (a phoneme tag) because it says
               "Rye-uh" as "rai-oh". If any voice still sounds wrong, run
                 python3 make_voices.py name
               (about 1,200 characters for all 9 voices; "name story" tests one),
               listen to samples/raya-name, then set RAYA_PICK to the best
               letter (or e.g. RAYA_PICK = {'joylina': 'B'} for one voice) and
               run: python3 make_voices.py redo raya-name
     PITCH_UP  how much higher a character is played (Joylina, Pandy, MerCat,
               Cakey, Kitty Fairy, Pillow Cat and the doghouse pups); changing
               it needs no remaking, only step 7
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
   or every line that says Raya's name (remakes these if the spelling for
   "Raya" changes):
     python3 make_voices.py redo raya-name
   or every line whose old audio says different words or an old spelling:
     python3 make_voices.py redo stale
   You can put several on one line: redo raya-name stale letter-a

Putting the voices into the game
--------------------------------
7. Run:
     python3 make_voices.py game
   This writes Rayas-Garden-Day.html in this folder, with all your new audio
   inside it. Open it in a browser; it works with no internet. No key needed.
   Any line you haven't made yet uses the computer voice.
   The script also keeps audio_texts.json, a note of which words each recording
   says (including how "Raya" was spelled for the voice), so an old clip with a
   removed name or old pronunciation is never played by mistake.
   Some characters' clips play a little faster, which makes them higher and
   younger (Joylina about 19% faster). To change that, edit PITCH_UP at the top
   of make_voices.py (in semitones, 0 turns it off) and run "game" again.
8. If you'd like Claude to publish it or keep improving it, attach
   Rayas-Garden-Day.html in the chat. Nothing needs to be sent back otherwise.

Playing on an iPad (PWA)
------------------------
The game can be installed on the iPad Home Screen like an app. Installing
needs the game hosted on an HTTPS website (for example GitHub Pages,
Cloudflare Pages or Netlify); opening Rayas-Garden-Day.html straight from
Files still works, but the Home Screen install and offline cache need a web
address.

Upload these items together, keeping the folders as they are:
  index.html
  Rayas-Garden-Day.html
  manifest.webmanifest
  sw.js
  icons/  (the four PNG files inside)

Then, on the iPad:
1. Open the web address in Safari.
2. Tap Share > Add to Home Screen.
3. Open the new "Raya's Garden" icon. It starts full screen in landscape and
   works offline after the first load.

Whenever you rebuild with "python3 make_voices.py game", upload the new
Rayas-Garden-Day.html and sw.js together. The script puts a new version in
sw.js so the installed app refreshes its offline copy.

Dollhouse friends
-----------------
The dollhouse friends are modeled on characters from Gabby's Dollhouse and are
named after them in the game: Gabby (🎀), CatRat (✨), Pandy Paws (🐼),
MerCat (🐚), Cakey Cat (🧁), Kitty Fairy (🧚) and Pillow Cat (🌈). Their names
show in speech bubbles, puzzle headers and above their heads, and in lines.json
their voice ids are gabby, catrat, pandy, mercat, cakey, kittyfairy and
pillowcat (line ids start with those names too). The existing voices for the
'pandy' and 'catrat' slots were swapped between the two characters without
re-recording: the 'pandy' slot now belongs to CatRat and the 'catrat' slot to
Pandy Paws (see WHO and CREATURES in game-template.html).
If you change a character's name or words, old audio is never played by mistake:
the game uses the computer voice for those lines until you remake them.
Run "python3 make_voices.py redo stale" with your key to remake them in their
own voices.

Doghouse friends
----------------
Through the garden door is Doozie's Doghouse, home of Doozie, Puggie Paws,
CreamPup, BoxPup and DreamPup. In lines.json their voice ids are doozie,
puggie, creampup, boxpup and dreampup (line ids start with those names too).
CreamPup and BoxPup share the Alice voice, and DreamPup uses Freya, played a
little higher. The doghouse voices mostly use the D spelling of "Raya",
while Doozie and BoxPup use the plain "Rye-uh" spelling (see RAYA_PICK) so
her name sounds the same as in the rest of the game.
Visit Puggie Paws for Patterns, BoxPup for Shapes, CreamPup for More or
Less (and cupcakes in the kitchen) and DreamPup in the starry Sweet Dream
Zone for Rhyming. Patterns shows picture patterns: easy is an alternating
AB pattern, and harder adds AAB, ABB, ABC, AABB and ABAC patterns. BoxPup
also keeps a magic draw-along easel in the craft corner: trace the sparkly
dots and the picture appears. Easy pictures have a few simple lines and a
wide tracing path; harder pictures have more lines and need a tidier
finger. Finish a picture to earn a star, once a day. Talk to all five
friends to start the Pawty. Every puzzle friend asks two questions before
Raya goes back to exploring.

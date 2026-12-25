# 🎄 Christmas Night

A looping winter wonderland greeting card painted with Python and displayed in HTML. A glowing evergreen, snowy alpine village, crescent moon, presents and drifting snow fill the scene.

Santa flies out from behind the tree, reaches into his sack and delivers a gift. The card also includes a live Christmas countdown and a five-question Christmas quiz.

![Christmas Night scene](christmas-night-still.png)

## Open the card

From the project folder, run the following command to open the card and enable personalized wishes.

```text
python christmas_server.py
```

The project opens on **Christmas Countdown**. From there, choose **Christmas Quiz** or **Christmas Night** at any time. The quiz also links directly to Christmas Night.

Enter a name and select **Send Christmas Wish**. Use the audio player's play and pause controls for the looping Christmas bell instrumental. The server prints its local address and stops with Ctrl+C.

Watch the scene for Santa's flight and gift delivery. Open **Christmas Countdown** or **Christmas Quiz** below the card. The countdown updates every second using the computer's local time. The quiz gives feedback and a final score.

The included animated images and music work offline. Gifts float gently with warm halos. The page selects a portrait composition on narrow screens. Use the **View the still scene** link if you prefer a motion-free view. Opening `index.html` directly goes to the countdown, but the live countdown, quiz and wishes require the Python server.

## Generate the animation

Install Python 3.10 or newer and Pillow, then run these commands from the project folder.

```text
python -m pip install Pillow
python paint_night.py
```

The script creates the two animated WebP images, the still PNG and the bell soundtrack in the same folder. Encoding may take a minute or two. The artwork and music are generated locally without downloaded assets. Available system fonts may slightly change the lettering. To regenerate only the music, run `python make_music.py`.

## Project files

| File | Purpose |
| --- | --- |
| `index.html` | Entry point that opens the countdown |
| `christmas-night.html` | Displays the card and selects the mobile composition |
| `paint_night.py` | Paints the landscape and animates snow, lights and sparkles |
| `christmas_server.py` | Serves the card and creates personalized wishes |
| `make_music.py` | Synthesizes the bell arrangement |
| `santa_scene.py` | Draws Santa and animates his flight and gift delivery |
| `countdown.html` | Countdown page |
| `quiz.html` | Christmas quiz page |
| `christmas_quiz.py` | Countdown and quiz logic |
| `winter-postcard.png` | Illustration for the activity pages |
| `christmas-bells.wav` | Looping instrumental of We Wish You a Merry Christmas |
| `christmas-night.webp` | Landscape animation |
| `christmas-night-portrait.webp` | Mobile animation |
| `christmas-night-still.png` | Still image for previews and sharing |

The pages contain no CSS or JavaScript. Python and Pillow generate the animated WebP images, which the browser plays automatically. The countdown uses HTML refresh and the quiz uses ordinary HTML forms.

## Share on GitHub

Upload the files in this folder to a repository. GitHub Pages can display the animation and play the music, but wishes, the live countdown and quiz require a running Python server. For the full experience, run `python christmas_server.py` locally. Keep the media files alongside the HTML file.

## LinkedIn caption

🎄 I created Christmas Night, a magical winter greeting card built with Python and HTML. Python paints the snowy village and brings the tree lights and snowfall to life. Happy Christmas! ✨

#Christmas #Python #HTML #STEM #CreativeCoding

Add your team's LinkedIn mentions when posting.

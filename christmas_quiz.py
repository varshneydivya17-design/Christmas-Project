"""Server-rendered Christmas countdown and quiz."""

from datetime import datetime
from html import escape
import math

QUESTIONS = [
    ("On which date is Christmas Day?", ["December 24", "December 25", "December 31"], 1,
     "Christmas Day is December 25."),
    ("What does Santa traditionally ride?", ["A sleigh", "A bicycle", "A train"], 0,
     "Santa's sleigh is traditionally pulled by reindeer."),
    ("What color is the berry of a traditional holly plant?", ["Blue", "Yellow", "Red"], 2,
     "Holly is known for its red berries and green leaves."),
    ("How many sides does a typical snow crystal have?", ["Four", "Six", "Eight"], 1,
     "Snow crystals usually have sixfold symmetry."),
    ("Which carol begins with a wish for a merry Christmas?", 
     ["We Wish You a Merry Christmas", "Jingle Bells", "Silent Night"], 0,
     "The traditional carol starts with its title."),
]


def countdown_content(now=None):
    now = now or datetime.now()
    target = datetime(now.year, 12, 25)
    if now >= target:
        target = datetime(now.year + 1, 12, 25)
    seconds = max(0, math.ceil(target.timestamp() - now.timestamp()))
    days, seconds = divmod(seconds, 86400)
    hours, seconds = divmod(seconds, 3600)
    minutes, seconds = divmod(seconds, 60)
    celebration = "<h2>🎅 Christmas is here! 🎁</h2>" if (now.month, now.day) == (12, 25) else ""
    return (celebration + f"<h2>Until Christmas {target.year}</h2>"
            "<table border=\"1\" cellpadding=\"12\" cellspacing=\"4\">"
            "<tr><th>Days</th><th>Hours</th><th>Minutes</th><th>Seconds</th></tr>"
            f"<tr><td>{days}</td><td>{hours:02}</td><td>{minutes:02}</td><td>{seconds:02}</td></tr>"
            "</table>")


def quiz_content(values):
    raw = values.get("answers", [""])[0]
    try:
        answers = [int(a) for a in raw.split(",")] if raw else []
        if len(answers) > len(QUESTIONS) or any(a not in range(3) for a in answers):
            raise ValueError
        choice = int(values["choice"][0]) if "choice" in values else None
        if choice is not None and (choice not in range(3) or len(answers) >= len(QUESTIONS)):
            raise ValueError
    except (ValueError, IndexError):
        return '<p>Invalid quiz answer. <a href="quiz.html">Start again</a></p>'

    if choice is not None:
        question, options, correct, explanation = QUESTIONS[len(answers)]
        answers.append(choice)
        feedback = "✅ Correct!" if choice == correct else "❄️ Not quite!"
        next_answers = ",".join(map(str, answers))
        label = "See results" if len(answers) == len(QUESTIONS) else "Next question"
        return (f"<h2>{feedback}</h2><p>{escape(explanation)}</p>"
                f'<p><a href="quiz.html?answers={next_answers}">{label} →</a></p>')

    if len(answers) == len(QUESTIONS):
        score = sum(a == q[2] for a, q in zip(answers, QUESTIONS))
        return (f"<h2>🎁 Your score {score} / {len(QUESTIONS)}</h2>"
                '<p><a href="christmas-night.html">Continue to Christmas Night →</a></p>'
                '<p><a href="quiz.html">Play again</a></p>')

    question, options, correct, explanation = QUESTIONS[len(answers)]
    history = ",".join(map(str, answers))
    buttons = "".join(f'<p><button type="submit" name="choice" value="{i}">{escape(option)}</button></p>'
                      for i, option in enumerate(options))
    return (f"<h2>Question {len(answers) + 1} of {len(QUESTIONS)}</h2>"
            f"<p>{escape(question)}</p>"
            '<form action="quiz.html" method="get">'
            f'<input type="hidden" name="answers" value="{history}">'
            f"{buttons}</form>")


def replace_section(page, section, content):
    start = f"<!-- {section}_START -->"
    end = f"<!-- {section}_END -->"
    before, remainder = page.split(start, 1)
    _, after = remainder.split(end, 1)
    return before + content + after

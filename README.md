# Twixt

A daily estimation game. Everyone gets the same five questions each day and brackets each answer within 100 seconds.

## Files

| File | What it is |
|---|---|
| `index.html` | The game itself. You shouldn't need to touch it. |
| `data/questions.json` | All questions, in the order they'll be played. |
| `data/practice.json` | Practice-only questions. They never appear as daily questions. |
| `data/quotes.json` | The Shakespeare "'twixt" lines shown under each question. |
| `tools/check.py` | Checks the data files and previews upcoming days. |
| `CNAME` | Tells GitHub Pages to serve the site on twixtgame.com. |

## How days work

- `start_date` in `questions.json` is day 1. Set it to your launch day.
- Day *n* plays questions 5(n−1)+1 to 5n, in list order. Quote *k* goes with question slot *k*.
- When the list runs out, it starts again from the top. `check.py` warns you when fewer than 14 days are left.

## Adding questions

1. Add new entries **at the end** of the `questions` list. Never reorder or delete questions, because that changes what every later day plays. To fix or replace a question, edit it in place.
2. Each entry looks like this:

```json
{
 "id": 113,
 "topic": "Sport",
 "question": "How many players are on the pitch for one rugby union team?",
 "answer": 15,
 "unit": "players",
 "source": "Where the answer comes from",
 "url": "https://link-to-source",
 "status": "ok"
}
```

- `answer` must be a positive number with no commas or quote marks (e.g. `1500000` or `1.5e6`).
- `topic` should be one of: Space, Geography, Nature, Science, Sport, Culture, Money, Food, Tech, Body, History, Ocean, Transport, Music, Weather, Words. Any other topic uses the default backdrop.
- `unit` is shown with the answer. Under the input boxes, players see "Enter both numbers in …" only for measurement units (km, kg, %, £, seconds and so on) or scaled units ("billion years"). Plain counts like "species" or "people" show nothing. To set your own wording, add `"format": "Enter both numbers in millions"`.
- Mix topics within each block of five so a day doesn't get five sport questions.
- Avoid questions with year or negative answers: the scoring is ratio-based (upper ÷ lower), so they don't score fairly.

3. Run `python tools/check.py --days 7`, then commit. The site updates within about a minute.

Adding quotes works the same way: add `{"text": "…", "work": "Play name", "scene": "3.2"}` to the end of `quotes.json`.

## Weekly check

`.github/workflows/question-check.yml` runs `check.py` every Monday morning. If fewer than 14 days of new questions are left, the run fails and GitHub emails you. You can also run it by hand from the repository's **Actions** tab.

If the bank ever does run out, the game keeps going by replaying past questions in a shuffled order.

## Practice rounds

After finishing the day, players can practise. To stop practice spoiling future days, it only uses the questions in `practice.json` plus daily questions from days already played. On launch day that means practice-only questions; the pool grows by five each day.

## Testing locally

Opening `index.html` directly from disk won't load the data files. Run a tiny local server instead:

```
python -m http.server 8000
```

Then go to http://localhost:8000.

# Marked delivered

> **The app says the milk came. Did it?** One photo in ten, asked at the right doors, cuts false marks from 10.7 to 4.0 in 1,000.

The app says your milk was delivered. The doorstep is empty. This project tests how a home-delivery company could catch that while the rider is still in the building, without slowing every round. It runs in a 3D housing society at dawn.

**[Open the society](https://harshpaswanpro.github.io/marked-delivered/)**

![Three apartment blocks with open corridors at dawn. A blue line shows how far the rider's phone was from the door.](assets/corridor.jpg)

Twelve deliveries come in and you have four photos. Read the signs, ask or trust, then look at the mat.

![A doorstep with two milk pouches and a bottle on the mat.](assets/doorstep.jpg)

## Why I made it

I read the 285 critical Google Play reviews (1 to 3 stars, 2026) that I could load for a milk subscription app in India:

- 38 of them (about 13%) say an order did not come, or came with items missing.
- 9 of those say the app or a delivery photo still showed it as delivered.
- 13 say something came that they had not meant to order.

I sorted them by reading, so another reader may count slightly differently. Google chose which reviews to show, so these are not shares of all orders. The most common complaints were about prices, offers and membership pop-ups, which this project does not cover.

## What it found

Average of 1,500 simulated rounds of 60 homes. The middle three checks ask for a photo at about 1 in 10 doors:

| Ask for a photo | Wrongly marked per 1,000 orders | Arrived after 7:30 per 1,000 | Round takes |
|---|---|---|---|
| Never | 10.7 | 0.0 | 137 min |
| At random | 9.8 | 0.0 | 138 min |
| Farthest from the door | 5.2 | 0.0 | 138 min |
| Learned score | 4.0 | 0.0 | 139 min |
| At every door | 1.9 | 2.7 | 146 min |

- **One photo in ten, asked at the right doors, removes most false marks.** It adds about a minute and a half to a round. A photo at every door adds nine.
- **A plain distance rule is a strong rival** when phone location is good (10 m).
- **When location is poor (25 m), the distance rule nearly fails:** 8.4 wrong marks against 5.0 for the score, which also looks at time between taps, unclear addresses and new riders.
- **It never reaches zero.** Milk left at a neighbour's door looks normal to every signal except the photo.

![Wrong marks against the share of drops with a photo](assets/photos.png)

## How it works

- `src/rounds/model.py` walks each round. Riders skip more homes when they are late, new to the area, or facing an unclear address. Some skipped homes are still tapped "delivered" from the last door, from the gate, or after leaving milk at a neighbour's.
- The score is a logistic regression trained on 1,500 past rounds. It learns from customer complaints, not from the truth, because complaints are all a company sees.
- A failed photo sends the rider back during the round, or tells the customer straight away.
- `web/` runs the same model in the browser, in a 3D housing society made in code with three.js (`society.js`). A test checks that it matches Python.

```
pip install -e ".[dev]"
python -m rounds       # writes reports/, assets/photos.png and web/data.json
pytest -q
npm install && npm run build
```

## Limits

The homes, riders, timings and false taps are all made up (`config.yml`). I had no company data, so the numbers compare checks and do not forecast savings. The model leaves out rain, stock running out and customers who claim falsely. Most skipped homes are not a rider's fault, so a real version should let riders explain a failed photo. Test it on a few riders first.

A practice project by Harsh Paswan. Not connected to any delivery company.

**[See all my projects](https://harshpaswanpro.github.io/)** in one room.

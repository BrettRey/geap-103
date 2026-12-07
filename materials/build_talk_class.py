"""Build the talk class materials (Monday Dec 7 and Wednesday Dec 9, 2026).

Writes two pages next to this script (no paper: students use their phones):
  talk-class-projector.html  slides for the classroom screen (arrow keys; timer buttons on the story slide; QR code to the students' page)
  talk-class.html            the students' page, for phones: the game (typed in, saved only on the phone), the cards to sort,
                             the made-up samples to test, the questions
Needs qrencode (Homebrew) for the QR code.

Run: python3 build_talk_class.py
"""
import re
import subprocess
from html import escape
from pathlib import Path

HERE = Path(__file__).parent
PAGE = "brettrey.github.io/geap-103/talk"  # talk/index.html sends students on to materials/talk-class.html
SCREEN = "brettrey.github.io/gem-run/"

# ---------- content ----------

FIND = [  # (find someone who..., ask more)
    ("made something this term that they use.", "What is it? How often do they use it?"),
    ("saw an AI make a big mistake.", "What happened? How did they know?"),
    ("would never let an AI do something.", "What? Why not?"),
    ("changed their mind about AI this term.", "What did they think before? What changed it?"),
    ("can teach you a word from their language that English doesn't have.", "What does it mean? When do people say it?"),
    ("has a plan for next year.", "Will AI be part of it?"),
    ("thinks AI will change a job they know.", "Which job? Better or worse?"),
    ("learned something from a classmate this term.", "What was it?"),
]

CARDS = [  # (task, how to test it)
    ("Explain an email from your landlord", "Test it: sample A"),
    ("Tell you what a letter from an office wants you to do", "Test it: sample B"),
    ("Explain instructions from a clinic", "Test it: sample C"),
    ("Fix the English in a job application", "Test it: sample D"),
    ("Check a monthly budget", "Test it: sample E"),
    ("Translate a saying from your language", "Test it: your own saying"),
    ("Answer a question about your rights as a tenant", "Talk: how would you check?"),
    ("Do your homework for you", "Talk"),
    ("Build a small app or game", "Talk"),
    ("Choose a college program for you", "Talk"),
    ("Help you practise speaking English", "Talk"),
    ("Tell you if a news story online is true", "Talk: how would you check?"),
]

PILES = ["AI does this well", "AI helps, but check it", "Don't trust AI with this"]

AHEAD = [
    "Where will you be a year from now? What will you be doing?",
    "What will you use AI for there? What won't you use it for?",
    "What will AI do in a year that it can't do now? Is that good or bad for you?",
    "If you could build anything, what would you build? Who is it for?",
]

JUDGE = [
    "What's good about this plan?",
    "Imagine it's December 2027, and the plan didn't work. Why not?",
    "What's the first step? When will you do it?",
]

SAMPLES = [  # (letter, card, request ideas, text)
    ("A", "An email from a landlord",
     ["Explain this email in simple English.", "What do I have to do, and by when?"],
     """From: Dana Morris, Maple Court Apartments
Subject: Unit 304: repair visit, and your rent next year

Hello,

A plumber will come to fix the kitchen sink in Unit 304 on Tuesday, December 15, between 9 a.m. and 12 p.m. You do not need to be home. If you have a pet, please keep it in a closed room during the visit.

Your new rent starts on March 1: $1,720 a month. (It is $1,680 now.) Parking stays the same: $75 a month.

Your lease ends on February 28. If you plan to move out then, you must tell us in writing by December 31.

Thank you,
Dana Morris
Property Manager, Maple Court Apartments"""),
    ("B", "A letter from an office",
     ["What does this letter want me to do, and by when?", "Make me a checklist."],
     """City of Northfield
Fair Fare Office
200 Main Street, Northfield, ON

Reference number: FF-20871-K

Dear applicant,

Thank you for your application for a Fair Fare discount transit pass. We cannot finish your application yet, because some documents are missing. Please send us:

1. A copy of your student card.
2. A copy of a bill or a bank statement with your name and address on it. It must be dated in the last 3 months.

Send copies only. Do not send original documents. We cannot return them.

Write your reference number on every page.

We must receive your documents by January 20, 2027. If we do not receive them by that date, we will close your application, and you will need to apply again.

You can upload your documents on the Fair Fare page of the City of Northfield website, or mail them to the address above.

Fair Fare Office"""),
    ("C", "Instructions from a clinic",
     ["Explain this in simple English.", "When do I have to stop eating?"],
     """Lakeview Family Clinic

Your blood test
Thursday, December 17, at 7:40 a.m.
Lab, room 2B (second floor)

Before your test:
- Do not eat or drink anything except water for 10 hours before your test. You can drink water.
- Take your usual medicine, unless your doctor told you not to.
- Bring your health card. If you do not have a health card yet, call us before your appointment: 555-0142.

If you need to cancel, call us at least 24 hours before your appointment. If you miss your appointment and you did not call, you may have to wait 4 weeks for a new one."""),
    ("D", "A job application",
     ["Check my English. Keep my meaning.", "Then try: Make this better for a job application."],
     """Hello, my name is Sam. I want apply for the cashier job in your store. In my country I worked 2 years in my uncle shop, I was helping customers and count the money in the end of the day. I speak Portuguese, Spanish and some English. I can work weekends and evenings. I am student at college so I cannot work Monday morning."""),
    ("E", "A monthly budget",
     ["How much money is left at the end of the month?", "If I buy a coffee for $4.75 on 20 days a month, how much is left then?"],
     """My money for one month

Money in:
Part-time job: $1,700

Money out:
Rent (my share): $850
Phone: $45
Transit pass: $110
Food: $420
Internet (my share): $30
Other things: $100"""),
]

JUDGE_AI = [
    "Something the AI got <b>right</b>.",
    "Something it <b>left out</b>.",
    "Something it <b>added</b> that isn't in the sample. (Added isn't always wrong. How could you check?)",
]

RULE = "Use each person only once."
PRIZE = "<b>First to five names:</b> you choose the bots for the first round of Gem Run at the end of class."
LISTEN = ["What did you ask the AI?", "What went wrong?", "What would you do next time?"]

# ---------- shared bits ----------

STYLE_BASE = """
  :root { --u: min(1vh, 0.5625vw); --ink: #16202e; --muted: #4a5568; --accent: #800020; --rule: #e3dcdf;
    --chip: #f4eff0; --bg: #ffffff; --you: #1d4e89; --youbg: #eef3f9; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
"""

def L(url, text=None):
    return f'<a href="https://{url}" target="_blank" rel="noopener">{text or url}</a>'

# ---------- phone helpers (shared with the GEAP 202 builder) ----------

def qr_svg(url):
    """Inline SVG QR code for url (needs qrencode from Homebrew)."""
    s = subprocess.run(["qrencode", "-t", "SVG", "--inline", "--svg-path", "-m", "2", "-o", "-", url],
                       capture_output=True, text=True, check=True).stdout
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S).strip()
    return re.sub(r'\swidth="[^"]+"\sheight="[^"]+"', ' class="qrsvg"', s, count=1)


def mixer_html(find, prize):
    items = "\n".join(
        f'<li class="sq" data-i="{i}"><p class="q"><b>{i}</b> Find someone who {escape(q)}</p>'
        f'<p class="more">Ask more: {escape(m)}</p>'
        f'<div class="fill"><input data-f="name" placeholder="Their name" autocomplete="off">'
        f'<input data-f="word" placeholder="One word to remember" autocomplete="off"></div>'
        f'<p class="warn" hidden></p></li>'
        for i, (q, m) in enumerate(find, 1))
    return f"""<div class="mixwrap">
<ol class="mixer">
{items}
</ol>
<p class="five" id="five" hidden><b>Five names!</b> {prize}</p>
<p class="count" id="count">Names: 0 of {len(find)}</p>
</div>
<p class="saved">What you type stays on your phone. Nobody else can see it.</p>"""


def sorter_html(cards, labels):
    btns = "".join(f'<button type="button" data-b="{k}">{escape(l)}</button>' for k, l in enumerate(labels))
    rows = "\n".join(
        f'<li class="card" data-c="{i}"><p><b>{i}</b> {escape(c)} <span class="how">{escape(h)}</span></p><div class="boxes">{btns}</div></li>'
        for i, (c, h) in enumerate(cards, 1))
    return f'<ol class="sorter" id="sorter">\n{rows}\n</ol>'


PHONE_CSS = """
  input { font: inherit; font-size: 1rem; padding: 0.45rem 0.6rem; border: 2px solid var(--rule); border-radius: 0.5rem; width: 100%; background: #fff; }
  ol.mixer, ol.sorter { list-style: none; padding: 0; }
  .sq { border: 2px solid var(--rule); border-radius: 0.7rem; padding: 0.7rem 0.8rem; margin: 0.7rem 0; }
  .sq.done { border-color: var(--you); background: var(--youbg); }
  .sq .q { font-weight: 600; margin: 0; }
  .sq .q b, .card b { color: var(--accent); margin-right: 0.3rem; }
  .sq .more { margin: 0.1rem 0 0.45rem; }
  .fill { display: grid; gap: 0.35rem; }
  .warn { color: var(--accent); font-weight: 600; font-size: 0.95rem; margin: 0.35rem 0 0; }
  .count { position: sticky; bottom: 0; background: #fff; border-top: 2px solid var(--accent); padding: 0.5rem 0; font-weight: 700; }
  .five { background: var(--accent); color: #fff; border-radius: 0.6rem; padding: 0.7rem 0.9rem; }
  .saved { color: var(--muted); font-size: 0.9rem; }
  .card { border-bottom: 1px solid var(--rule); padding: 0.55rem 0; margin: 0; }
  .card p { margin: 0 0 0.35rem; }
  .boxes { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 0.35rem; }
  .boxes button { font: inherit; font-size: 0.9rem; padding: 0.45rem 0.3rem; border: 2px solid var(--rule); border-radius: 0.5rem;
    background: #fff; color: var(--ink); cursor: pointer; line-height: 1.2; }
  .boxes button.on { background: var(--accent); border-color: var(--accent); color: #fff; }
"""

PHONE_JS = """
(() => {
  const KEY = "%KEY%:";
  const get = k => { try { return localStorage.getItem(KEY + k) || ""; } catch (e) { return ""; } };
  const put = (k, v) => { try { localStorage.setItem(KEY + k, v); } catch (e) {} };
  const norm = s => s.trim().toLowerCase();
  const squares = [...document.querySelectorAll(".mixer .sq")];
  function recount() {
    let n = 0;
    const seen = new Set();
    squares.forEach(sq => {
      const v = f => sq.querySelector('[data-f="' + f + '"]').value;
      const name = norm(v("name"));
      const warn = sq.querySelector(".warn");
      const msg = name && seen.has(name) ? "You already have this person. Find someone new." : "";
      if (name) seen.add(name);
      warn.textContent = msg; warn.hidden = !msg;
      const ok = name && !msg;
      sq.classList.toggle("done", !!ok);
      if (ok) n += 1;
    });
    const c = document.getElementById("count");
    if (c) c.textContent = "Names: " + n + " of " + squares.length;
    const five = document.getElementById("five");
    if (five) five.hidden = n < 5;
  }
  squares.forEach(sq => sq.querySelectorAll("input").forEach(inp => {
    const k = "m" + sq.dataset.i + inp.dataset.f;
    inp.value = get(k);
    inp.addEventListener("input", () => { put(k, inp.value); recount(); });
  }));
  document.querySelectorAll(".sorter .card").forEach(card => {
    const k = "c" + card.dataset.c;
    const mark = v => card.querySelectorAll("button").forEach(b => b.classList.toggle("on", b.dataset.b === v));
    mark(get(k));
    card.querySelectorAll("button").forEach(b => b.addEventListener("click", () => {
      const v = b.classList.contains("on") ? "" : b.dataset.b;
      put(k, v); mark(v);
    }));
  });
  recount();
})();
"""

# ---------- projector ----------

def projector():
    S = []
    qr = qr_svg("https://" + PAGE)
    S.append(f"""<section>
  <header><h1>Today we talk</h1><p>While you arrive</p></header>
  <div class="arrive">
    <ol class="steps">
      <li><div>Scan the code with your phone, or open <b>{PAGE}</b></div></li>
      <li><div>Walk around. Ask a classmate a question from your phone, then ask more.</div></li>
      <li><div>Type their <b>name</b> and <b>one word</b> to remember what they said.</div></li>
    </ol>
    <div class="qr">{qr}<p>{PAGE}</p></div>
  </div>
  <p class="check"><b>All day:</b> talk with as many classmates as you can.</p>
</section>""")
    items = "\n".join(
        f'    <li><span class="n">{i}</span><span class="q">Find someone who {escape(q)}</span><span class="more"><b>Ask more:</b> {escape(m)}</span></li>'
        for i, (q, m) in enumerate(FIND, 1))
    S.append(f"""<section>
  <header><h1>Find someone who…</h1><p>On your phone</p></header>
  <ol class="find">
{items}
  </ol>
  <div class="mixfoot">
    <div><p class="check">Type their <b>name</b> and <b>one word</b>. {RULE} {PRIZE}</p>
    <p class="small"><b>Just arrived?</b> Scan the code and start.</p></div>
    <div class="qr mini">{qr}</div>
  </div>
</section>""")
    listen = "".join(f"<span>{escape(q)}</span>" for q in LISTEN)
    S.append(f"""<section>
  <header><h1>Tell your story three times</h1><p>Two lines · a new partner each time</p></header>
  <p class="topic">The best <i>or</i> the worst thing you made this term, or a time you used any AI, anywhere. What did the AI do?</p>
  <ol class="steps dense">
    <li><div>Make <b>two lines</b>, facing each other. I'll help you make the lines.</div></li>
    <li><div><b>Line A</b> talks for 4 minutes. <b>Line B</b> listens and asks questions. Then swap.</div></li>
    <li><div>Line A moves one place. New partner: <b>3 minutes</b> each. Then move again: <b>2 minutes</b> each. Your story gets better every time.</div></li>
  </ol>
  <div class="phrases"><b>Listeners ask:</b>{listen}</div>
  <div class="timer"><span class="clock">4:00</span><button data-t="240">4 min</button><button data-t="180">3 min</button><button data-t="120">2 min</button></div>
  <p class="small"><b>Just arrived?</b> Join the end of a line.</p>
</section>""")
    S.append("""<section>
  <header><h1>Your group</h1><p>For the rest of the class</p></header>
  <div class="body">
    <p class="big">I'll make the groups of four.</p>
    <p class="mid">Count off when I say: all the 1s are a group, all the 2s, and so on.</p>
    <p class="mid">You stay in this group until the end.</p>
  </div>
</section>""")
    cards = "\n".join(f"      <li>{escape(c)}</li>" for c, _ in CARDS)
    piles = "\n".join(f"    <div>{escape(p)}</div>" for p in PILES)
    S.append(f"""<section>
  <header><h1>What is AI good for?</h1><p>Your group</p></header>
  <div class="sort">
    <ol class="cards">
{cards}
    </ol>
    <div class="right">
      <div class="piles">
{piles}
      </div>
      <p class="rule">Count off in your group: 1, 2, 3, 4. Person 1 takes cards <b>1 to 3</b>, person 2 takes <b>4 to 6</b>, person 3 takes <b>7 to 9</b>, person 4 takes <b>10 to 12</b>.</p>
      <p class="rule">Take turns: say which box your card goes in, and why. From your life, from someone you know, or <span class="say">"I think …, because …"</span></p>
      <p class="rule">The others agree, or argue. <b>One person</b> marks the boxes on their phone (part 3 of the class page).</p>
    </div>
  </div>
</section>""")
    S.append("""<section>
  <header><h1>Test it</h1><p>Cards 1 to 5</p></header>
  <p class="lead">Choose <b>3 cards from 1 to 5</b>: the ones your group argued about most. For each test, everyone has a job:</p>
  <div class="jobs">
    <div><b>Reader</b>Reads the sample aloud to the group, from their phone.</div>
    <div><b>Speaker</b>Agrees on a question with the group, then tells the typist what to type.</div>
    <div><b>Typist</b>Types only what the speaker says, on their phone.</div>
    <div><b>Checker</b>Reads the AI's answer aloud.</div>
  </div>
  <p class="check"><b>Change jobs for every test.</b> Fewer than four people? One person does two jobs.</p>
</section>""")
    judge = "\n".join(f"      <li>{j}</li>" for j in JUDGE_AI)
    S.append(f"""<section>
  <header><h1>Test it on a phone</h1><p>The typist's phone</p></header>
  <ol class="steps dense">
    <li><div>On the class page (part 4), press <span class="btn">Copy sample A</span> (or B, C, D, E).</div></li>
    <li><div>Open an <b>AI chat app</b> on the same phone (Copilot, ChatGPT, Gemini, or another) and start a new chat. Paste the sample. Then type the speaker's question.</div></li>
    <li><div>Compare the AI's answer with the sample. Find:
      <ul class="find3">
{judge}
      </ul></div></li>
  </ol>
  <p class="check"><b>Card 4, the job application:</b> ask two ways, "Check my English. Keep my meaning." and "Make this better for a job application." Is everything still true about Sam?</p>
</section>""")
    S.append("""<section>
  <header><h1>Test it with your language</h1><p>Card 6</p></header>
  <ol class="steps">
    <li><div>Each person: think of a <b>saying</b> from your language, and explain what it means, in English. (An English saying: <i>Practice makes perfect.</i>)</div></li>
    <li><div>Give it to an AI: type it in an AI app on your phone, in your language. Ask: <span class="say">What does this saying mean?</span></div></li>
    <li><div>You judge: does the AI's answer <b>mean the same thing</b>? What did it miss?</div></li>
    <li><div>Your group decides: which box does card 6 go in?</div></li>
  </ol>
</section>""")
    S.append("""<section>
  <header><h1>Move any cards?</h1><p>After your tests</p></header>
  <div class="body">
    <p class="big">Did a test change your mind? Move the card. Say why.</p>
    <p class="big">Get ready to tell the class your <b class="w">biggest surprise</b>.</p>
    <p class="answer">I'll choose who speaks, so everyone gets ready.</p>
  </div>
</section>""")
    qs = "\n".join(f"    <li>{escape(q)}</li>" for q in AHEAD)
    S.append(f"""<section>
  <header><h1>A year from now</h1><p>Pairs in your group</p></header>
  <ol class="qs">
{qs}
  </ol>
</section>""")
    js = "\n".join(f"    <li>{escape(q)}</li>" for q in JUDGE)
    S.append(f"""<section>
  <header><h1>Judge the plan</h1><p>Your group of four</p></header>
  <p class="lead">Each person tells their plan for next year. The other three ask:</p>
  <ol class="qs">
{js}
  </ol>
</section>""")
    S.append("""<section>
  <header><h1>Visit another group</h1><p>If we have time</p></header>
  <ol class="steps">
    <li><div><b>One person stays</b> at your table and explains your boxes.</div></li>
    <li><div>Everyone else: <b>visit another table</b>. Find a card they put in a different box.</div></li>
    <li><div>Ask why. If you disagree, say so, and give your reason.</div></li>
  </ol>
  <div class="phrases"><span>Why did you put … there?</span><span>When I tried it, …</span><span>I see it differently, because …</span><span>OK, you've changed my mind.</span></div>
</section>""")
    S.append(f"""<section>
  <header><h1>Gem Run again</h1><p>{L(SCREEN)}</p></header>
  <div class="body">
    <p class="big">Before each round, choose a bot with a partner.</p>
    <p class="big">Say why it will win.</p>
    <p class="answer">After the round: were you right? Why did it win, or lose?</p>
  </div>
</section>""")
    S.append("""<section>
  <header><h1>Thank you</h1><p>What's next</p></header>
  <div class="body">
    <p class="big">Our last class: December 14 (Monday class) or December 16 (Wednesday class).</p>
    <p class="mid">It's optional. Come if you want to meet me about your work, or to work on your own.</p>
  </div>
</section>""")

    style = STYLE_BASE + """
  html, body { height: 100%; background: var(--bg); color: var(--ink); overflow: hidden;
    font-family: -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; }
  section { display: none; height: 100vh; flex-direction: column; padding: 3vh 4vw 2.4vh; }
  section.on { display: flex; }
  header { display: flex; justify-content: space-between; align-items: baseline;
    border-bottom: 0.35vh solid var(--accent); padding-bottom: 1.1vh; margin-bottom: 1.6vh; }
  h1 { font-size: calc(4.6 * var(--u)); color: var(--accent); font-weight: 700; }
  header p { font-size: calc(2.3 * var(--u)); color: var(--muted); }
  .body { flex: 1; min-height: 0; display: flex; flex-direction: column; justify-content: center; }
  .foot { display: flex; justify-content: space-between; font-size: calc(1.6 * var(--u)); color: #9aa3ad; margin-top: 0.8vh; }
  b.w { color: var(--accent); }
  a { color: inherit; text-decoration-thickness: 0.15vh; text-underline-offset: 0.3vh; }
  .btn { font-weight: 700; background: var(--chip); border: 0.2vh solid var(--rule); border-radius: 0.8vh; padding: 0 0.5vw; white-space: nowrap; }
  .say { display: block; margin-top: 0.8vh; background: var(--youbg); border-left: 0.6vh solid var(--you); padding: 0.8vh 1vw; font-size: 0.94em; }
  .lead { font-size: calc(3.1 * var(--u)); line-height: 1.3; color: var(--muted); margin-bottom: 1.4vh; }
  .big { font-size: calc(5 * var(--u)); line-height: 1.25; font-weight: 600; }
  .big + .big { margin-top: 3vh; }
  .mid { font-size: calc(3.6 * var(--u)); line-height: 1.3; margin-top: 3vh; color: var(--muted); }
  .answer { font-size: calc(4 * var(--u)); line-height: 1.3; margin-top: 5vh; color: var(--accent); font-weight: 600; }
  .small { font-size: calc(2.4 * var(--u)); color: var(--muted); margin-top: 1vh; }
  .check { font-size: calc(2.7 * var(--u)); line-height: 1.3; background: var(--chip); border-radius: 1.2vh; padding: 1.1vh 1.4vw; margin-top: 1.2vh; }
  .check b { color: var(--accent); }
  ol.steps { list-style: none; counter-reset: s; flex: 1; min-height: 0; display: flex; flex-direction: column; justify-content: space-evenly; }
  ol.steps > li { counter-increment: s; display: grid; grid-template-columns: 6vh 1fr; font-size: calc(3.2 * var(--u)); line-height: 1.3; }
  ol.steps > li::before { content: counter(s); font-size: calc(4.2 * var(--u)); font-weight: 700; color: var(--accent); line-height: 1.05; }
  ol.steps.dense > li { font-size: calc(2.85 * var(--u)); line-height: 1.27; }
  ul.find3 { margin: 0.6vh 0 0 2vw; }
  ul.find3 { list-style: disc; }
  ul.find3 li { display: list-item; }
  ol.qs { list-style: none; counter-reset: q; flex: 1; min-height: 0; display: flex; flex-direction: column; justify-content: space-evenly; }
  ol.qs li { counter-increment: q; display: grid; grid-template-columns: 6vh 1fr; font-size: calc(3.9 * var(--u)); line-height: 1.28; font-weight: 600; }
  ol.qs li::before { content: counter(q); font-size: calc(4.4 * var(--u)); font-weight: 700; color: var(--accent); line-height: 1.1; }
  ol.find { flex: 1; min-height: 0; list-style: none; display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: repeat(4, 1fr);
    grid-auto-flow: column; column-gap: 3.5vw; row-gap: 1vh; }
  ol.find li { display: grid; grid-template-columns: 5vh 1fr; align-content: center; }
  ol.find .n { font-size: calc(3.9 * var(--u)); font-weight: 700; color: var(--accent); line-height: 1.15; }
  ol.find .q { font-size: calc(3.05 * var(--u)); line-height: 1.22; font-weight: 600; }
  ol.find .more { grid-column: 2; font-size: calc(2.4 * var(--u)); line-height: 1.25; color: var(--muted); margin-top: 0.4vh; }
  ol.find .more b { color: var(--ink); font-weight: 600; }
  .topic { font-size: calc(4 * var(--u)); line-height: 1.25; font-weight: 700; color: var(--accent); margin: 0.4vh 0 1vh; }
  .timer { display: flex; align-items: center; gap: 1.2vw; margin-top: 1vh; }
  .timer .clock { font-size: calc(6 * var(--u)); font-weight: 700; font-variant-numeric: tabular-nums; min-width: 14vw; }
  .timer .clock.done { color: var(--accent); }
  .timer button { font: inherit; font-size: calc(2.6 * var(--u)); padding: 0.6vh 1vw; border-radius: 1vh; border: 0.2vh solid var(--rule);
    background: var(--chip); cursor: pointer; }
  .sort { flex: 1; min-height: 0; display: grid; grid-template-columns: 1fr 1fr; column-gap: 3vw; }
  ol.cards { list-style: none; counter-reset: c; display: flex; flex-direction: column; justify-content: space-evenly; }
  ol.cards li { counter-increment: c; display: grid; grid-template-columns: 5vh 1fr; font-size: calc(2.6 * var(--u)); line-height: 1.2; }
  ol.cards li::before { content: counter(c); font-weight: 700; color: var(--accent); }
  .right { display: flex; flex-direction: column; justify-content: center; }
  .piles { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1vw; margin-bottom: 2.4vh; }
  .piles div { border: 0.4vh solid var(--accent); border-radius: 1.4vh; padding: 2vh 0.8vw; text-align: center; font-weight: 700;
    font-size: calc(2.7 * var(--u)); line-height: 1.2; min-height: 14vh; display: flex; align-items: center; justify-content: center; }
  .piles div:nth-child(2) { border-color: var(--you); } .piles div:nth-child(3) { border-color: #4a5568; }
  .rule { font-size: calc(2.9 * var(--u)); line-height: 1.3; margin-top: 1.4vh; }
  .phrases { display: flex; flex-wrap: wrap; gap: 1vw; margin-top: 1vh; }
  .phrases > b { align-self: center; font-size: calc(2.7 * var(--u)); color: var(--accent); }
  .jobs { flex: 1; min-height: 0; display: grid; grid-template-columns: 1fr 1fr; gap: 1.6vh 2vw; }
  .jobs div { background: var(--chip); border-radius: 1.4vh; padding: 2vh 1.6vw; font-size: calc(3.1 * var(--u)); line-height: 1.3; display: flex; flex-direction: column; justify-content: center; }
  .jobs b { font-size: calc(4 * var(--u)); color: var(--accent); margin-bottom: 0.6vh; }
  .arrive { flex: 1; min-height: 0; display: grid; grid-template-columns: 1fr 52vh; column-gap: 4vw; align-items: center; }
  .arrive ol.steps { height: 100%; }
  .qr svg { display: block; width: 50vh; height: 50vh; }
  .qr p { font-size: calc(2.3 * var(--u)); font-weight: 700; text-align: center; margin-top: 1vh; }
  .mixfoot { display: grid; grid-template-columns: 1fr auto; column-gap: 2vw; align-items: end; }
  .qr.mini svg { width: 15vh; height: 15vh; }
  .phrases span { background: var(--youbg); border-left: 0.6vh solid var(--you); padding: 0.8vh 1vw; font-size: calc(2.7 * var(--u)); }
"""
    script = """
  const slides = [...document.querySelectorAll("section")];
  slides.forEach((s, i) => {
    const f = document.createElement("p");
    f.className = "foot";
    f.innerHTML = "<span>Arrow keys, or tap the right side to go on and the left side to go back.</span><span>" + (i + 1) + " / " + slides.length + "</span>";
    s.appendChild(f);
  });
  let at = 0;
  function show(n) {
    at = Math.max(0, Math.min(slides.length - 1, n));
    slides.forEach((s, i) => s.classList.toggle("on", i === at));
    window.scrollTo(0, 0);
    history.replaceState(null, "", "#" + (at + 1));
  }
  document.addEventListener("keydown", e => {
    if (["ArrowRight", " ", "PageDown"].includes(e.key)) { e.preventDefault(); show(at + 1); }
    else if (["ArrowLeft", "PageUp"].includes(e.key)) { e.preventDefault(); show(at - 1); }
    else if (e.key === "Home") show(0);
    else if (e.key === "End") show(slides.length - 1);
  });
  document.addEventListener("click", e => {
    if (e.target.closest("a, button") || String(window.getSelection())) return;
    show(at + (e.clientX < window.innerWidth / 3 ? -1 : 1));
  });
  let tick = null;
  document.querySelectorAll(".timer button").forEach(b => b.addEventListener("click", () => {
    const clock = b.parentElement.querySelector(".clock");
    let left = parseInt(b.dataset.t, 10);
    clearInterval(tick);
    clock.classList.remove("done");
    const draw = () => { clock.textContent = Math.floor(left / 60) + ":" + String(left % 60).padStart(2, "0"); };
    draw();
    tick = setInterval(() => { left -= 1; draw(); if (left <= 0) { clearInterval(tick); clock.textContent = "Switch!"; clock.classList.add("done"); } }, 1000);
  }));
  show((parseInt(location.hash.slice(1), 10) || 1) - 1);
"""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>GEAP 103 talk class</title>
<style>{style}</style>
</head>
<body>
{chr(10).join(S)}
<script>{script}</script>
</body>
</html>
"""

# ---------- students' page ----------

def student_page():
    find = "\n".join(f"<li>Find someone who {escape(q)} <span class=\"more\">Ask more: {escape(m)}</span></li>" for q, m in FIND)
    cards = "\n".join(f"<li>{escape(c)} <span class=\"how\">{escape(h)}</span></li>" for c, h in CARDS)
    samples = []
    for letter, title, asks, text in SAMPLES:
        ideas = " ".join(f"“{escape(a)}”" for a in asks)
        samples.append(f"""<div class="sample" id="sample-{letter.lower()}">
  <h3>Sample {letter}: {escape(title)}</h3>
  <p class="ideas">Stuck? Try: {ideas}</p>
  <pre>{escape(text)}</pre>
  <button type="button" class="copy">Copy sample {letter}</button>
</div>""")
    ahead = "\n".join(f"<li>{escape(q)}</li>" for q in AHEAD)
    judge = "\n".join(f"<li>{escape(q)}</li>" for q in JUDGE)
    judge_ai = "\n".join(f"<li>{j}</li>" for j in JUDGE_AI)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>GEAP 103 talk class: what is AI good for?</title>
<style>{STYLE_BASE}
  body {{ font-family: -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; color: var(--ink); background: var(--bg);
    max-width: 46rem; margin: 0 auto; padding: 1.5rem 1.2rem 4rem; font-size: 1.1rem; line-height: 1.5; }}
  h1 {{ color: var(--accent); font-size: 1.9rem; line-height: 1.2; }}
  .date {{ color: var(--muted); margin: 0.3rem 0 1.2rem; }}
  h2 {{ color: var(--accent); font-size: 1.35rem; margin: 2.2rem 0 0.6rem; border-bottom: 2px solid var(--accent); padding-bottom: 0.2rem; }}
  h3 {{ font-size: 1.1rem; margin-bottom: 0.3rem; }}
  p {{ margin: 0.5rem 0; }}
  ol, ul {{ padding-left: 1.6rem; margin: 0.5rem 0; }}
  li {{ margin: 0.35rem 0; }}
  .more, .how {{ display: block; color: var(--muted); font-size: 0.95rem; }}
  .note {{ background: var(--chip); border-radius: 0.6rem; padding: 0.7rem 0.9rem; margin: 0.8rem 0; }}
  .note b {{ color: var(--accent); }}
  .sample {{ border: 2px solid var(--rule); border-radius: 0.7rem; padding: 0.9rem 1rem; margin: 1rem 0; }}
  .ideas {{ color: var(--muted); font-size: 0.95rem; }}
  pre {{ white-space: pre-wrap; font-family: inherit; background: var(--youbg); border-left: 5px solid var(--you); padding: 0.7rem 0.9rem; margin: 0.6rem 0; }}
  button.copy {{ font: inherit; font-size: 1rem; padding: 0.4rem 0.9rem; border-radius: 0.5rem; border: 2px solid var(--you); background: #fff; color: var(--you); cursor: pointer; }}
  button.copy.ok {{ background: var(--you); color: #fff; }}
  a {{ color: var(--you); }}
{PHONE_CSS}
</style>
</head>
<body>
<h1>Talk class: what is AI good for?</h1>
<p class="date">GEAP 103 · Monday, December 7, and Wednesday, December 9</p>

<p>Today you talk a lot, in English, with your classmates. You look back at this term, you test what AI is good for, and you talk about what comes next. You don't need to have made anything.</p>
<p class="note"><b>Before class:</b> think of a saying from your language, and how to explain it in English. (An English saying: <i>Practice makes perfect.</i>)</p>
<p class="note"><b>Bring:</b> your phone, charged. One phone in each group needs an AI chat app (Copilot, ChatGPT, Gemini, or another).</p>

<h2>1. Find someone who…</h2>
<p>Walk around and talk. Ask a classmate a question from a square, then ask more. Type their name and one word to remember what they said. Use each person only once.</p>
{mixer_html(FIND, "Put your hand up: you choose the bots for the first round of Gem Run at the end of class. Then keep going.")}

<h2>2. Tell your story three times</h2>
<p>The best or the worst thing you made this term, or a time you used any AI, anywhere. What did the AI do? You tell it three times, to three new partners, in 4, 3 and 2 minutes. When you listen, ask questions: What did you ask the AI? What went wrong? What would you do next time?</p>

<h2>3. What is AI good for?</h2>
<p>Count off in your group: person 1 takes cards 1 to 3, person 2 takes 4 to 6, person 3 takes 7 to 9, person 4 takes 10 to 12. Take turns: say which box your card goes in (<b>AI does this well</b>, <b>AI helps, but check it</b>, or <b>Don't trust AI with this</b>) and why. Your reason can come from your life, from someone you know, or “I think …, because …”. The others agree, or argue. One person marks the boxes here.</p>
{sorter_html(CARDS, ["Does it well", "Check it", "Don't trust it"])}

<h2>4. Test it</h2>
<p>Choose 3 cards from 1 to 5: the ones your group argued about most. Everyone has a job, and you change jobs for every test. The <b>reader</b> reads the sample aloud. The <b>speaker</b> agrees on a question with the group and tells the typist what to type. The <b>typist</b> types only what the speaker says. The <b>checker</b> reads the AI's answer aloud.</p>
<p>Use the typist's phone. Press <b>Copy</b> under a sample. Open an AI chat app on the same phone, start a new chat, paste the sample, and type the question. Then compare the answer with the sample, and find:</p>
<ul>
{judge_ai}
</ul>
<p class="note"><b>These samples are made up.</b> Never paste your real letters, emails or forms into an AI if they have your name, address or ID numbers on them.</p>
{chr(10).join(samples)}

<h3>Your own saying</h3>
<p>Each person: say a saying from your language, and explain what it means in English. Then type it in an AI app on your own phone, in your language, and ask: “What does this saying mean?” You judge: does the AI's answer mean the same thing?</p>

<h2>5. A year from now</h2>
<p>Talk with a partner in your group.</p>
<ol>
{ahead}
</ol>
<p>Then, in your group of four, each person tells their plan, and the other three ask:</p>
<ol>
{judge}
</ol>

<h2>6. Gem Run again</h2>
<p>Before each round, choose a bot with a partner and say why it will win. The game: <a href="https://{SCREEN}">{SCREEN}</a></p>

<script>
document.querySelectorAll("button.copy").forEach(b => b.addEventListener("click", async () => {{
  const text = b.parentElement.querySelector("pre").innerText;
  try {{ await navigator.clipboard.writeText(text); b.textContent = "Copied"; b.classList.add("ok"); }}
  catch (e) {{ const r = document.createRange(); r.selectNodeContents(b.parentElement.querySelector("pre"));
    const s = getSelection(); s.removeAllRanges(); s.addRange(r); b.textContent = "Selected: now copy it"; }}
}}));
{PHONE_JS.replace("%KEY%", "geap103-talk")}
</script>
</body>
</html>
"""

if __name__ == "__main__":
    (HERE / "talk-class-projector.html").write_text(projector(), encoding="utf-8")
    (HERE / "talk-class.html").write_text(student_page(), encoding="utf-8")
    print("wrote talk-class-projector.html, talk-class.html")

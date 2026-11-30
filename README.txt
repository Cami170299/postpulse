POST PULSE — trust scores for health posts on Instagram and Facebook
=====================================================================

Post Pulse runs entirely on your computer. It doesn't need Claude, an account or an internet AI service.

TWO WAYS TO USE IT

1) Quick: double-click PostPulse.html
   It opens in your browser. Paste the post's caption (copy it from the Instagram or Facebook app) and the link, then click "Check this post".
   In this mode the page can't read links on its own, because Instagram and Facebook block web pages from doing that.

2) With the link reader: double-click "Start Post Pulse.command"
   A Terminal window opens and Post Pulse opens in your browser. Paste only the link and it fetches the post text for you.
   Leave the Terminal window open while you use it, and close it (or press Ctrl+C) when you're done.
   The first time, macOS may say the file is from an unidentified developer: right-click it, choose Open, then Open again.
   It needs Python 3 (macOS asks to install the Command Line Tools if it's missing).

   Private posts and posts that need a login can't be read. Paste their caption instead.

HOW THE SCORE WORKS

The first check is whether the post is about health at all: medicines, supplements, symptoms, treatments, vaccines or health claims. If it isn't, it's skipped and gets no score.

Health posts get a score from 0 to 100, built from five criteria:
  - Agreement with medical consensus (35%)
  - Evidence and sources (20%)
  - Author credibility (15%)
  - Commercial or conflict of interest (15%)
  - Tone and framing (15%)

Dangerous advice caps the score below 35. That means telling people to stop their medication, take antibiotics for a cold, take drugs without a prescription, double a dose, or use a known dangerous remedy.

The page highlights each phrase that affected the score. Red is a red flag, amber is a specific dose, and green is a trust signal.
It recognises English, Spanish and French.

The score comes from fixed rules, not an AI model. It can miss sarcasm, claims in images or video, and wording it doesn't know. Use it as a first read, not as medical advice.

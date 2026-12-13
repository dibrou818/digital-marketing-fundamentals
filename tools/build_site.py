"""Build the static lesson site from cours.md.

Usage: python tools/build_site.py   (needs the `markdown` package)
Writes index.html, lessons/*.html and practice.html at the repo root.
"""
import html
import os
import re

import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "cours.md")

# lesson number -> (slug, short title, session label, video id or None, summary)
META = {
    0: ("course-overview", "Course overview", "Session 1", "01",
        "Capability levels, topics, session plan, assessment, guidelines and AI policy."),
    1: ("strategy", "Structuring DM strategy", "Session 1", "01",
        "The 4-step approach, the 5 Cs, segmentation, buyer personas and the DM landscape."),
    2: ("customer-journey", "Customer journey", "Session 2", "02",
        "Campaigns, triggers, hybrid journeys, journey mapping, POEM and touchpoint ownership."),
    3: ("sem-gem", "SEM & GEM", "Session 2", "02",
        "SEO, SEA, display, search intents, Ad Rank and generative engine optimisation."),
    4: ("social-influencer", "Social media & influencers", "Session 3", "03",
        "Platforms, brand pages, ads, influencer tiers, compensation, selection and measurement."),
    5: ("cro-ab-testing", "CRO & A/B testing", "Session 4", "04",
        "Conversions, landing pages, context targeting, A/B testing and its best practices."),
    6: ("ecommerce-marketplaces", "E-commerce & marketplaces", "Session 5", "05",
        "Own stores, Google Shopping, marketplaces, P2P, B2B and agentic commerce."),
    7: ("analytics-attribution", "Analytics & attribution", "Session 5", "05",
        "Measurement framework, essential metrics, ROAS vs profit, attribution and incrementality."),
    8: ("ai-ethics", "AI & ethics", "Session 5", "05",
        "Uses of AI, prompting, AI tools, ethics, privacy and GDPR."),
    9: ("recap-exam", "Recap & exam prep", "Exam", "06",
        "What the recap deck highlights, the in-class cases and how to answer a case question."),
    10: ("formulas-glossary", "Formulas & glossary", "Reference", None,
         "Every formula and key term on one page."),
}

VIDEO_TITLES = {
    "01": "Structuring a Digital Marketing Strategy",
    "02": "Customer Journey, SEM & GEM",
    "03": "Social Media & Influencer Marketing",
    "04": "Conversion Optimization & A/B Testing",
    "05": "E-commerce, Analytics & AI",
    "06": "Recap & Exam Preparation",
}

SITE = "Digital Marketing Fundamentals"


def md(text):
    out = markdown.markdown(text, extensions=["tables", "toc", "sane_lists", "attr_list"])
    # wrap tables for horizontal scroll on mobile
    out = out.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    # highlight "Key takeaways" sections: heading + following list
    out = re.sub(r'(<h3 id="[^"]*">[^<]*Key takeaways</h3>\s*<(ol|ul)>.*?</\2>)',
                 r'<div class="takeaways">\1</div>', out, flags=re.S)
    # cross-links inside cours.md point to anchors of the single file; drop them
    out = re.sub(r'<a href="#\d[^"]*">(.*?)</a>', r"\1", out)
    return out


def split_lessons(src):
    parts = re.split(r"^## (\d+)\. (.+)$", src, flags=re.M)
    lessons = []
    for i in range(1, len(parts), 3):
        num, title, body = int(parts[i]), parts[i + 1].strip(), parts[i + 2]
        body = re.sub(r"\n---\s*$", "", body.strip())
        lessons.append((num, title, body))
    return lessons


def nav(current, prefix):
    items = []
    for n, (slug, short, sess, _v, _s) in META.items():
        cls = ' class="active"' if n == current else ""
        items.append(f'<li><a{cls} href="{prefix}lessons/{slug}.html"><span class="num">{n:02d}</span>{html.escape(short)}</a></li>')
    pr = ' class="active"' if current == "practice" else ""
    return (f'<nav class="sidebar" aria-label="Lessons"><a class="brand" href="{prefix}index.html">DM&nbsp;Fundamentals</a>'
            f'<ol class="lesson-nav">{"".join(items)}</ol>'
            f'<a{pr} class="extra" href="{prefix}practice.html">✎ Practice questions</a>'
            f'<a class="extra" href="{prefix}videos/index.html">▶ All videos</a></nav>')


def page(title, body, current, prefix, desc=""):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · {SITE}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="stylesheet" href="{prefix}assets/style.css">
</head>
<body>
<button class="menu-btn" aria-label="Open lessons menu" onclick="document.body.classList.toggle('nav-open')">☰ Lessons</button>
{nav(current, prefix)}
<main class="content">
{body}
<footer class="site-footer">Study notes for the IÉSEG course <em>Digital Marketing Fundamentals</em> (Prof. Dr. Steven Hoornaert), compiled from the course slides for personal revision.</footer>
</main>
</body>
</html>
"""


def video_block(vid, prefix):
    if not vid:
        return ""
    return (f'<figure class="video"><video controls preload="metadata" src="{prefix}videos/{vid}.mp4"></video>'
            f'<figcaption>▶ Video lesson {vid} · {html.escape(VIDEO_TITLES[vid])}</figcaption></figure>')


def build_lessons(lessons):
    os.makedirs(os.path.join(ROOT, "lessons"), exist_ok=True)
    nums = [n for n, _, _ in lessons]
    for idx, (num, title, body) in enumerate(lessons):
        slug, short, sess, vid, summary = META[num]
        content = md(body)
        toc = re.findall(r'<h3 id="([^"]+)">(.*?)</h3>', content)
        toc_html = ""
        if len(toc) > 1:
            toc_html = '<details class="toc" open><summary>On this page</summary><ol>' + "".join(
                f'<li><a href="#{a}">{t}</a></li>' for a, t in toc) + "</ol></details>"
        prev_link = next_link = ""
        if idx > 0:
            p = META[nums[idx - 1]]
            prev_link = f'<a class="prev" href="{p[0]}.html">← {html.escape(p[1])}</a>'
        if idx < len(nums) - 1:
            q = META[nums[idx + 1]]
            next_link = f'<a class="next" href="{q[0]}.html">{html.escape(q[1])} →</a>'
        else:
            next_link = '<a class="next" href="../practice.html">Practice questions →</a>'
        body_html = (f'<header class="lesson-head"><p class="eyebrow">Lesson {num:02d} · {sess}</p>'
                     f'<h1>{html.escape(title)}</h1><p class="lead">{html.escape(summary)}</p></header>'
                     f'{video_block(vid, "../")}{toc_html}<article class="lesson">{content}</article>'
                     f'<nav class="pager">{prev_link}{next_link}</nav>')
        with open(os.path.join(ROOT, "lessons", f"{slug}.html"), "w") as f:
            f.write(page(title, body_html, num, "../", summary))


def build_index():
    cards = []
    for n, (slug, short, sess, vid, summary) in META.items():
        badge = f'<span class="badge">▶ Video {vid}</span>' if vid else ""
        cards.append(f'<a class="card" href="lessons/{slug}.html"><span class="card-num">{n:02d}</span>'
                     f'<span class="card-sess">{sess}</span><h3>{html.escape(short)}</h3>'
                     f'<p>{html.escape(summary)}</p>{badge}</a>')
    vids = "".join(
        f'<a class="vid-chip" href="videos/index.html#{v}"><b>{v}</b> {html.escape(t)}</a>'
        for v, t in VIDEO_TITLES.items())
    body = f"""
<header class="hero">
  <p class="eyebrow">IÉSEG School of Management · Marketing Major · 2026/27</p>
  <h1>Digital Marketing Fundamentals</h1>
  <p class="lead">The full course as structured lessons: every slide of the five sessions and the exam recap, including what is shown in charts and screenshots. Read a lesson, watch its video, then test yourself.</p>
  <div class="hero-actions">
    <a class="btn primary" href="lessons/course-overview.html">Start learning →</a>
    <a class="btn" href="videos/index.html">▶ Watch the videos</a>
    <a class="btn" href="practice.html">✎ Practice questions</a>
  </div>
</header>
<section class="exam-strip">
  <div><b>Exam · 50%</b><span>1h30 · closed book · case-based, open questions</span></div>
  <div><b>Group project · 30%</b><span>Max 15-slide pitch deck · AI disclosure required</span></div>
  <div><b>Continuous · 20%</b><span>In-class activities · group + individual</span></div>
</section>
<h2 class="section-title">Lessons</h2>
<section class="cards">{''.join(cards)}</section>
<h2 class="section-title">Video lessons</h2>
<p class="muted">One narrated explainer per session (3–6 min each) with key words and subtitles.</p>
<section class="vid-chips">{vids}</section>
<h2 class="section-title">How to study</h2>
<ol class="steps">
  <li><b>Read</b> the lesson. Bold terms and the <em>Key takeaways</em> boxes are the essentials.</li>
  <li><b>Watch</b> the matching video to anchor the big picture.</li>
  <li><b>Practise</b> with the case-style questions, then check the formula sheet.</li>
  <li><b>Answer cases</b> with the 4-step structure: problem → market → analysis → recommendation.</li>
</ol>
"""
    with open(os.path.join(ROOT, "index.html"), "w") as f:
        f.write(page("Home", body, None, "", "Structured lessons and videos for the Digital Marketing Fundamentals course."))


def build_practice():
    raw = open(os.path.join(ROOT, "tools", "practice.md")).read().strip()
    blocks = [b for b in raw.split("\n\n") if b.strip()]
    items = []
    for i, b in enumerate(blocks, 1):
        q = re.search(r"^Q: (.*)$", b, flags=re.M).group(1)
        a = re.search(r"^A: (.*)$", b, flags=re.M | re.S).group(1)
        qa = markdown.markdown(q)[3:-4]
        aa = markdown.markdown(a)
        items.append(f'<details class="qa"><summary><span class="qnum">Q{i}</span> {qa}</summary><div class="answer">{aa}</div></details>')
    body = (f'<header class="lesson-head"><p class="eyebrow">Self-check</p><h1>Practice questions</h1>'
            f'<p class="lead">Exam-style questions covering every lesson. Answer in your head (or on paper) first, then click to reveal the model answer.</p></header>'
            f'<p><button class="btn" onclick="document.querySelectorAll(\'details.qa\').forEach(d=>d.open=true)">Show all answers</button> '
            f'<button class="btn" onclick="document.querySelectorAll(\'details.qa\').forEach(d=>d.open=false)">Hide all</button></p>'
            f'{"".join(items)}')
    with open(os.path.join(ROOT, "practice.html"), "w") as f:
        f.write(page("Practice questions", body, "practice", "", "Exam-style practice questions with answers."))


if __name__ == "__main__":
    lessons = split_lessons(open(SRC).read())
    build_lessons(lessons)
    build_index()
    build_practice()
    print(f"built {len(lessons)} lessons + index + practice")

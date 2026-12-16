---
# What visitors see in the floating ask bar and the chat panel.
# The panel before the first message: heading, greeting, then the starter questions under
# starters_label. Remove heading or starters_label to hide them.
heading: "Hi, how can I help?"
greeting: "I can answer questions about Akshay's work, projects and writing."
placeholder: "Ask a question…"
starters_label: "Suggested prompts"
starters:
  - "Introduce me to Akshay"
  - "Tell me about his recent work"
# Links under an answer, repeating the pages, projects and profiles it mentions. Projects and
# profiles are named from app/data.py, blog posts by their titles, and the site pages below.
# A link not named anywhere shows its address. Remove related_label to hide the row.
related_label: "Related resources"
related_pages:
  /: "Home"
  /projects: "Projects"
  /blog: "Blog"
  /resume: "Resume (PDF)"
# Credit under the message box. Remove credit to hide it; without credit_url it is plain text.
credit: "Powered by logpose"
credit_url: "https://github.com/xdadwal/logpose"
# Button shown under a reply that gives Akshay's email address. It opens the visitor's mail app
# with a draft; {question} is replaced with what they asked. Remove contact_label to hide it.
# The button also copies the address, for visitors with no mail app set up, and shows
# contact_copied for a moment to say so.
contact_label: "Email Akshay"
contact_copied: "Address copied"
contact_subject: "Question from xdadwal.in"
contact_body: "Hi Akshay,\n\nI asked the assistant on your site: \"{question}\"\n\n"
---

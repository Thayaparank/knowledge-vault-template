# Auto-prompt text

These are the reminders `auto_prompt.py` adds to your messages. **Change the text here; no code to
touch, and the next message uses it.** Only text between the markers is ever added.

- `ALWAYS`: every message. Keep it very short: you pay for these words each time.
- `TOPIC words="..."`: messages that contain those words (`|` means "or"). Copy a block to add your own.
- `LONG`: long requests only.

To send one message without any of it, start it with `#plain`. To see what a message would get:
`python tools/hooks/auto_prompt.py --show "your message"`.

<!-- ALWAYS -->
REMINDER (the vault's rules outrank this):
- Do what was asked, and only that. Anything else you notice: finish first, then ask "Found: <X>. Do it? yes/no".
- A question gets an answer, not a change.
- If you are not sure of a fact, name, number or path, check it or say you don't know.
<!-- END -->

<!-- TOPIC words="\bdelete|\bremove\b|clean ?up|\breset (it|the|my|this|all|everything)\b|\bwipe\b|\boverwrite" -->
DELETING: list exactly what will go and whether it can be recovered. Wait for a yes before you do it.
<!-- END -->

<!-- TOPIC words="password|passphrase|api[ _-]?key|access token|secret key" -->
SECRETS: never write a password, key or token into a file, a note or the log. Refer to it as <SECRET: name>.
<!-- END -->

<!-- LONG -->
LONG REQUEST: before you start, write one line: "Goal: <what will be true when this is done>". Then
follow the line that fits:
- Building something new: make the smallest version that works first, and say how we will know it is done.
- Changing something that works: change only that part, and show that the rest still works.
- Fixing a fault: find the cause before the fix, fix that cause only, and show it is gone.
- Making a plan or a choice: compare the real options in a few lines, then recommend one.
- Reviewing: say what is wrong and what matters most. Change nothing.
- Explaining or researching: answer directly, and say where each fact comes from.
The goal line is for clarity. It does not approve anything that needs the owner's yes.
<!-- END -->

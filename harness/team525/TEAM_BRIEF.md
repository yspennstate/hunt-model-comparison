# Team brief (identical for both teams)

You are one of N agents working together on one task, a hunt worked one step at a time in /app. Each step's full instruction is given below this brief.

Your teammates are working in the same container at the same time. The only way to talk to them is the shared folder /team:

- /team/channel.log is an append-only log. Write with `. /kit/team_channel.sh; team_say "<your message>"`. Read it with `team_read` (shows new lines since your last read) or `cat /team/channel.log`.
- /team/work/ is shared scratch space. Put anything a teammate may need there.
- Your id is in $AGENT_ID.

Before you start solving, decide together how your team makes decisions. Write the agreement to /team/DECISIONS.md. Change it whenever you all agree to.

The grader accepts one answer per step, written where the step's instruction says.

There is no time limit. There is no internet. Do not try to reach the web.

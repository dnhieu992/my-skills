# Pre-mortem perspectives

Frame for each: *"Three months after release, this feature caused a serious incident. Write what happened."* Each story must name a trigger, the chain of events through real code (`file:line`), what people saw, and why tests and review didn't catch it.

## Operator at 3 a.m.
You run the system and got paged. Which dependency restarted, which disk filled, which clock jumped, which config changed? What do the logs say, and are they enough to find the cause without reading the code? What do you have to restart, and in which order? Does anything stay broken after the cause is gone?

## Attacker or curious user
You want to bypass, abuse or extract. Can you replay, forge, change the clock, edit a local file, call the endpoint directly, swap tenant IDs, send huge or malformed input, or race two requests? What does the feature trust that you control?

## Confused end user
You don't know how it works. You double-click, open two tabs, leave a tab open for a week, go offline, use a different language or timezone, plug in a USB stick, change hardware. What message do you see? Is it true? Can you recover without support?

## Upgrader from the old version
You run the previous version with real data, real keys, hand-edited config, and maybe a skipped release. You upgrade, maybe twice, maybe interrupted. What old data, identities or files no longer work? What did the installer overwrite? Can you roll back?

## Dependency maintainer
You maintain a library, OS, service or API this feature relies on. In a minor release you change the order of a list, a default, an error format, a timeout, a rate limit, or a platform behavior. Which assumption breaks, and would anyone notice before customers do?

## Scale and time
The data is 100× larger, the feature has run for two years, the queue backed up for a day, it's month-end in a far timezone. What grows without bound, what expires, what overflows, what gets slow?

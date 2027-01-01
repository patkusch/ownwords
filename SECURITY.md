# Security

If you find a security problem in ownwords, please report it privately rather than in a public issue.

Use the **Report a vulnerability** button on the [Security tab](https://github.com/patkusch/ownwords/security/advisories/new). Only the maintainer can see what you send.

Include what you found, how to reproduce it, and what you think the impact is. I aim to reply within a week.

## Which versions get fixes

Only the latest release. Fixes are not back-ported to older ones, so update to the newest release before reporting.

## What the browser page exposes

`ownwords web` answers only on your own computer (127.0.0.1). It turns away requests that come from another website, and it does not save or log the text you paste. The browser keeps only your settings, never your text. A report saved with `--html`, or with "Save the report" on the page, runs no script and loads nothing from the internet. The page makes it on your computer and sends it nowhere else. A way around any of these is a security problem worth reporting.

This is a personal project, so there is no bounty and no guaranteed fix time, but a real problem will be taken seriously and credited if you want.

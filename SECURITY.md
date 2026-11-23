# Security

Citebrief is a single-user tool that runs on one person's own machine. All data in this repository is invented.

## What it is and is not

- **It only shows a brief.** It sends no email, text message, or notification, and it changes no booking, inquiry, or invoice.
- **It has no login.** Do not put it on a network, a shared server, or the internet.
- **Hosted models are off by default** (`CITEBRIEF_ALLOW_HOSTED=false`). With the defaults, the local model (Ollama) writes the brief and nothing leaves the machine.
- **Source text is treated as untrusted.** Text from an inquiry, a booking, or an invoice goes to the model inside marked data blocks. Instruction-like text in a source is data, not an instruction.
- **It has not been run on real business data.** The evaluation uses invented business days.

## Reporting a problem

Please report a security problem privately, with GitHub's "Report a vulnerability" button on this repository's Security tab, and not in a public issue. Include what you did, what you expected, and what happened. Do not attach real business data or real personal data.

This is a personal project, so there is no guaranteed response time and no supported versions other than the latest commit on `main`.

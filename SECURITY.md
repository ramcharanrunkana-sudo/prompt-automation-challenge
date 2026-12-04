# Security Policy

This is a hackathon project that sends prompts to the Google Gemini API through
LangChain. It handles an API key and free-form text, so security matters even
though the project is small.

## Supported versions

Only the latest version on the `main` branch is supported.

## Reporting a vulnerability

Please do **not** open a public issue for a security problem.

1. Use GitHub's private reporting: open the repository's **Security** tab and
   choose **Report a vulnerability** (if it is enabled), or
2. Email **[your-email@example.com]** with the subject "Security report".

Please include what you found, the steps to reproduce it, and the impact you
expect. This is a volunteer project, so replies are best effort, but every
report will be read.

## How the project protects you

| Area | What is in place |
|------|------------------|
| API key | Read only from the environment or a local `.env` file. Never hard-coded, printed or logged, and hidden from `repr()`. |
| Git safety | `.env` is listed in `.gitignore`. `.env.example` holds only a placeholder. A test scans the repo for key-like strings. |
| Untrusted input | Messages are length-capped, the `<message>` tags are stripped from them, and the system prompt tells the model to treat them as data. |
| Model output | The classifier can only return labels from an allowed list, with `unknown` as the fallback. Saved answers have control characters removed. |
| Error messages | Short and generic. Raw exceptions are shown only with `--verbose`. |
| Data | No customer data is stored or logged by this project. |

## Protecting your own API key

- Keep the key only in `.env`. Never paste it into code, the README, issues,
  chats or screenshots.
- Before every push, run `git status` and confirm `.env` is not listed.
- Use a separate key for this project, so you can delete it without affecting
  anything else.
- Do not send personal, medical or confidential data in prompts. Check Google's
  current terms for how API content is used on the free tier.

## If your key leaks

Treat it as compromised, even if you removed it quickly.

1. Delete the key in Google AI Studio (API keys page) right away.
2. Create a new key and put it in your local `.env`.
3. If the key was committed, removing the file is not enough, because it stays
   in git history. Rewrite the history or recreate the repository, after the
   old key is deleted.

## Keeping dependencies safe

- Install only from `requirements.txt`.
- Check for known vulnerabilities now and then:
  ```
  pip install pip-audit
  pip-audit
  ```
- Update packages regularly and re-run `python -m pytest` afterwards.

## Scope and limits

- AI output can be wrong. Treat it as a draft that a person reviews, and never
  use it as the only basis for a medical, legal or financial decision.
- The rule-based identifier and the LLM classifier are demonstrations, not
  production fraud or safety systems.

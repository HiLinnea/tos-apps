# Third-party endpoints reached by the packaged applications

Last updated: 2026-12-10

The packaging itself contacts nothing. The table below records, per application,
the outbound endpoints we could establish from the upstream documentation or from
the shipped image. It is a disclosure list, not an exhaustive firewall audit: an
application may reach additional hosts depending on how you configure it, and
anything you type into it (a URL to fetch, a model API base) becomes a
destination you chose yourself.

| Application | Endpoint(s) | What is sent | When | Region |
| --- | --- | --- | --- | --- |
| Homebox | `a.sysadmins.zone` (analytics, set to `false` in this package), update checks, barcode lookups if used | version, OS, platform, architecture, virtualisation, uptime — analytics only; barcode lookups send the scanned code | analytics disabled here; updates on app request | US/EU (operator of the service) |
| FileCodeBox | none by default | — | local storage only; remote storage or image hosts only if you configure them | — |
| LobeChat | the model provider you configure | prompts and completions | on every chat request | provider you choose |
| Navidrome | none by default; optional Last.fm / ListenBrainz scrobbling | track metadata | only if you enable scrobbling | you choose |
| Gitea | none by default; optional webhooks, mirrors, mail | repository events, mail | only if you configure them | you choose |
| File Browser | none | — | — | — |
| Uptime Kuma | the monitors you add, plus the notification providers you configure | HTTP/DNS/TCP probes; alert payloads | on schedule and on state change | you choose |
| Vaultwarden | none by default; optional SMTP, push relay, Have I Been Pwned k-anonymity API | e-mail; breach-check prefix hashes (no full password) | only if enabled | you choose |
| Memos | none by default | — | — | — |
| Actual Budget | none by default; optional bank sync providers | account data to your bank aggregator | only if you enable sync | you choose |
| changedetection.io | the pages you watch | HTTP requests, cookies you supply | on the schedule you set | you choose |
| Linkding | the URLs you bookmark (for title/metadata), optional archive | the URL being saved | when you save a bookmark | you choose |
| TriliumNext | none by default | — | — | — |
| Syncthing | your other devices, the discovery and relay infrastructure (`discovery.syncthing.net`, relays) unless disabled | device IDs and connection metadata; folder contents only to your devices | continuously while running | global relay network |
| Komga | none by default | — | — | — |
| Mealie | the recipe URLs you import | the URL being imported | when you import | you choose |
| n8n | any API a workflow calls; optional n8n update check | whatever the workflow sends | when a workflow runs | you choose |
| Audiobookshelf | none by default; optional podcast feeds and metadata providers | feed URLs; title queries | on library scan / request | you choose |
| ntfy | none by default; optional upstream relay (`ntfy.sh`) if you point a client at it | message content | only if configured | you choose |
| AstrBot | the LLM and messaging platforms you configure | messages, prompts | per message | you choose |
| 青龙面板 | the script sources and APIs your tasks call | task-defined | when tasks run | you choose |
| Koishi | the platforms and plugins you install | messages | per message | you choose |

## Notes that reviewers asked about

- **Browser-side scripts.** A web UI can load third-party JavaScript even when the
  container itself is locked down. Where the shipped image of Drawnix and
  Excalidraw loaded an analytics script, that finding is documented in
  `README.md` and the derived-image work in `drawnix/build` and
  `excalidraw/build`.
- **Opt-out defaults.** Where an application offers a switch, this packaging sets
  the privacy-preserving value (Homebox analytics and OTEL off, Vaultwarden
  sign-ups closed, ntfy on LAN with a documented authentication path).
- **No hidden collection.** The packaging adds no endpoint of its own; if you find
  one, it is an upstream behaviour we missed — please open an issue.

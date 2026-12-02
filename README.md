# Poppy: Personal Agent Protocol

Michael Liendo’s seven-minute Auth0 talk. The deck shows what changes when an agent shops at Otter Outfitters with its own signed session and scoped access.

## Present or record

- [Run of show](RUN_OF_SHOW.md) · [Speaker notes](SPEAKER_NOTES.md)
- [B-roll index](broll/index.html) · [MCP cutaway](broll/mcp.html) · [Agents as Principals cutaway](broll/agent-principal.html)
- [Live Otter Outfitters store](https://poppy-otter-outfitters.vercel.app/) · [Why Poppy?](https://poppy-otter-outfitters.vercel.app/why-poppy) · [Auth0 quickstart](https://auth0.com/docs/ai-agents-mcp/personal-agents/quickstart)

Use **← / →** or the footer arrows to navigate. Use **F** for fullscreen and **N** to open speaker notes. Slide URLs use named fragments such as `/#tokens` so you can jump straight to a take. Keep the store and the demo bot open in separate tabs.

![Recording setup: Vercel serves the static deck and cutaways. In a separate tab, the Devin demo bot calls the Otter Outfitters API after Michael grants scopes in Auth0.](assets/architecture.svg)

## Run locally

```sh
python3 -m http.server 8000
```

Open <http://localhost:8000>. The site has no build step or runtime dependencies. For Vercel, use the **Other** framework preset and serve the repository root. The Open Graph artwork is at [assets/og.png](assets/og.png).

To check the deck with Playwright, run `python tests/check_deck.py http://localhost:8000`. The check uses Google Chrome when it is installed; otherwise install Chromium with `playwright install chromium`. Add `--screenshots PATH` to save the slide and cutaway images.

The token comparison reads selected redacted claim values from [assets/token-claims.js](assets/token-claims.js). Do not publish raw bearer tokens, signed session proofs, signatures or unredacted account identifiers.

Visual reference: [Michael’s Trust, But Verify deck at AI Engineer](https://github.com/focusOtter/talk-decks/tree/main/decks/trust-but-verify-aie). Sources: [Clerk browser joins](https://clerk.com/docs/guides/ai/personal-agent-protocol), [WorkOS AuthKit Poppy support](https://workos.com/changelog/personal-agent-protocol-poppy-support-in-authkit) and [Auth0 tokens and claims](https://auth0.com/docs/ai-agents-mcp/personal-agents/tokens-and-claims).

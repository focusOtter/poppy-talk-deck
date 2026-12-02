# Poppy speaker notes · 7:10

## 1 · Intro · 0:00–0:20

**Talking head.** Hey, I’m Michael Liendo. I’m a Staff Developer Advocate at Auth0. I want my agent to shop for me. I don’t want to give it the keys to my account. Let’s look at how Poppy helps.

## 2 · Problem · 0:20–1:05

Before Poppy, one way to get an agent into my account was to let it use my password or an existing browser session. Now it has the same access I do. I might want help adding a dry bag to my cart. That doesn’t mean the agent needs access to my profile or order history. From the store’s point of view, both clicks can look like they came from me. That makes it harder to enforce a narrower set of permissions or answer a simple question later: who actually did this?

## 3 · The solution · 1:05–2:00

Poppy is an open protocol for letting my agent act for me without having it pass itself off as me. The Signed Client is the agent’s own identity. It publishes a metadata document called a CIMD. That document points to the agent’s public keys so a service can verify signed requests. Browser join is a separate idea: the agent can join a website session or call an API or MCP server directly. For account actions the customer signs in and grants scopes. The service still decides what those scopes allow. We’ll use the direct API path and watch for when the agent has to stop and ask for more access.

## 4 · Live demo · 2:00–4:30

- **2:00 · Store:** Browse the gear. Pick a dry bag. “I want my agent to shop for me.”
- **2:25 · Devin:** In the Auth0 Demo Bot ask: “Find a dry bag at Otter Outfitters and place a simulated order for it. Pause when I need to approve a scope.”
- **2:55 · Auth0:** Sign in with the fresh demo shopper account. Review and approve cart access. “It’s asking to write to my cart.”
- **3:35 · Auth0:** Review and approve the added order scope. “This is permission to call the order endpoint. I’m not approving a specific purchase on this screen.”
- **4:00 · Store:** Show the simulated receipt and the **Personal agent** and **You** activity lanes. Point to **Disconnect**. It ends the agent’s Poppy Session without revoking its OAuth grant. No payment is charged.
- **4:30 · Slides:** “Let’s look at what actually went over the wire.”

## 5 · Token comparison · 4:30–5:15

These are real redacted claims. On the left is the regular shopper token an agent would have had to reuse. On the right is the token the agent got after cart consent. Look at three things. The authorized party changes to the agent’s metadata URL. The scope shrinks to `cart:write`. The audience no longer includes `/userinfo`. Neither token has an `act` claim. On the wire there’s also a separate ES256-signed `Poppy-Session` header. It binds the proof to this request and to the access token. That’s how this demo knows there’s an agent involved.

## 6 · Poppy + MCP · 5:15–5:55

**Talking head → MCP b-roll.** MCP and Poppy solve different problems. MCP tells the agent how to discover a tool and call it. Poppy gives the service a way to verify the agent session and tie access back to the customer’s scopes. Put them together and a signed-in agent can make an MCP tool call with a signed Poppy Session and a scoped access token. The server checks both and enforces what the tool needs. We used a regular HTTP API in the demo. MCP is another place to apply the same delegation model.

## 7 · Agents as Principals · 5:55–6:30

**Talking head → Agents as Principals b-roll.** Poppy gives this demo a signed agent session. Agents as Principals gives the agent its own identity in Auth0. In a delegated token the customer is still the subject. When agent subject claims are enabled, `act` can identify the agent acting for that customer. That’s coming soon to this demo. It’s turned off on this tenant today, so our API attributes the action using the verified Poppy Session and checks permission using the scoped access token.

## 8 · Conclusion · 6:30–7:10

**Talking head → final slide.** Here’s the takeaway. Verify the agent. Ask for just the access it needs. Keep its actions distinct from the customer’s. Poppy is an open protocol. Clerk documents signed-in browser joins. WorkOS AuthKit documents Poppy for MCP access. Auth0 documents browser joins as well as signed API and MCP calls. If you want to build this yourself, start with the Auth0 Personal Agents quickstart. Thanks for watching!

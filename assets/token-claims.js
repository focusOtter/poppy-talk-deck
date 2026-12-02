window.poppyClaimExcerpts = {
  before: {
    azp: "[redacted]",
    scope: "openid profile email cart:write orders:read orders:write offline_access",
    aud: [
      "https://poppy-otter-outfitters-api.vercel.app",
      "https://poppy-liendo.us.auth0.com/userinfo",
    ],
  },
  after: {
    azp: "https://poppy-otter-outfitters-agent.vercel.app/agent.json",
    scope: "cart:write",
    aud: "https://poppy-otter-outfitters-api.vercel.app",
  },
  proof: {
    alg: "ES256",
    htm: "POST",
    htu: "https://poppy-otter-outfitters-api.vercel.app/cart/items",
    ath: "[redacted]",
  },
};

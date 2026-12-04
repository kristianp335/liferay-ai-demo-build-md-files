---
name: liferay-ai-hub
description: Use when building, configuring, or answering questions about Liferay AI Hub — connecting DXP to AI Hub, listing agents, calling an agent from a Kaleo workflow or browser code, agents that call back into DXP (HTTP Request, Liferay Search RAG over Search Blueprints), chatbots on a page, or AI Assistants and chatbot client extensions.
---

# Liferay AI Hub

Read **[LIFERAY_AI_HUB_GUIDE.md](references/LIFERAY_AI_HUB_GUIDE.md)** before answering or writing code. Key points it explains:

- Agents and chatbots **cannot be created or changed over the API**. Hand the developer a build sheet, then verify what they built.
- DXP → AI Hub calls use a Cell token minted for a DXP user; AI Hub → DXP calls use the connection's OAuth2 application. Most failures are an identity mix-up.
- Requires feature flag `LPD-62272` and a public HTTPS URL for DXP.

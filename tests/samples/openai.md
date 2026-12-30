# Updates

## Changelog

### December, 2026

#### Dec 21

Feature · Model: gpt-6.2-cyber · API: v1/responses

Organizations approved for [GPT-6.2 Cyber](https://developers.openai.com/api/docs/models/gpt-6.2-cyber) can use the Responses API to investigate vulnerabilities in code and binaries and verify patches. If you already use GPT-6 Cyber, [check access to the new model](https://developers.openai.com/api/docs/guides/daybreak.md#set-up-gpt-62-cyber) before switching.

#### Dec 11

Feature · Model: gpt-6.3-astra · API: v1/responses · API: v1/chat/completions

[GPT-6.3 Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra) is available in the Responses API and Chat Completions for complex coding, visual design, and research. In the Responses API, you can [send audio directly](https://developers.openai.com/api/docs/guides/audio-understanding.md) and ask about speech or other sounds without transcribing the recording first.

See how to [migrate from GPT-6.2 Astra](https://developers.openai.com/api/docs/guides/latest-model/gpt-6.3-astra.md#gpt-6.3-astra-migration-quickstart).

#### Dec 11

Feature · Model: gpt-6.3-astra-healthcare · Model: gpt-6.1-terra-healthcare · Model: gpt-6-luna-healthcare · API: v1/responses

[Eligible customers](https://help.openai.com/en/articles/20001656-healthcare-model-configurations-in-the-openai-api) can now use [Healthcare model configurations](https://developers.openai.com/api/docs/pricing.md#healthcare-model-configurations) for GPT-6.3 Astra, GPT-6.1 Terra, and GPT-6 Luna in the Responses API. When these models use [web search](https://developers.openai.com/api/docs/guides/tools-web-search.md), they search a dedicated index of medical sources.

### November, 2026

#### Nov 17

Feature · Model: gpt-6.2-astra · Model: gpt-6.2-sol · API: v1/responses · API: v1/chat/completions

Use [GPT-6.2 Astra](https://developers.openai.com/api/docs/models/gpt-6.2-astra) for demanding reasoning and coding tasks, or [GPT-6.2 Sol](https://developers.openai.com/api/docs/models/gpt-6.2-sol) for everyday coding and agent workflows. Both models support the Responses API and Chat Completions. Tool calling requires the Responses API.

GPT-6.2 changes how the Responses API preserves reasoning when you edit a conversation’s prefix and how it handles the top-level `instructions` field. See the [GPT-6.2 migration guide](https://developers.openai.com/api/docs/guides/latest-model/gpt-6.2-astra.md#migration-quickstart) for details and recommended updates to your integration.

#### Nov 17

Feature · Model: gpt-6.2-astra · Model: gpt-6.2-sol · Model: gpt-6.1-terra · Model: gpt-6-luna · API: v1/responses

Choose a two-hour or eight-hour [background completion window](https://developers.openai.com/api/docs/guides/background.md#use-discounted-completion-windows) in the Responses API public beta. Model token rates are 30% lower than Standard for the two-hour window and 40% lower for the eight-hour window.

New models will not support [Flex processing](https://developers.openai.com/api/docs/guides/flex-processing.md). Flex remains available on supported models while the beta winds down.

### September, 2026

#### Sep 25

Fix · Model: gpt-6-sol · Model: gpt-6-luna

Fixed a bug in image encoding that degraded image understanding in [GPT-6 Sol](https://developers.openai.com/api/docs/models/gpt-6-sol) and [GPT-6 Luna](https://developers.openai.com/api/docs/models/gpt-6-luna). This update improves results on visual tasks in the API and Codex, including computer use.

If your use cases involve image inputs, we recommend rerunning your evaluations and retrying workflows affected by the issue.

### August, 2026

#### Aug 7

Feature · Model: gpt-5.6-cyber · Model: gpt-daybreak-red-latest · Model: gpt-daybreak-blue-latest · API: v1/responses

Daybreak now offers two access tiers for approved defenders: Daybreak Blue and Daybreak Red. Use them to move from security findings to validated fixes in explicitly authorized engagements.

Start with Daybreak Blue for most defensive security work. It provides access to general-purpose models such as GPT-5.6 Sol for vulnerability discovery, secure code review, detection engineering, incident response, malware analysis, and patch validation. Read more [here](https://developers.openai.com/api/docs/models/gpt-daybreak-blue-latest).

Daybreak Red provides separately approved access to purpose-trained models such as [GPT-5.6 Cyber](https://developers.openai.com/api/docs/models/gpt-5.6-cyber) for authorized vulnerability reproduction, exploit validation, penetration testing, red teaming, and complex system analysis.

These models require separate approval and provisioning. You can apply to join the Daybreak program [here](https://openai.com/daybreak/). More details on pricing [here](https://developers.openai.com/api/docs/pricing.md).

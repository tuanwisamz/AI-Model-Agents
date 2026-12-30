## December 22, 2026 {#12-22-2026}

*   **Agent templates, stateful managed agents, and `base_environment`
    deprecation (effective January 15, 2027)**: Released versioned
    [Agent templates](/docs/custom-agents#agent-templates)
    (`/v1beta/agents/templates`), `PATCH /v1beta/agents/{id}`, and persistent
    agent-owned environments (`environment` and `environment_id` on `Agent`) on
    `v1beta`. Managed agents created with `environment` or from a `template`
    provision a persistent sandbox reused automatically across interactions
    (omit `environment` on `interactions.create` to resume it, and deleting the
    agent deletes its owned environment).

    `Agent.base_environment` is now deprecated and scheduled for removal on
    **January 15, 2027**. Existing `base_environment` calls continue to work
    unchanged during the transition window, but cannot be combined with
    `environment` or `template` on the same create call. Review
    [Migrating from `base_environment`](/docs/custom-agents#migrating-from-base-environment)
    before switching: single-user persistent agents can switch to `environment`,
    while multi-user or multi-tenant agents should move to Agent templates so
    each user gets an isolated environment.

## December 18, 2026 {#12-18-2026}

*   **Gemini Helium (`gemini-helium`) generally available (GA)**: Released
    [Gemini Helium](/docs/models/gemini-helium) (`gemini-helium`) on both
    the free and paid tiers in Google AI Studio and the Gemini API (across both
    the Interactions API and `generateContent`). Succeeding `gemini-4-hydrogen`,
    Helium delivers best-in-class intelligence with speed and efficiency for
    high-volume workloads, parallel subagents, computer use, coding, and complex
    everyday tasks. It provides a unified 1M-token context window (with a 64K-token per-request
    default), five configurable
    [thinking levels](/docs/thinking) (`minimal` for near-off thinking, `low`,
    `medium`, `high` default, and `xhigh`), default `"auto"` video processing,
    and streamlined default PDF page-image extraction (`page_image` only by
    default; set `content_layers` to `["page_image", "page_text"]` to include
    extracted text alongside page images—passing `["page_text"]` alone omits
    rendered page images, and explicitly requesting `page_text` bills extracted
    text tokens). See
    [What's new in Gemini Helium](/docs/whats-new-gemini-helium),
    [Pricing](/docs/pricing#gemini-helium), and
    [Batch API rate limits](/docs/rate-limits#batch-api).

## December 15, 2026 {#12-15-2026}

*   **Gemini 4 Argon deprecation**: `gemini-4-argon` is
    [deprecated](/docs/deprecations#gemini-4-models) and is no longer available
    to select in Google AI Studio. Effective December 15, 2026, API requests to
    `gemini-4-argon` from existing projects automatically route to
    [`gemini-4-carbon`](/docs/models/gemini-4-carbon) at
    [Gemini Carbon rates](/docs/pricing#gemini-4-carbon). New projects cannot
    call `gemini-4-argon`. Update your model string to `gemini-4-carbon`, or use
    [`gemini-4-neon`](/docs/models/gemini-4-neon) for faster responses. Review
    the
    [Gemini Carbon migration guide](/docs/whats-new-gemini-4-carbon#migrate-from-gemini-4-argon).

## December 1, 2026 {#12-01-2026}

*   **Gemini Carbon and Gemini 4 Argon standard pricing**: The introductory
    pricing period for [Gemini Carbon](/docs/models/gemini-4-carbon)
    (`gemini-4-carbon`) and [Gemini 4 Argon](/docs/models/gemini-4-argon)
    (`gemini-4-argon`) ended on November 30, 2026. Standard paid-tier rates are
    now $4.00 per 1M input tokens, $20.00 per 1M output tokens (including
    thinking tokens), and $0.20 per 1M cached input tokens, with corresponding
    Batch, Flex, and Priority rates. See
    [Gemini Carbon pricing](/docs/pricing#gemini-4-carbon) and
    [Gemini 4 Argon](/docs/models/gemini-4-argon).

## November 4, 2026 {#11-04-2026}

*   **Voice remixing for Gemini 3.8 TTS**: Released
    [Voice remixing](/docs/voice-remixing), which lets you modify an existing
    prebuilt or [designed](/docs/voice-design) voice using natural-language
    instructions to create a new, independent stored voice. Use
    `POST /v1beta/voices` with `gemini-3.8-flash-tts` (or remix interactively in
    [Google AI Studio](https://aistudio.google.com/generate-speech)) to generate
    a `voice_...` ID, then synthesize speech with
    [Gemini 3.8 Flash TTS](/docs/models/gemini-3.8-flash-tts) or
    [Gemini 3.8 Flash-Lite TTS](/docs/models/gemini-3.8-flash-lite-tts). See the
    [Voice remixing guide](/docs/voice-remixing) to get started.

## October 27, 2026 {#10-27-2026}

*   **Gemini API CLI (`gemini-api`) beta**: Released the [Gemini API
    CLI](/docs/cli) (`gemini-api`), a stateless, zero-dependency command-line
    client for AI coding agents, scripts, and CI pipelines. Use `gemini-api` on
    the [Interactions API](/docs/interactions-overview) to generate text and
    media, analyze files, and run [Gemini managed agents](/docs/agents). See the
    [Gemini API CLI guide](/docs/cli) to get started, and [GitHub
    Releases](https://github.com/google-gemini/gemini-api-cli/releases) for
    ongoing CLI release notes.

## September 22, 2026 {#09-22-2026}

*   **Gemini 3.8 Flash TTS and Gemini 3.8 Flash-Lite TTS generally available
    (GA)**: Released our next-generation text-to-speech (TTS) audio models and
    the Gemini API Voices endpoint (`/v1beta/voices`):

    *   **[Gemini 3.8 Flash TTS](/docs/models/gemini-3.8-flash-tts)
        (`gemini-3.8-flash-tts`)**: Flagship creative TTS model engineered for
        studio-grade voice fidelity, nuanced acting, regional dialects, and
        long-form multi-turn stability.
    *   **[Gemini 3.8 Flash-Lite TTS](/docs/models/gemini-3.8-flash-lite-tts)
        (`gemini-3.8-flash-lite-tts`)**: Fast, cost-efficient TTS model built to
        replace `gemini-3.1-flash-tts-preview` for high-throughput production
        and real-time voice agent cascades.
    *   **[Voice design](/docs/voice-design),
        [Voice replication](/docs/voice-replication), and the
        [Extended Voice Library](/docs/speech-generation#voice-library)**:
        Create persistent custom vocal personas from text prompts, replicate
        voices with consent verification, and query 150+ prebuilt and custom
        voices.

    See the [Text-to-speech guide](/docs/speech-generation) to get started.

## July 30, 2026 {#07-30-2026}

*   **Gemini Robotics ER 2 in public preview**: Released two new embodied
    reasoning model endpoints for robotics:

    *   `gemini-robotics-er-2-preview`: Advanced spatial reasoning, agentic code
        execution, multi-step tool orchestration, video moment finding, progress
        classification, and multi-robot coordination.
    *   `gemini-robotics-er-2-streaming-preview`: Optimized for real-time text
        streaming using the Live API, enabling low-latency robot agents with
        bidirectional audio and video input.

    Both model endpoints accept text, image, video, and audio inputs and support
    function calling with blocking behavior for physical robot actions. To get
    started, see the [Gemini Robotics ER overview](/docs/robotics-overview).
    For real-time streaming use cases, see [Robotics with
    streaming](/docs/robotics-streaming).

## April 15, 2026 {#04-15-2026}

*   Launched [Gemini 3.1 Flash TTS
    Preview](/docs/models/gemini-3.1-flash-tts-preview), our cost-efficient,
    expressive, and steerable text to speech model. Read the
    [Text-to-Speech](/docs/speech-generation) docs to learn more.

## April 2, 2026 {#04-02-2026}

*   Released `gemma-4-26b-a4b-it` and `gemma-4-31b-it`, available on [AI
    Studio](https://aistudio.google.com) and through the Gemini API, as part of
    the [Gemma 4](https://gemma.ai/models/gemma-4/) launch.

## January 29, 2026 {#01-29-2026}

*   Launched support for the Computer Use tool in `gemini-3-pro-preview` and
    `gemini-3-flash-preview`.

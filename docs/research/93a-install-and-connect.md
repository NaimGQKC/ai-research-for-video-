# 93a - From "I heard about it" to "my AI makes my videos"

Web reading only, 29 December 2026. Nothing was installed or tried.

**How sure:** [R] = I opened the page (many came back as a machine summary, so check the exact words before quoting them). [S] = only seen in a search result. [G] = my guess or design idea.
**MCP** = the plug that lets a chatbot use an outside tool. **Remote** = the tool lives on a website. **Local** = it runs on the user's own computer.

## Short answer

1. **The first video must not need MCP.** One box on our page: type a sentence, press Make. Connecting an AI is step two. [G]
2. **Web version: the easiest real connection is Claude.** We can make a "Connect to Claude" button that fills in everything, and it works on the free plan (one own connector). [R]
3. **ChatGPT is harder today.** By hand it takes about 8 steps on a computer, and it is unclear if Free and Plus accounts may do it. The clean way is to get listed in ChatGPT's plugin directory. [R]
4. **Claude's directory is closed to us.** Its rules refuse tools that make video or audio with AI. The button above still works. [R]
5. **Laptop version: Microsoft Store.** Free account, free signing, no scary blue warning. [R]
6. **Everybody else: copy and paste.** A "Copy instructions for my AI" button works with every chatbot, free, on a phone. [G]

## 1. Which AI apps accept our own tool today

| App | Remote (web) | Local (own computer) | Plans | Phone | Steps |
|---|---|---|---|---|---|
| Claude | Yes [R] | Yes, desktop app [R] | Remote: all, Free = one connector [R]. Local: signed in, no plan named [R] | Works there once added [R] | About 4 clicks with a ready-made link [R link, G count] |
| ChatGPT web | Yes [R] | Only through a tunnel [R] | Help page names only Business, Enterprise, Edu [R]; staff said "all eligible users" [R] | No, web only [R] | About 8, with a risk tick-box [R] |
| ChatGPT desktop app | Yes [R] | Yes: Settings > MCP servers > Add server [R] | Codex, which shares this setting, is on Free and Go [R]; Free for this exact use not confirmed | No [G] | About 6 plus a restart [R] |
| Gemini app | Yes [R] | No [G] | No plan named, but **US only, 18+, English only**, personal account [R] | Works after adding on a computer [R] | About 6 [R] |
| Grok | Yes [R] | Only through a tunnel [R] | Page says connectors are for all users [R]; a third party says own ones are paid [S] | Not stated [R] | About 4 [R] |
| Perplexity | Yes [R] | No, not in the Mac app [R] | Pro, Max, Enterprise [S] | Can show it; adding not stated [R] | About 7 [R] |
| Microsoft Copilot (personal) | Not found: only Microsoft and Google services listed [R] | Not found | - | - | - |
| Cursor and similar | Not checked | Yes, one-click link [R] | Not checked | No [G] | 1 to 2; for programmers, not our users |
| LM Studio (free local chatbot) | Yes [S] | Yes, "Add to LM Studio" button [S] | Free [G] | No | 1 to 2, but needs a big model too |

Sources: [Claude, add by address](https://claude.com/docs/connectors/custom/add-unlisted.md), [Claude, all devices](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp), [ChatGPT help](https://help.openai.com/en/articles/12584461), [ChatGPT steps](https://developers.openai.com/apps-sdk/deploy/connect-chatgpt), [OpenAI staff, 1 Oct and 7 Nov](https://community.openai.com/t/developer-mode-missing-from-security-login-on-chatgpt-pro/1402157.md), [ChatGPT desktop](https://learn.chatgpt.com/docs/extend/mcp.md), [Codex plans](https://help.openai.com/en/articles/11369540-codex-usage-limits), [Gemini](https://support.google.com/gemini/answer/17209137), [Grok](https://docs.grok.com/grok/connectors), [Grok paid claim](https://skillsplayground.com/integrations/grok/), [Perplexity steps](https://www.perplexity.ai/help-center/en/articles/13915507-adding-custom-remote-connectors.md), [Perplexity local](https://www.perplexity.ai/help-center/en/articles/11502712-local-and-remote-mcps-for-perplexity.md), [Perplexity plans](https://www.conductor.com/docs/mcp/perplexity/), [Copilot](https://support.microsoft.com/en-us/microsoft-copilot/connecting-microsoft-copilot-to-other-services), [Cursor link](https://docs.grok.com/build/agents-window/mcp/install-links), [LM Studio](https://lmstudio.ai/docs/app/mcp/deeplink).

**Three limits that shape our tool**
- **Do not make the chat wait.** Claude stops a tool after 240 seconds [[R]](https://claude.com/docs/connectors/building/index.md); ChatGPT desktop after 60 by default [[R]](https://learn.chatgpt.com/docs/extend/mcp.md). Our video takes minutes. Answer at once with a job number and a link; a second tool says "ready?".
- **The filmed clip cannot come through the chat.** Own connectors get no files from Claude [[R]](https://support.claude.com/en/articles/18534325-send-files-to-connected-apps-and-save-files-from-them). Film or upload on our page.
- **The address must be public** and use the normal secure port (443) for Claude [[R]](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp).

The Claude button is a normal link with our name and address inside: `https://claude.ai/customize/connectors?modal=add-custom-connector&connectorName=NAME&connectorUrl=ADDRESS`. The user still checks and confirms [[R]](https://claude.com/docs/connectors/building/directory-vs-custom.md). HeyGen's guide says a paid Claude plan is needed [[R]](https://developers.heygen.com/docs/mcp/claude-web); Claude's own pages say Free is enough. I trust Claude's pages, but test it.

## 2. Claude Desktop bundles (.mcpb = one file you double-click)

| Question | Answer |
|---|---|
| What can be inside | Node, Python, a ready program, or "uv" (Claude fetches Python itself) [[R]](https://github.com/modelcontextprotocol/mcpb/blob/main/MANIFEST.md) |
| Which one | Node is "strongly recommended", it ships with Claude [[R]](https://claude.com/docs/connectors/building/mcpb.md). Plain Python cannot carry compiled parts well [[R]](https://github.com/modelcontextprotocol/mcpb/blob/main/README.md) |
| Size limit | None found on the pages I read |
| Warning if unsigned | None described on the pages I read; the user sees a details and permissions screen [[R]](https://claude.com/docs/connectors/building/mcpb.md) |
| Directory | **No longer accepts these files**; the listing type is being dropped [[R]](https://claude.com/docs/directory/publish.md) |
| Known trouble on Windows | uv still installing when Claude connects, then an endless loop (March, closed without a fix) [[R]](https://github.com/anthropics/claude-code/issues/38266). Install window closing silently (June, still open when read) [[R]](https://github.com/modelcontextprotocol/mcpb/issues/281) |

**So:** never put our models or Python in the bundle. Make it a tiny Node messenger that talks to our installed app. [G]

## 3. The directories

| | ChatGPT plugin directory | Claude directory |
|---|---|---|
| AI video allowed? | Yes in practice: [HeyGen is listed](https://chatgpt.com/plugins/plugin_asdk_app_69418aad55e08191aa5e437b649ca2e4) with avatars and voice cloning [R] | **No**: "Generate images, video, or audio through AI models" is not accepted [[R]](https://claude.com/docs/connectors/building/review-criteria.md), same in the [policy](https://support.claude.com/en/articles/13145358-anthropic-software-directory-policy) [R] |
| Who can submit | Verified person or company [[R]](https://developers.openai.com/apps-sdk/app-submission-guidelines) | Any paid Claude plan [[R]](https://claude.com/docs/directory/publish.md) |
| What they want | Public address, privacy and terms pages, 5 good and 3 bad test cases, a demo video [[R]](https://developers.openai.com/apps-sdk/deploy/submission); a demo login without extra codes [[R]](https://developers.openai.com/apps-sdk/app-submission-guidelines) | Not relevant for us |
| Review time | No promise. Users report 2 weeks to 4 months [[R]](https://community.openai.com/t/app-review-process-timelines-for-chatgpt-app-store/1378947) | Not fixed [R] |
| Real people | No face or voice without consent [[R]](https://openai.com/policies/usage-policies/); no impersonation [R] | No separate rule found |
| Money | No selling subscriptions or credits inside [[R]](https://developers.openai.com/apps-sdk/app-submission-guidelines). Fine while we are free | - |
| Local tools | Approved partners only [[R]](https://developers.openai.com/plugins/deploy/desktop-only) | Only inside a plugin [R]; the AI video rule should still apply [G] |

A HeyGen **editing** tool (HyperFrames) is in Claude's directory; its avatar tool did not show up in my directory search. That fits the rule. We should not dress ours up as "editing" to get in.
Whether ChatGPT plugins work everywhere in Europe: not settled, sources disagree [S]. Consent for us: one tick plus a spoken "this is me" in the filmed clip. [G]

## 4. Installing heavy AI on a laptop

| App | What it does | What goes wrong |
|---|---|---|
| ComfyUI Desktop | Shows the card it found, download size and free space; **nothing downloads until you click Install**; "Try again" button [[R]](https://docs.comfy.org/installation/desktop/windows.md) | Card not found = old driver; a broken update closed the app at every start [[R]](https://docs.comfy.org/installation/desktop/faq.md) |
| Ollama | No admin rights; 4 GB plus models; names the oldest driver allowed [[R]](https://docs.ollama.com/windows) | Moving models off the C: drive needs a hidden Windows setting [[R]](https://docs.ollama.com/windows) |
| LM Studio | Advises 16 GB memory and a 4 GB card [[R]](https://lmstudio.ai/docs/app/system-requirements) | Failed big downloads, often a firewall [[S]](https://markaicode.com/errors/lm-studio-model-download-failed-fix/) |
| Jan | Settings page shows the card [[R]](https://docs.jan.ai/desktop/troubleshooting) | Half-downloaded models; RTX 20 and GTX 16 cards broke in one version [[R]](https://docs.jan.ai/desktop/troubleshooting) |
| Pinokio | Builds each tool on the user's machine | Endless re-download loop from a folder permission problem [[R]](https://github.com/pinokiocomputer/pinokio/issues/900) |

I did not find a proper count of complaints, so this table is examples, not statistics.
**Copy:** card check before any download, size and time shown, drive choice, resume after a break, check each file, one "Try again". **Avoid:** building Python on the user's machine. [G]

**Windows warning and signing**

| Way | Cost | Blue "Windows protected your PC" warning? |
|---|---|---|
| **Microsoft Store, MSIX package** | Free account [[R]](https://learn.microsoft.com/en-us/windows/apps/publish/partner-center/partner-center-developer-account), free signing, up to 25 GB [[R]](https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msix/app-package-requirements) | **Never** [[R]](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation) |
| Store, normal .exe | We must sign it; no downloads during setup [[R]](https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msi/app-package-requirements) | Never |
| Azure Artifact Signing | From $9.99 a month [[R]](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation). EU: **companies only**; single persons only in US and Canada [[R]](https://learn.microsoft.com/en-us/azure/artifact-signing/quickstart) | Yes at first: weeks and hundreds of installs |
| Certum open source | 69 euro set with card and reader [[R]](https://shop.certum.eu/open-source-code-signing.html) | Yes at first |
| Expensive EV certificate | - | Yes at first, it **no longer helps** [[R]](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation) |
| No signing | 0 | Yes, every version; Smart App Control can block it fully [R, same page] |

Store points: a private-person account is for work outside your trade; a business needs the company account, also free [R, account page]. We must declare live AI content (rule 11.16) and must not download code that changes what the app does (10.2.2) [[R]](https://learn.microsoft.com/en-us/windows/apps/publish/store-policies). Downloading only model files after install looks allowed, but no page says it plainly [G]. Whether our Python and card code run inside an MSIX package is untested. [G]
**Mac:** 99 dollars a year [[R]](https://developer.apple.com/programs/whats-included/), and Apple's check (notarisation) is needed outside their store [G, Apple's page did not load]. Macs have no NVIDIA card, so skip Mac and send those people to the web version.

## 5. People without a paid AI

| Way | Cost | Catch |
|---|---|---|
| **Copy and paste**: we copy the instructions, any free chatbot writes, they paste back | 0 | Two extra steps, but works for everyone [G] |
| We pay a small model | Gemini 2.5 Flash-Lite, $0.10 in and $0.40 out per million words-pieces [[R]](https://aistudio.google.com/docs/pricing): about **$0.60 per 1,000 scripts** (my sum, 2,000 in and 1,000 out each) | Not zero, but close |
| Gemini free level | 0 | **Not allowed for users in Europe**: paid service only [[R]](https://aistudio.google.com/docs/terms); free use also trains Google's models [R] |
| Cloudflare, Groq, Mistral free levels | 0 | Daily limits; Mistral's is meant for trying out [[S]](https://openrouter.ai/blog/tutorials/free-llm-apis-compared/). Terms not read |
| Small writer model in the laptop app | 0 | Extra download; must leave the card before the face starts; Spanish quality untested [G] |
| Chrome's built-in model | 0 | Computer only, 22 GB free disk; does speak Spanish [[R]](https://developer.chrome.com/docs/ai/get-started.md). A bonus, not a plan |
| **"Sign in with ChatGPT"** in our own window | Uses the person's ChatGPT plan | Written for **open-source and locally run apps** [[R]](https://developers.openai.com/siwc/token-sharing-open-source.md); a paid or web-hosted one must ask first. Help page says supported open-source tools are open to all ChatGPT users [[R]](https://help.openai.com/en/articles/20001542). Still a preview |

The last one could beat MCP for the laptop version: one login, no settings. It means publishing our code as open source.

## Recommended path A: web version (all minutes are my guesses)

| Step | What the person does | Minutes |
|---|---|---|
| 1 | Opens our page, "Continue with Google" or email link | 0.5 |
| 2 | Films or uploads one clip, ticks "this is me" | 2 to 3 |
| 3 | Types one sentence, presses Make. **First video without any AI account** | 0.5, then waiting |
| 4 | Under the finished video: "Let your own AI do this" > **Claude** | 0.1 |
| 5 | Claude opens filled in > Continue > Add > Connect > Allow on our page | 1 to 2 |
| 6 | Back in Claude, on the phone too: "Make a video about our winter opening hours" | 0.5 |

About 5 to 7 minutes of work. **ChatGPT button until we are listed:** offer copy and paste first, and "advanced, on a computer": chatgpt.com/plugins > + > Add custom MCP server > name and address > sign-in > tick the warning > Create as a plugin > install (3 to 5 minutes, may be missing on their plan). **After listing:** Install > Connect > Allow (about 1 minute).

## Recommended path B: free laptop version (Windows with an NVIDIA card)

| Step | What the person does | Minutes |
|---|---|---|
| 1 | Our page says plainly "needs NVIDIA, 6 GB"; "not sure?" leads to the web version | 0.5 |
| 2 | Microsoft Store > Get > Open | 2 |
| 3 | App checks card, driver and disk, shows size and time, one Install button | 0.5 |
| 4 | Models download, can stop and go on. 10 GB = about 13 min at 100 Mbit/s, 27 at 50 (our real size is not measured) | 15 to 30, waiting |
| 5 | Films one clip meanwhile, types one sentence, presses Make | 3, then waiting |
| 6 | "Connect my AI" > Claude: our small file opens in Claude Desktop > Install | 1 |
| 6b | Or ChatGPT desktop: Settings > MCP servers > Add server > paste one line > Save > Restart | 2 to 3 |

About 10 minutes of work and up to 30 of waiting. The laptop must be on.
**Later, and better [G]:** let the laptop fetch jobs from our web address. Then the same Claude button works for both versions, also from the phone, and we only pass text along. This avoids the bundle problems, but needs a small server.

## Avoid

- Asking for MCP, an API key or a settings file before the first video.
- Promising "works with ChatGPT" or "works with Gemini" now (Gemini: US and English only).
- Building the plan on Claude's directory, or paying for an EV certificate.
- A tool that keeps the chat waiting for the video.
- Telling people to click "Run anyway", or to set tools to "always allow" without a reason.

## Check by hand before building (about 1 hour)

1. Free Claude account: does the ready-made link work from start to end, also on the phone afterwards?
2. Free and Plus ChatGPT accounts in Spain: is "Add custom MCP server" there? Can they install the HeyGen plugin?
3. Does our app start and see the card inside an MSIX package?

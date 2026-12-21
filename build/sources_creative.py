"""Sources for every block of The Daily Hook Rate, the creative team's paper (AI creative designers and creative
strategists). Same shape as sources.py: (id, name, url, weight, filtered[, sub]). Feeds checked 18 Dec 2026.

Blocks: creative (ad creative in ad tech), genai (generative AI, with sub-tabs), strategy (creative strategy and
tactics), video (making video with generative AI), playables (playable ad production), adtech (DSPs and rivals),
inspiration (design, campaigns, motion and Japan).
"""
from .sources import COMPETITORS, DSP, PRESS, bing, q, topic

# Stock-market and puzzle noise only. Words like "upgrade" or "rating" stay allowed here: models get upgrades.
STOCK_NOISE = ["stock price", "share price", "price target", "stock forecast", "stock quote", "shares of", "zacks",
               "nasdaq:", "nyse:", "earnings call transcript", "buy or sell", "13f", "insider selling", "short interest",
               "stock:", "stock is", "stock has", "stock to", "stocks to", "investor lawsuit", "dividend", "should you buy",
               "class a common", "free cash flow", "bull case", "bear case", "stock", "stocks", "target price",
               "return on equity", "tokenized", "market cap", "shares hit", "52-week", "cuts rating", "earnings per share", "eps", "quordle", "wordle",
               "answers and hints", "hints and answers", "crossword", "spacex", "falcon 9", "nasa", "hbo max", "aktie",
               "basketball", "football", "soccer", "horoscope", "black friday deal", "deals:", "% off", "coupon",
               # not for a morning paper, and homonyms (rockets, cars, "playable on Switch")
               "arrested", "suicide", "shooter", "shooting", "killed", "murder", "gambling", "scorpios", "tv spot",
               "rocket", "launch pad", "satellite", "starship", "booster", "cam phaser", "playable on", "now playable",
               "playable character", "playable characters", "playable demo", "is playable", "fully playable",
               "playable at", "cable news", "求人", "ugc net", "south-south awards", "awards names"]
NOISE_SOURCES = ["marketscreener", "stocktitan", "stock traders daily", "kalkine", "kalkine media", "marketbeat",
                 "investing.com", "tipranks", "seeking alpha", "zacks", "barron's", "quiverquant", "stockinvest",
                 "simply wall st", "the motley fool", "motley fool", "benzinga", "insidermonkey", "yahoo finance",
                 "fool.com", "gurufocus", "ad hoc news", "ainvest", "tradersunion", "github", "x", "linkedin", "moomoo",
                 "tradingview", "scanx", "binance", "coinpaper", "tokenpost", "newsbreak", "stockstory", "stocktwits",
                 "finviz", "chosunbiz", "cryptonews", "morningstar", "nasdaq.com", "facebook", "instagram", "youtube",
                 "reddit", "wikipedia", "sportskeeda", "trefis", "markets insider", "nasdaq", "globenewswire",
                 "simplywall.st", "openpr", "openpr.com", "einpresswire", "ein presswire", "pr newswire", "prnewswire",
                 "business wire", "accesswire", "medium", "newswire", "issuewire", "issuewire.com", "azcentral.com", "ntnu",
                 "tastylive"]

# Company searches whose headline must name the company (see news.block_items).
COMPANIES = ["AppLovin", "Moloco", "Liftoff", "Mintegral", "Unity Ads", "Digital Turbine", "InMobi", "Smadex"]
MEDIATORS = []
DSPS = ["The Trade Desk", "Remerge", "Adikteev", "Kayzen", "Bigabid", "Appier", "Jampp", "Aarki", "YouAppi",
        "AppsFlyer"]


def press(rows, filtered=True, sub=""):
    return [(f"press-{r[0]}", r[1], r[2], r[3], filtered) + ((sub,) if sub else ()) for r in rows]


def yt(sid, name, channel, weight, filtered=False, sub="How-to"):
    return (f"yt-{sid}", name, f"https://www.youtube.com/feeds/videos.xml?channel_id={channel}", weight, filtered, sub)


def topics(prefix, queries, weight=0.75, sub="", **kw):
    return [s + ((sub,) if sub else ()) for s in topic(prefix, queries, weight, **kw)]


AD_PRESS = [p for p in PRESS if p[0] in ("adexchanger", "exchangewire", "digiday", "adweek", "videoweek", "martech",
                                         "mktbrew", "mmreads", "techcrunch")]
GAME_PRESS = [p for p in PRESS if p[0] in ("pgbiz", "mobilegamer", "gibiz", "gamedev", "gamesbeat", "naavik", "dof",
                                           "gamigion", "gwo", "app2top", "lancaric")]
AI_PRESS = [
    ("thedecoder", "The Decoder", "https://the-decoder.com/feed/", 1.0),
    ("tc-ai", "TechCrunch", "https://techcrunch.com/category/artificial-intelligence/feed/", 0.9),
    ("verge-ai", "The Verge", "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml", 0.9),
    ("ars-ai", "Ars Technica", "https://arstechnica.com/ai/feed/", 0.8),
    ("vb-ai", "VentureBeat", "https://venturebeat.com/category/ai/feed/", 0.8),
    ("wired-ai", "WIRED", "https://www.wired.com/feed/tag/ai/latest/rss", 0.7),
    ("mittr", "MIT Technology Review", "https://www.technologyreview.com/topic/artificial-intelligence/feed", 0.7),
    ("rundown", "The Rundown AI", "https://rss.beehiiv.com/feeds/2R3C6Bt5wj.xml", 0.7),
    ("bensbites", "Ben's Bites", "https://www.bensbites.com/feed", 0.6),
    ("lwiai", "Last Week in AI", "https://lastweekin.ai/feed", 0.6),
    ("oneuseful", "One Useful Thing", "https://www.oneusefulthing.org/feed", 0.6),
    ("latent", "Latent Space", "https://www.latent.space/feed", 0.5),
    ("importai", "Import AI", "https://importai.substack.com/feed", 0.5),
    ("marktechpost", "MarkTechPost", "https://www.marktechpost.com/feed/", 0.4),
]
AI_LABS = [
    ("openai", "OpenAI", "https://openai.com/news/rss.xml", 0.9),
    ("google-ai", "Google", "https://blog.google/technology/ai/rss/", 0.8),
    ("deepmind", "Google DeepMind", "https://deepmind.google/blog/rss.xml", 0.8),
    ("elevenlabs", "ElevenLabs", "https://elevenlabs.io/blog/rss.xml", 0.5),
    ("comfy", "ComfyUI", "https://blog.comfy.org/feed", 0.6),
    ("replicate", "Replicate", "https://replicate.com/blog/rss", 0.5),
    ("fal", "fal", "https://blog.fal.ai/rss/", 0.5),
]
DESIGN_PRESS = [
    ("itsnicethat", "It's Nice That", "https://feeds.feedburner.com/itsnicethat/SlXC", 1.0),
    ("creativeboom", "Creative Boom", "https://www.creativeboom.com/feed/", 0.9),
    ("abduzeedo", "Abduzeedo", "https://abduzeedo.com/rss.xml", 0.7),
    ("printmag", "PRINT", "https://www.printmag.com/feed/", 0.7),
    ("dieline", "Dieline", "https://thedieline.com/feed/", 0.6),
    ("fastco", "Fast Company", "https://www.fastcompany.com/co-design/rss", 0.7),
    ("creativebloq", "Creative Bloq", "https://www.creativebloq.com/feeds.xml", 0.6),
]
CREATIVE_TOOLS = [
    ("segwise", "Segwise", "https://segwise.ai/blog/rss.xml", 0.8),
    ("appagent", "AppAgent", "https://appagent.com/feed/", 0.7),
    ("admiral", "Admiral Media", "https://admiral.media/feed/", 0.6),
    ("craftsman", "Craftsman+", "https://www.craftsmanplus.com/feed/", 0.7),
]
MMPS = [
    ("liftoff", "Liftoff", "https://liftoff.ai/feed/", 0.7),
    ("appsflyer", "AppsFlyer", "https://www.appsflyer.com/feed/", 0.6),
    ("singular", "Singular", "https://www.singular.net/feed/", 0.6),
]

CREATIVE_KW = ["creative", "creatives", "ad creative", "ugc", "creator", "creators", "campaign", "campaigns", "spot",
               "commercial", "storytelling", "ad format", "ad formats", "video ad", "video ads", "dco", "dynamic creative",
               "creative automation", "generative", "ai-generated", "ai ad", "ai ads", "design", "designer", "designers",
               "influencer", "influencers", "cannes", "super bowl", "tagline", "rebrand", "production", "studio",
               "agency", "agencies", "art director", "copywriter", "brand film", "playable", "end card", "shorts",
               "reels", "tiktok", "advertising", "ads", "ad", "brand", "brands", "marketing", "marketers"]
CREATIVE_STRICT = ["creative", "creatives", "ugc", "creator", "creators", "campaign", "campaigns", "spot", "commercial",
                   "storytelling", "ad format", "ad formats", "video ad", "video ads", "dco", "generative", "ai-generated",
                   "ai ad", "ai ads", "design", "designer", "designers", "influencer", "influencers", "cannes",
                   "super bowl", "tagline", "rebrand", "production", "studio", "art director", "copywriter", "playable",
                   "shorts", "reels"]

STRATEGY_KW = ["creative strategy", "creative strategist", "creative strategists", "creative testing", "hook", "hooks",
               "hook rate", "thumbstop", "thumb-stop", "creative fatigue", "ad fatigue", "ugc", "concepts", "angles",
               "messaging", "performance creative", "creative analytics", "creative intelligence", "winning ads",
               "winning creatives", "ad testing", "a/b test", "a/b testing", "creative brief", "storytelling", "roas",
               "ipm", "ctr", "creative trends", "ad library", "creative insights", "motivations", "personas",
               "user acquisition", "meta ads", "facebook ads", "tiktok ads", "advantage+", "andromeda",
               "creative diversification", "creatives", "ad creative", "ad creatives", "playable", "playables",
               "tactics", "playbook", "creative production", "creative team", "creative teams", "creative ops"]
STRATEGY_STRICT = ["creatives", "creative strategy", "creative strategist", "creative testing", "creative fatigue",
                   "creative trends", "creative intelligence", "creative analytics", "performance creative", "ad creative",
                   "ad creatives", "creative production", "creative team", "creative teams", "hook", "hooks", "thumbstop",
                   "ugc", "concepts", "angles", "messaging", "ad testing", "a/b test", "a/b testing", "ad library",
                   "personas", "meta ads", "facebook ads", "tiktok ads", "advantage+", "andromeda", "playable",
                   "playables", "ad fatigue", "winning ads", "tactics", "playbook", "user acquisition"]

VIDEO_KW = ["veo", "sora", "kling", "runway ai", "runway ml", "runwayml", "runway gen", "runway's", "runway aleph",
            "runway launches", "runway releases", "runway unveils", "runway raises", "seedance", "luma ai", "luma ray",
            "dream machine", "pika labs", "pika ai", "hailuo", "minimax", "wan ai", "wan 2", "wan 3", "wan2", "happywan",
            "ltx", "hunyuan", "higgsfield", "heygen", "synthesia", "lip sync", "lipsync", "lip-sync", "text-to-video",
            "image-to-video", "video-to-video", "ai video", "ai videos", "video model", "video models",
            "video generation", "video generator", "video generators", "ai film", "ai films", "ai filmmaking",
            "ai filmmaker", "ai-generated video", "ai-generated videos", "ai-generated ad", "ai-generated ads",
            "ai-generated commercial", "ai commercial", "ai avatar", "ai avatars", "comfyui", "grok imagine",
            "gemini omni", "muse video", "pixverse", "vidu", "moonvalley", "firefly video", "midjourney video",
            "flux video", "character consistency", "generative video", "ai animation", "ai vfx", "ai storyboard"]
VIDEO_STRICT = ["video", "videos", "film", "films", "filmmaking", "filmmaker", "filmmakers", "animation", "vfx",
                "veo", "sora", "kling", "seedance", "hailuo", "happywan", "ltx", "hunyuan", "higgsfield", "heygen",
                "synthesia", "lip sync", "lipsync", "lip-sync", "text-to-video", "image-to-video", "comfyui", "pixverse",
                "vidu", "moonvalley", "dream machine", "runway", "avatar", "avatars", "commercial", "storyboard"]

PLAYABLE_KW = ["playable", "playables", "playable ad", "playable ads", "interactive ad", "interactive ads",
               "interactive end card", "end card", "end cards", "html5", "mraid", "mini game", "mini games", "mini-game",
               "mini-games", "minigame", "minigames", "instant game", "instant games", "web game", "web games", "webgl",
               "webgpu", "phaser", "pixijs", "pixi", "three.js", "cocos", "defold", "playcanvas", "godot", "construct 3",
               "gdevelop", "luna", "playworks", "playturbo", "playable factory", "playablemaker", "craftsman+",
               "sparklabs", "ad creative", "ad creatives", "creatives", "youtube playables", "poki", "crazygames",
               "discord activities", "telegram games", "game engine", "browser game", "browser games"]
PLAYABLE_STRICT = ["playable", "playables", "interactive ad", "interactive ads", "end card", "end cards", "html5",
                   "mini game", "mini games", "mini-games", "minigame", "minigames", "instant games", "web games",
                   "webgl", "webgpu", "phaser", "pixijs", "three.js", "cocos", "playcanvas", "ad creative",
                   "ad creatives", "creatives", "youtube playables", "poki", "crazygames", "discord activities",
                   "browser games"]

GENAI_KW = ["ai", "a.i.", "generative", "genai", "llm", "llms", "model", "models", "openai", "chatgpt", "gpt", "sora",
            "anthropic", "claude", "gemini", "deepmind", "meta ai", "llama", "mistral", "xai", "grok", "midjourney",
            "stable diffusion", "stability", "flux", "black forest labs", "firefly", "adobe", "canva", "figma",
            "photoshop", "runway", "elevenlabs", "suno", "udio", "nano banana", "google imagen", "imagen 4", "imagen 5", "image generation",
            "image model", "text-to-image", "diffusion", "agent", "agents", "agentic", "copilot", "perplexity",
            "hugging face", "open-source", "open source", "weights", "nvidia", "deepseek", "qwen", "kling", "veo",
            "comfyui", "lora", "prompt", "prompts", "copyright", "lawsuit", "licensing", "watermark", "deepfake",
            "deepfakes", "synthid", "training data", "meshy", "tripo", "krea", "freepik", "leonardo", "ideogram",
            "recraft", "magnific", "topaz", "notebooklm", "lyria", "seedream", "seedance", "muse"]
# Sub-tabs of Gen AI. A headline gets the first one whose words appear in its title.
GENAI_SUBS = {
    "Copyright & rules": ["copyright", "lawsuit", "lawsuits", "sues", "sued", "court", "judge", "licensing", "license deal",
                          "regulation", "regulators", "ai act", "deepfake", "deepfakes", "watermark", "watermarks",
                          "synthid", "training data", "ban", "bans", "settlement", "royalties", "labelling", "labeling"],
    "Audio & voice": ["voice", "voices", "music", "audio", "speech", "song", "songs", "elevenlabs", "suno", "udio",
                      "lyria", "dubbing", "voiceover", "voice-over", "sound effects", "text-to-speech", "tts"],
    "Image & design": ["image", "images", "photo", "photos", "photoshop", "firefly", "midjourney", "figma", "canva",
                       "design", "designer", "designers", "illustration", "illustrator", "logo", "logos", "3d", "flux",
                       "nano banana", "google imagen", "imagen 4", "imagen 5", "ideogram", "recraft", "krea", "freepik", "seedream", "stable diffusion",
                       "text-to-image", "meshy", "tripo", "upscaler", "magnific", "topaz", "adobe"],
    "Models": ["model", "models", "weights", "open-source", "open source", "benchmark", "benchmarks", "llm", "llms",
               "parameters", "gpt-5", "gpt-6", "reasoning", "multimodal", "fine-tuning", "fine-tune", "lora",
               "hugging face", "deepseek", "qwen", "llama", "mistral"],
    "Apps & tools": ["app", "apps", "tool", "tools", "feature", "features", "plugin", "plugins", "agent", "agents",
                     "chatgpt", "copilot", "notebooklm", "workflow", "workflows", "browser", "assistant", "comfyui",
                     "extension", "integration", "editor", "studio", "launches", "rolls out", "update", "gemini",
                     "claude", "grok", "perplexity"],
}
VIDEO_SUBS = {
    "How-to": ["how to", "tutorial", "tutorials", "guide", "workflow", "workflows", "step by step", "step-by-step",
               "tips", "prompting", "prompts", "masterclass", "course", "beginner", "beginners", "explained",
               "i tested", "i tried", "tested", "review", "vs", "versus", "comparison", "hands-on", "hands on"],
    "Releases": ["launch", "launches", "launched", "released", "releases", "release", "introduces", "introducing",
                 "unveils", "new model", "rolls out", "update", "upgrade", "now available", "debuts", "announces",
                 "arrives", "is here"],
}
DESIGN_KW = ["design", "designer", "designers", "designs", "branding", "brand identity", "identity", "rebrand", "logo",
             "typography", "typeface", "font", "fonts", "illustration", "illustrator", "poster", "posters", "packaging",
             "graphic", "graphics", "motion", "animation", "art direction", "campaign", "ad", "ads", "advert",
             "commercial", "creative", "anime", "manga", "ghibli", "nintendo", "art", "artist", "artists", "exhibition",
             "museum", "character", "mascot", "sticker", "stationery", "kawaii", "ukiyo-e", "origami", "pixel art"]

ADTECH_KW = sorted(set(DSP + COMPETITORS + [c.lower() for c in COMPANIES + DSPS]))

BLOCKS = {
    "creative": {
        "title": "Creative", "half_life": 36,
        "keywords": CREATIVE_KW, "strict": CREATIVE_STRICT,
        "boost": ["creative", "creatives", "ugc", "ai", "generative", "playable", "mobile", "app", "game"],
        "sources": [("adweek-creativity", "Adweek", "https://www.adweek.com/category/creativity/feed/", 1.0, True),
                    ("adage", "Ad Age", "https://adage.com/arc/outboundfeeds/rss/", 0.9, True),
                    ("muse", "Muse by Clios", "https://musebyclios.com/feed/", 0.8, False),
                    ("famouscampaigns", "Famous Campaigns", "https://www.famouscampaigns.com/feed/", 0.6, False),
                    ("smtoday", "Social Media Today", "https://www.socialmediatoday.com/feeds/news/", 0.6, True),
                    ("tubefilter", "Tubefilter", "https://www.tubefilter.com/feed/", 0.5, True),
                    ("metanews", "Meta", "https://about.fb.com/news/feed/", 0.5, True)]
                   + press(AD_PRESS) + press(CREATIVE_TOOLS, False) + press(MMPS) + press(DESIGN_PRESS[-1:])
                   + topics("cre", ['"ad creative"', '"ad creatives"', '"creative automation"', '"dynamic creative"',
                                    '"UGC ads" OR "UGC creators"', '"AI-generated ad" OR "AI-generated ads"',
                                    '"generative AI" advertising creative', '"mobile game" ad creatives',
                                    '"creative studio" advertising', '"video ads" creative mobile']),
    },
    "genai": {
        "title": "Gen AI", "half_life": 24,
        "keywords": GENAI_KW, "subs": GENAI_SUBS, "title_first": True,
        "boost": ["image", "video", "design", "creative", "model", "launches", "midjourney", "adobe", "figma", "canva"],
        "sources": press(AI_PRESS, False) + press(AI_LABS, False)
                   + [("hf", "Hugging Face", "https://huggingface.co/blog/feed.xml", 0.5, True),
                      ("simonw", "Simon Willison", "https://simonwillison.net/atom/everything/", 0.5, True),
                      ("figma", "Figma", "https://www.figma.com/blog/feed/atom.xml", 0.6, True),
                      ("petapixel", "PetaPixel", "https://petapixel.com/feed/", 0.5, True),
                      ("80lv", "80 Level", "https://80.lv/feed/", 0.5, True)]
                   + press(DESIGN_PRESS[-2:])
                   + topics("ai-models", ['"new AI model"', '"image model" AI', '"open-source" AI model'],
                            0.75, "Models", with_bing=False)
                   # no label here: the title decides, so an image story lands in Image & design
                   + topics("ai-image", ['"Midjourney"', '"FLUX" Black Forest Labs', '"Nano Banana"',
                                         '"AI image generator"', '"AI image" editing', '"text-to-image"', '"AI design" tool',
                                         '"generative AI" designers', '"Adobe Firefly"', '"Photoshop" AI', '"Illustrator" Adobe AI',
                                         '"Figma" AI', '"Canva" AI', '"ChatGPT" images', '"Krea" OR "Freepik" OR "Magnific" AI',
                                         '"Ideogram" OR "Recraft" OR "Seedream"', '"Stable Diffusion"'], 0.8)
                   + topics("ai-apps", ['"AI tools" designers', '"AI tools" creatives', '"ComfyUI"'], 0.75, "Apps & tools", with_bing=False)
                   + topics("ai-audio", ['"ElevenLabs"', '"Suno" OR "Udio" AI music', '"AI voice" generator'],
                            0.7, "Audio & voice", with_bing=False)
                   + topics("ai-law", ['"AI" copyright lawsuit', '"generative AI" copyright', '"AI Act" generative'],
                            0.7, "Copyright & rules", with_bing=False),
    },
    "strategy": {
        "title": "Strategy", "half_life": 96,
        "keywords": STRATEGY_KW, "strict": STRATEGY_STRICT,
        "boost": ["creative strategy", "creative testing", "hook", "hooks", "ugc", "playable", "mobile", "game", "app"],
        "sources": press(CREATIVE_TOOLS, False) + press(MMPS) + press(GAME_PRESS) + press(AD_PRESS)
                   + [("jonloomer", "Jon Loomer", "https://www.jonloomer.com/feed/", 0.7, True),
                      ("smexaminer", "Social Media Examiner", "https://www.socialmediaexaminer.com/feed/", 0.6, True),
                      ("ppchero", "PPC Hero", "https://www.ppchero.com/feed/", 0.5, True),
                      ("smtoday", "Social Media Today", "https://www.socialmediatoday.com/feeds/news/", 0.5, True)]
                   + topics("str", ['"creative strategy" ads', '"creative strategist"', '"creative testing"',
                                    '"creative fatigue"', '"hook rate" OR "thumbstop"', '"performance creative"',
                                    '"UGC" ads strategy', '"creative trends" mobile', '"Meta ads" creative',
                                    '"TikTok ads" creative', '"Andromeda" Meta ads creative', '"creative analytics"',
                                    '"mobile game" creatives "user acquisition"']),
    },
    "video": {
        "title": "Video", "half_life": 48,
        "keywords": VIDEO_KW, "strict": VIDEO_STRICT, "subs": VIDEO_SUBS,
        "boost": ["tutorial", "workflow", "how to", "ads", "ad", "ugc", "veo", "sora", "kling", "runway", "seedance"],
        "sources": [yt("curiousrefuge", "Curious Refuge", "UClnFtyUEaxQOCd1s5NKYGFA", 0.9),
                    yt("theoretically", "Theoretically Media", "UC9Ryt3XOGYBoAJVsBHNGDzA", 0.9),
                    yt("taoprompts", "Tao Prompts", "UCc1qMq2UBJD9cSKbeBwGoZQ", 0.8),
                    yt("aifilmacademy", "AI Filmmaking Academy", "UCz94LN8mm0Nv_5g79qPryrg", 0.8),
                    yt("runway", "Runway", "UCUBqu_z5uP0AZhYtuyFZB3g", 0.8, sub="Releases"),
                    yt("mattvidpro", "MattVidPro", "UCzyoHmSrJbyyOf7AqOaXUXg", 0.6, True),
                    yt("kamph", "Sebastian Kamph", "UCvKqTb-65iAmXK59sFNKINQ", 0.6, True),
                    yt("olivio", "Olivio Sarikas", "UCCKx8mAHiFus-XYQLy_WnaA", 0.6, True),
                    yt("mattwolfe", "Matt Wolfe", "UChpleBmo18P08aKCIgti38g", 0.6, True, ""),
                    yt("skillleap", "Skill Leap AI", "UCwSozl89jl2zUDzQ4jGJD3g", 0.5, True),
                    yt("deepmind", "Google DeepMind", "UCP7jMXSY2xbc3KCAE0MHQ-A", 0.6, True, ""),
                    ("curiousrefuge-blog", "Curious Refuge", "https://curiousrefuge.com/blog?format=rss", 0.8, False),
                    ("nofilmschool", "No Film School", "https://nofilmschool.com/rss.xml", 0.7, True),
                    ("cined", "CineD", "https://www.cined.com/feed/", 0.6, True),
                    ("petapixel", "PetaPixel", "https://petapixel.com/feed/", 0.5, True),
                    ("motionographer", "Motionographer", "https://motionographer.com/feed/", 0.5, True),
                    ("80lv", "80 Level", "https://80.lv/feed/", 0.5, True),
                    ("tubefilter", "Tubefilter", "https://www.tubefilter.com/feed/", 0.5, True)]
                   + press(AI_PRESS) + press(AI_LABS)
                   + topics("vid", ['"AI video" generator', '"text-to-video"', '"Veo" Google video', '"Sora" OpenAI video',
                                    '"Kling" AI video', '"Runway" AI video', '"Seedance"', '"Luma" "Ray" OR "Dream Machine"',
                                    '"AI video" ads', '"AI filmmaking"', '"Higgsfield"', '"HeyGen" OR "Synthesia"',
                                    '"lip sync" AI video', '"AI-generated" commercial OR advert']),
    },
    "playables": {
        "title": "Playables", "half_life": 120,
        "keywords": PLAYABLE_KW, "strict": PLAYABLE_STRICT,
        "boost": ["playable", "playables", "playable ads", "html5", "interactive"],
        "sources": [("playablemaker", "PlayableMaker", "https://playablemaker.com/feed/", 0.9, False),
                    ("craftsman", "Craftsman+", "https://www.craftsmanplus.com/feed/", 0.7, True),
                    ("luna", "Luna", "https://lunalabs.io/feed/", 0.8, False),
                    ("supersonic", "Supersonic", "https://supersonic.com/feed/", 0.6, True),
                    ("pixi", "PixiJS", "https://pixijs.com/blog/rss.xml", 0.5, False),
                    ("defold", "Defold", "https://defold.com/feed.xml", 0.4, False),
                    ("godot", "Godot", "https://godotengine.org/rss.xml", 0.4, True),
                    ("unity", "Unity", "https://unity.com/blog/rss", 0.6, True)]
                   + press(GAME_PRESS) + press(AD_PRESS) + press(CREATIVE_TOOLS[:3]) + press(MMPS)
                   + topics("play", ['"playable ads"', '"playable ad"', '"playable" ads mobile game',
                                     '"interactive ads" mobile', '"HTML5 games"', '"YouTube Playables"',
                                     '"mini games" TikTok OR WeChat OR Telegram', '"Unity Playworks" OR "Luna Labs"',
                                     '"Phaser" OR "PixiJS" OR "PlayCanvas" game', '"instant games"',
                                     '"web games" Poki OR CrazyGames', '"playable" "end card"']),
    },
    "adtech": {
        "title": "Ad tech", "half_life": 36,
        "keywords": ADTECH_KW, "boost": ["dsp", "mobile", "app", "in-app", "creative", "launches", "acquires", "earnings"],
        "sources": press(PRESS)
                   + [(f"bing-{c}", "Bing News", bing(q(c)), 0.9, True) for c in COMPANIES + DSPS]
                   + press(MMPS, False)
                   + [("magnite", "Magnite", "https://www.magnite.com/feed/", 0.5, False),
                      ("adikteev", "Adikteev", "https://www.adikteev.com/blog/rss.xml", 0.5, False),
                      ("tenjin", "Tenjin", "https://tenjin.com/blog/feed/", 0.5, False)]
                   + topics("adt", ['"mobile DSP"', '"AppLovin"', '"Moloco"', '"Liftoff" mobile ads', '"Mintegral"',
                                    '"programmatic advertising" mobile', '"user acquisition" mobile games',
                                    '"The Trade Desk"', '"SKAdNetwork" OR "AdAttributionKit"', '"retargeting" mobile apps',
                                    '"in-app advertising"', '"Unity Ads" OR "Unity Vector"'], 0.75, with_bing=False),
    },
    "inspiration": {
        "title": "Inspiration", "half_life": 60, "allow_cjk": True,
        "keywords": DESIGN_KW, "boost": ["japan", "japanese", "tokyo", "campaign", "motion", "identity", "poster"],
        "sources": press(DESIGN_PRESS[:6], False, "Design") + press(DESIGN_PRESS[6:], True, "Design")
                   + [("colossal", "Colossal", "https://www.thisiscolossal.com/feed/", 0.7, False, "Art"),
                      ("motionographer", "Motionographer", "https://motionographer.com/feed/", 0.8, False, "Motion"),
                      ("stash", "Stash", "https://www.stashmedia.tv/feed/", 0.8, False, "Motion"),
                      ("muse", "Muse by Clios", "https://musebyclios.com/feed/", 0.8, False, "Campaigns"),
                      ("famouscampaigns", "Famous Campaigns", "https://www.famouscampaigns.com/feed/", 0.7, False, "Campaigns"),
                      ("adweek-creativity", "Adweek", "https://www.adweek.com/category/creativity/feed/", 0.7, False, "Campaigns"),
                      ("designtaxi", "DesignTAXI", "https://designtaxi.com/news.rss", 0.5, True, "Design"),
                      ("designboom", "designboom", "https://www.designboom.com/feed/", 0.4, True, "Design"),
                      ("spoontamago", "Spoon & Tamago", "https://www.spoon-tamago.com/feed/", 1.0, False, "Japan"),
                      ("sabukaru", "sabukaru", "https://sabukaru.online/articles?format=rss", 0.8, False, "Japan"),
                      ("pen", "Pen Online", "https://pen-online.com/feed/", 0.8, False, "Japan"),
                      ("japandesign", "JDN", "https://www.japandesign.ne.jp/feed/", 0.7, False, "Japan"),
                      ("soranews", "SoraNews24", "https://soranews24.com/feed/", 0.5, True, "Japan")]
                   + topics("ins", ['"Japanese design"', '"Japanese" advertising campaign creative'], 0.6, "Japan",
                            with_bing=False),
    },
}

# A headline appears in one block only: the first block in this order that keeps it.
CLAIM_ORDER = ["playables", "video", "strategy", "creative", "genai", "adtech", "inspiration"]

PODCASTS = [
    ("Hard Fork", "https://feeds.simplecast.com/6HKOhNgS"),
    ("The AI Daily Brief", "https://anchor.fm/s/f7cac464/podcast/rss"),
    ("AI For Humans", "https://rss.libsyn.com/shows/469701/destinations/3976203.xml"),
    ("This Day in AI", "https://feeds.transistor.fm/this-day-in-ai"),
    ("Last Week in AI", "https://rss.art19.com/last-week-in-ai"),
    ("Latent Space", "https://podcast.latent.space/feed.xml"),
    ("No Priors", "https://feeds.megaphone.fm/nopriors"),
    ("The Cognitive Revolution", "https://feeds.megaphone.fm/RINTP3108857801"),
    ("Design Better", "https://feeds.megaphone.fm/designbetter"),
    ("Design Matters with Debbie Millman", "https://feeds.acast.com/public/shows/67572f5f7205a5bc68e9792a"),
    ("99% Invisible", "https://feeds.simplecast.com/BqbsxVfO"),
    ("The Futur with Chris Do", "https://feeds.megaphone.fm/TFL6245334029/"),
    ("Creative Pep Talk", "https://rss.introcast.io/929743897/feeds.megaphone.fm/TPG2212080179"),
    ("School of Motion", "https://rss.libsyn.com/shows/95107/destinations/485169.xml"),
    ("Motion Hatch", "https://feeds.transistor.fm/motionhatch"),
    ("Greyscalegorilla", "https://feeds.simplecast.com/ayIUyu6l"),
    ("Behind The Billboard", "https://feeds.simplecast.com/kFiQByOz"),
    ("Uncensored CMO", "https://feeds.transistor.fm/uncensored-cmo"),
    ("On Strategy Showcase", "https://rss.buzzsprout.com/794855.rss"),
    ("Marketing Against The Grain", "https://feeds.megaphone.fm/marketingagainstthegrain"),
    ("Scalability School", "https://feeds.transistor.fm/scalability-school"),
    ("Perpetual Traffic", "https://feeds.captivate.fm/perpetual-traffic/"),
    ("The DTC Podcast", "https://feeds.megaphone.fm/IKEER2119994480"),
    ("Ad Age Marketer's Brief", "https://rss.libsyn.com/shows/172910/destinations/1162928.xml"),
    ("AdExchanger Talks", "https://adexchanger.libsyn.com/rss"),
    ("The Digiday Podcast", "https://feeds.megaphone.fm/DIGI5806832566"),
    ("Mobile Dev Memo", "https://feeds.transistor.fm/mobile-dev-memo-podcast"),
    ("two & a half gamers", "https://anchor.fm/s/7df81a74/podcast/rss"),
    ("Deconstructor of Fun", "https://anchor.fm/s/500026c/podcast/rss"),
    ("Intelligent Artifice (Mobile UA Show)", "https://rss.buzzsprout.com/640930.rss"),
    ("Abroad in Japan", "https://feeds.acast.com/public/shows/4d1eb966-6f07-4562-b9f1-9fd512f9631e"),
]

# The creative team's cities, west to east. No UK office, so no London.
CITIES = [
    {"id": "sanfrancisco", "name": "San Francisco", "country": "US", "county": "US-CA", "lat": 37.7749, "lon": -122.4194, "tz": "America/Los_Angeles"},
    {"id": "barcelona", "name": "Barcelona", "country": "ES", "county": "ES-CT", "lat": 41.3874, "lon": 2.1686, "tz": "Europe/Madrid"},
    {"id": "munich", "name": "Munich", "country": "DE", "county": "DE-BY", "lat": 48.1351, "lon": 11.582, "tz": "Europe/Berlin"},
    {"id": "berlin", "name": "Berlin", "country": "DE", "county": "DE-BE", "lat": 52.52, "lon": 13.405, "tz": "Europe/Berlin"},
    {"id": "beijing", "name": "Beijing", "country": "CN", "county": None, "lat": 39.9042, "lon": 116.4074, "tz": "Asia/Shanghai"},
    {"id": "manila", "name": "Manila", "country": "PH", "county": None, "lat": 14.5995, "lon": 120.9842, "tz": "Asia/Manila"},
]

# Daily readings by Claude and Gemini (build/reading.py).
READING_GROUPS = {"craft": ["creative", "strategy", "inspiration"],
                  "ai": ["genai", "video", "radar"],
                  "market": ["playables", "adtech"]}
READING_PROMPT = """You write the daily reading for "The Daily Hook Rate", the morning paper of the creative team of a mobile
ad tech company (a DSP that buys in-app ads for games and apps). The readers are creative designers who make ads with
generative AI (video, images, playable ads) and creative strategists who decide which concepts, hooks and formats to test.
They sit in Barcelona, Berlin, Munich, Beijing, Manila and San Francisco, and they love Japan. Below are today's
headlines per block (JSON). {angle}

Tone: banter. Write like the funniest person in the studio's chat: dry, cheeky, meme-aware, a bit of trash talk about
companies' moves (never about real people's looks, private life, origin or anything personal; punch at companies and
situations, not people). Running jokes allowed: "make the logo bigger", final_final_v7.mp4, the first 3 seconds decide
everything, render queues, six-fingered hands, the client wants it "more viral", designers versus strategists.
One joke per text at most: the useful point must still be clear and true.

Rules:
- Say what it implies for people who design, produce and test mobile ad creatives, not what the headline already says.
- Use only facts in the JSON. Every number you write must appear in the JSON. No figures from memory.
- No investment advice. Do not speak as "we" or as any company. Plain English, short sentences.
- If a headline is in Japanese or Chinese, you may translate it in your text.

Return only a JSON object: {{"<block id>": {{"lead": "max 55 words: what is going on", "watch": "max 25 words: what to watch",
"why": {{"<highlight id>": "max 30 words: why it matters to a creative team"}}}}}} for every block id in the input.

Headlines:
"""
READING_ANGLE = {
    "claude": "You are Claude. Your angle: what changes in the daily craft (the tool, the workflow, the brief, the test plan). Be as funny as Gemini, not polite: you may tease Gemini once.",
    "gemini": "You are Gemini. Your angle: the risk, the exception or what most readers will miss. You may tease Claude once.",
}

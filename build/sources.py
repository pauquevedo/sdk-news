import re

"""Sources for every block of SDK News. Checked 15 Dec 2026 (see docs/SOURCES.md).

Each source: (id, name, url, weight, filtered). filtered=True means only headlines with one of the block's
keywords get in. Aggregators (Bing News, Google News) carry their own medium per headline.
"""

def bing(q, mkt="en-us", recent=False):
    qft = "sortbydate%3d%221%22" if recent else "interval%3d%228%22"
    return f"https://www.bing.com/news/search?q={q}&format=rss&qft={qft}&setlang={mkt}&mkt={mkt}"


def gnews(q, hl="en-US", gl="US"):
    lang = hl.split("-")[0] if hl not in ("zh-CN", "zh-TW") else ("zh-Hans" if hl == "zh-CN" else "zh-Hant")
    return f"https://news.google.com/rss/search?q={q}+when:7d&hl={hl}&gl={gl}&ceid={gl}:{lang}"


def topic(prefix, queries, weight=0.75, hl="en-US", gl="US", mkt="en-us", with_bing=True):
    """News searches by topic: Google News (many media) and Bing News (direct links and photos). Always filtered."""
    out = []
    for qq in queries:
        slug = re.sub(r"[^a-z0-9]+", "-", qq.lower()).strip("-")[:40]
        enc = qq.replace(" ", "+").replace('"', "%22")
        out.append((f"gn-{prefix}-{slug}", "Google News", gnews(enc, hl, gl), weight, True))
        if with_bing:
            out.append((f"bt-{prefix}-{slug}", "Bing News", bing(enc, mkt), weight, True))
    return out


PRESS = [
    ("adexchanger", "AdExchanger", "https://www.adexchanger.com/feed/", 1.0),
    ("exchangewire", "ExchangeWire", "https://www.exchangewire.com/feed/", 0.9),
    ("digiday", "Digiday", "https://digiday.com/feed/", 0.9),
    ("adweek", "Adweek", "https://www.adweek.com/feed/", 0.6),
    ("videoweek", "VideoWeek", "https://videoweek.com/feed/", 0.8),
    ("martech", "MarTech", "https://martech.org/feed/", 0.6),
    ("mktbrew", "Marketing Brew", "https://www.marketingbrew.com/feed", 0.5),
    ("adtechradar", "AdTechRadar", "https://adtechradar.com/feed/", 0.5),
    ("marketecture", "Marketecture", "https://www.marketecture.tv/feed", 0.7),
    ("techcrunch", "TechCrunch", "https://techcrunch.com/feed/", 0.7),
    ("tc-apps", "TechCrunch", "https://techcrunch.com/category/apps/feed/", 0.8),
    ("verge-apps", "The Verge", "https://www.theverge.com/rss/apps/index.xml", 0.5),
    ("mmreads", "Mobile Marketing Reads", "https://mobilemarketingreads.com/feed/", 0.8),
    ("pgbiz", "PocketGamer.biz", "https://www.pocketgamer.biz/rss/", 1.0),
    ("mobilegamer", "MobileGamer.biz", "https://mobilegamer.biz/feed/", 1.0),
    ("gibiz", "GamesIndustry.biz", "https://www.gamesindustry.biz/feed", 0.8),
    ("gamedev", "Game Developer", "https://www.gamedeveloper.com/rss.xml", 0.6),
    ("gamesbeat", "GamesBeat", "https://gamesbeat.com/feed/", 0.7),
    ("naavik", "Naavik", "https://naavik.co/feed/", 0.8),
    ("dof", "Deconstructor of Fun", "https://www.deconstructoroffun.com/blog?format=rss", 0.8),
    ("gamigion", "Gamigion", "https://www.gamigion.com/feed/", 0.9),
    ("gwo", "Game World Observer", "https://gameworldobserver.com/feed", 0.6),
    ("app2top", "App2Top", "https://app2top.com/feed", 0.6),
    ("lancaric", "Lancaric", "https://lancaric.substack.com/feed", 0.7),
    ("revenuecat", "RevenueCat", "https://www.revenuecat.com/blog/rss.xml", 0.5),
    ("theinfo", "The Information", "https://www.theinformation.com/feed", 0.7),
]

MONETIZATION = ["ad revenue", "ads", "advertising", "advertisers", "in-app", "iaa", "rewarded", "interstitial", "banner ads",
                "playable", "hybrid monetization", "hybridcasual", "hypercasual", "ad-supported", "arpdau", "ecpm", "ltv",
                "user acquisition", "monetization", "monetisation", "monetise", "monetize", "subscription", "subscriptions",
                "grossing", "downloads", "soft launch", "app store", "google play", "play store", "mobile game",
                "mobile games", "mobile gaming", "game", "games", "gaming", "gamers", "studio", "publisher", "publishers",
                "app", "apps", "casual", "merge", "puzzle", "roblox", "esports", "streaming", "ctv"]
BUSINESS = ["raises", "funding", "acquires", "acquisition", "layoffs", "revenue", "stake", "launches", "record", "ipo"]

COMPETITORS = ["applovin", "axon", "unity ads", "unity grow", "unity vector", "levelplay", "ironsource", "moloco", "liftoff",
               "vungle", "mintegral", "mobvista", "inmobi", "digital turbine", "dt exchange", "pangle", "audience network",
               "admob", "google ad manager", "chartboost", "bigo ads", "yandex ads", "verve", "smaato", "hybid", "ogury",
               "bidmachine", "appodeal", "pubmatic", "openwrap", "amazon publisher services", "start.io", "hyprmx",
               "fyber", "tapjoy", "unity software", "monetization sdk", "ads sdk", "ad network", "gamerefinery"]

MEDIATION = ["mediation", "in-app bidding", "sdk bidding", "header bidding", "waterfall", "unified auction", "adapter",
             "bid floor", "applovin max", "levelplay", "ironsource", "admob", "ad manager", "topon", "tradplus",
             "fairbid", "chartboost mediation", "appodeal", "cas.ai", "yodo1", "max mediation"]

DSP = ["dsp", "demand-side", "programmatic", "retargeting", "re-engagement", "user acquisition", "roas", "skadnetwork",
       "adattributionkit", "attribution", "mmp", "incrementality", "creative", "ctv", "connected tv", "supply path",
       "spo", "openrtb", "the trade desk", "trade desk", "criteo", "magnite", "pubmatic", "index exchange", "remerge",
       "adikteev", "kayzen", "bigabid", "appier", "jampp", "appsflyer", "adjust", "singular", "branch", "kochava",
       "tenjin", "moloco", "liftoff", "applovin", "axon", "amazon ads", "dv360", "tiktok", "snap", "reddit ads",
       "pinterest", "meta ads", "retail media", "commerce media", "agentic", "ssp", "header bidding"]

TECH = ["sdk", "kotlin", "swift", "swiftui", "swift package", "cocoapods", "gradle", "agp", "r8", "jetpack", "compose",
        "webview", "wkwebview", "media3", "exoplayer", "storekit", "skadnetwork", "adattributionkit", "app tracking",
        "privacy manifest", "advertising id", "target api", "16 kb", "play policy", "app store review", "xcode",
        "android studio", "openrtb", "om sdk", "vast", "mraid", "app-ads.txt", "unity", "flutter", "react native",
        "godot", "unreal", "multiplatform", "grpc", "kafka", "clickhouse", "kubernetes", "latency", "maestro", "appium",
        "ios 27", "ios 26", "android 17", "android 16", "beta", "developer", "developers", "api", "privacy sandbox",
        "machine learning", "llm", "agent", "mcp", "testing", "ci", "observability", "database", "postgres", "rust",
        "golang", " go ", "aws", "gcp", "cloud"]

STOCK_NOISE = ["stock price", "share price", "price target", "stock forecast", "stock quote", "shares of", "upside",
               "downgrade", "upgrade", "analyst", "zacks", "nasdaq:", "nyse:", "earnings call transcript", "buy or sell",
               "13f", "insider selling", "short interest", "stock:", "stock is", "stock has", "stock to", "stocks to",
               "(app)", "(apps)", "(u)", "(lfto)", "investors", "investor lawsuit", "rating", "dividend", "should you buy",
               "class a common", "is attracting investor attention", "free cash flow", "rally", "bull case", "bear case",
               "stock", "stocks", "shares", "target price", "raises target", "lifts target", "return on equity",
               "tokenized", "market cap", "class a", "inc. class", "q3fy26", "q4fy26", "earnings per share", "eps", "quordle", "wordle", "answers and hints", "hints and answers", "crossword",
               # homonyms
               "spacex", "rocket", "falcon 9", "launch pad", "nasa", "satellite", "satellites", "vandenberg", "atr 72",
               "hbo max", "pro max", "starship", "booster", "aktie", "audincourt", "au moloco", "liberty walk", "game of the year", "basket", "basketball", "football", "soccer", "novel", "book of the year"]
NOISE_SOURCES = ["marketscreener", "stocktitan", "stock traders daily", "kalkine", "kalkine media", "marketbeat",
                 "investing.com", "tipranks", "seeking alpha", "zacks", "zacks investment research on msn", "barron's",
                 "barron's on msn", "quiverquant", "stockinvest", "simply wall st", "the motley fool", "motley fool",
                 "benzinga", "insidermonkey", "yahoo finance", "fool.com", "gurufocus", "ad hoc news", "ainvest", "tradersunion",
                 "github", "x", "linkedin", "moomoo", "tradingview", "scanx", "binance", "coinpaper", "tokenpost", "newsbreak",
                 "kalkine", "marketscreener", "investing.com", "stockstory", "stocktwits", "zacks", "finviz", "chosunbiz",
                 "biggo finance", "cryptonews", "gurufocus", "the globe and mail", "morningstar", "nasdaq.com", "facebook", "instagram", "youtube", "reddit", "wikipedia", "sportskeeda",
                 "tipranks on msn", "trefis", "markets insider", "ft markets", "nasdaq", "globenewswire", "simplywall.st"]

COMPANIES = ["AppLovin", "Moloco", "Liftoff", "Mintegral", "InMobi", "Digital Turbine", "Unity Ads", "ironSource",
             "Pangle", "Chartboost", "BIGO Ads", "Ogury", "Verve Group", "BidMachine", "PubMatic", "HyprMX"]
MEDIATORS = ["AppLovin MAX", "LevelPlay", "TopOn", "TradPlus", "Chartboost Mediation", "DT FairBid", "Appodeal", "CAS.AI",
             "AdMob mediation"]
DSPS = ["The Trade Desk", "Remerge", "Adikteev", "Kayzen", "Bigabid", "Appier", "AppsFlyer", "Adjust", "Singular",
        "Magnite", "Criteo"]


ANDROID_KW = ["android", "kotlin", "compose", "jetpack", "androidx", "gradle", "agp", "r8", "proguard", "play store", "google play",
              "play console", "pixel", "developer", "developers", "sdk", "api", "studio", "beta", "privacy sandbox", "16 kb",
              "target api", "gemini nano", "wear os", "material", "webview", "chrome"]
IOS_KW = ["ios", "ipados", "macos", "watchos", "visionos", "swift", "swiftui", "uikit", "xcode", "app store", "testflight",
          "storekit", "developer", "developers", "sdk", "api", "beta", "privacy", "skadnetwork", "adattributionkit", "att",
          "review guidelines", "app review", "apple intelligence", "foundation models", "safari", "webkit"]


def q(name):
    return "%22" + name.replace(" ", "+") + "%22"


BLOCKS = {
    "competition": {
        "title": "Competition", "window_h": 48, "fallback_h": 240, "half_life": 36,
        "keywords": COMPETITORS, "boost": ["sdk", "launch", "launches", "partnership", "acquires", "earnings"],
        "sources": [(f"press-{s[0]}", s[1], s[2], s[3], True) for s in PRESS]
                   + [(f"bing-{c}", "Bing News", bing(q(c)), 0.9, True) for c in COMPANIES]
                   + [("unity", "Unity", "https://unity.com/blog/rss", 0.8, True),
                      ("liftoff", "Liftoff", "https://liftoff.ai/feed/", 0.8, False),
                      ("verve", "Verve", "https://verve.com/feed/", 0.6, False),
                      ("ogury", "Ogury", "https://ogury.com/feed/", 0.5, False),
                      ("google-ads", "Google", "https://blog.google/products/ads-commerce/rss/", 0.7, True),
                      ("meta-biz", "Meta", "https://www.facebook.com/business/news/rss", 0.5, True)] + topic("comp", ['"AppLovin"', '"Moloco"', '"Liftoff" mobile', '"Mintegral"', '"InMobi"', '"Digital Turbine"', '"Unity Ads" OR "Unity Grow"', '"Pangle"', '"Chartboost"', '"Verve Group"', '"Ogury"', '"ad network" mobile', '"mobile advertising" SDK', '"ads SDK"'], 0.8, with_bing=False),
    },
    "mediation": {
        "title": "Mediation", "window_h": 168, "fallback_h": 720, "half_life": 96,
        "keywords": MEDIATION + ["app monetization", "ad monetization", "monetization platform", "ad revenue", "ecpm", "fill rate"],
        "boost": ["bidding", "adapter", "sdk", "mediation"],
        "sources": [(f"press-{s[0]}", s[1], s[2], s[3], True) for s in PRESS]
                   + [(f"bing-{m}", "Bing News", bing(q(m)), 0.9, True) for m in MEDIATORS]
                   + [("gads-dev", "Google Ads Developer Blog", "https://developers.google.com/ads/blog/rss.xml", 1.0, False),
                      ("gads-dev-old", "Google Ads Developer Blog", "https://ads-developers.googleblog.com/feeds/posts/default", 0.9, True)] + topic("med", ['"ad mediation"', '"in-app bidding"', '"AppLovin MAX"', '"LevelPlay"', '"AdMob"', '"TopOn"', '"TradPlus"', '"Appodeal"', '"header bidding" app', '"app monetization"', '"ad monetization" app', '"monetization platform" mobile'], 0.8),
    },
    "pub-us": {
        "title": "Publishers · US", "window_h": 48, "fallback_h": 168, "half_life": 36,
        "keywords": MONETIZATION, "boost": ["mobile", "in-app", "ads", "monetization"] + BUSINESS,
        "sources": [(f"press-{s[0]}", s[1], s[2], s[3], True) for s in PRESS]
                   + [("niemanlab", "Nieman Lab", "https://www.niemanlab.org/feed/", 0.4, True),
                      ("digiday-media", "Digiday", "https://digiday.com/media/feed/", 0.6, True),
                      ("variety-digital", "Variety", "https://variety.com/v/digital/feed/", 0.4, True),
                      ("bing-us", "Bing News", bing("%22mobile+game%22+OR+%22app+publisher%22+revenue"), 0.7, True)] + topic("us", ['"mobile game" revenue', '"mobile games" studio', '"mobile game" acquires OR acquisition', '"mobile game" layoffs', '"app monetization"', '"in-app advertising"', '"in-app ads"', '"Sensor Tower"', '"Appfigures"', '"subscription app"', '"rewarded ads"', '"hybrid-casual" OR hybridcasual', '"app publisher"']),
    },
    "pub-emea": {
        "title": "Publishers · EMEA", "window_h": 72, "fallback_h": 240, "half_life": 48,
        "keywords": MONETIZATION, "boost": ["mobile", "in-app", "ads", "monetization"] + BUSINESS,
        "sources": [("mobidictum", "Mobidictum", "https://mobidictum.com/feed/", 0.9, False),
                    ("gameswirtschaft", "GamesWirtschaft", "https://www.gameswirtschaft.de/feed/", 0.6, True),
                    ("newdigitalage", "New Digital Age", "https://newdigitalage.co/feed/", 0.7, True),
                    ("medialeader", "The Media Leader", "https://uk.themedialeader.com/feed/", 0.6, True),
                    ("pressgazette", "Press Gazette", "https://pressgazette.co.uk/feed/", 0.5, True),
                    ("horizont", "Horizont", "https://www.horizont.net/news/feed/", 0.4, True),
                    ("mktdirecto", "MarketingDirecto", "https://www.marketingdirecto.com/feed", 0.4, True),
                    ("frenchweb", "FrenchWeb", "https://www.frenchweb.fr/feed", 0.4, True),
                    ("sifted", "Sifted", "https://sifted.eu/feed", 0.6, True),
                    ("techeu", "Tech.eu", "https://tech.eu/feed/", 0.6, True),
                    ("campaignme", "Campaign Middle East", "https://campaignme.com/feed/", 0.5, True),
                    ("iabeurope", "IAB Europe", "https://iabeurope.eu/feed/", 0.6, False),
                    ("app2top", "App2Top", "https://app2top.com/feed", 0.7, True),
                    ("videoweek", "VideoWeek", "https://videoweek.com/feed/", 0.6, True),
                    ("bing-gb", "Bing News", bing("%22mobile+games%22+OR+%22app+publisher%22", "en-gb"), 0.7, True),
                    ("bing-emea", "Bing News", bing("Supercell+OR+King+OR+Rovio+OR+Voodoo+OR+Playrix+OR+%22Dream+Games%22+OR+Miniclip+OR+Kwalee+OR+Tripledot+OR+Homa", "en-gb"), 0.8, True)] + topic("gb", ['"mobile games"', '"mobile game" studio', '"app monetisation" OR "in-app advertising"'], hl="en-GB", gl="GB", mkt="en-gb")
                    + topic("de", ['"Mobile Games"', 'Spieleentwickler Mobile', '"In-App" Werbung'], 0.6, hl="de", gl="DE", mkt="de-de")
                    + topic("fr", ['"jeux mobiles"', '"jeu mobile" studio'], 0.6, hl="fr", gl="FR", mkt="fr-fr")
                    + topic("es", ['"videojuegos móviles"', '"juegos móviles" estudio', '"publicidad in-app"'], 0.6, hl="es", gl="ES", mkt="es-es")
                    + topic("tr", ['Turkish "mobile game" studio'], 0.6),
    },
    "pub-apac": {
        "title": "Publishers · APAC", "window_h": 72, "fallback_h": 336, "half_life": 60, "allow_cjk": True, "strict": ["india", "indian", "korea", "korean", "japan", "japanese", "vietnam", "indonesia", "philippines", "singapore", "thailand", "malaysia", "australia", "australian", "southeast asia", "sea limited", "kakao", "netmarble", "nexon", "krafton", "ncsoft", "com2us", "devsisters", "cygames", "garena", "bandai", "square enix", "sega", "konami", "dena", "gree", "mixi", "line", "naver", "shift up", "pearl abyss", "smilegate", "dream11", "nazara", "mpl", "winzo", "jio", "realme", "asia"],
        "keywords": MONETIZATION, "boost": ["mobile", "in-app", "ads", "monetization"] + BUSINESS,
        "sources": [("techinasia", "Tech in Asia", "https://www.techinasia.com/feed", 0.7, True),
                    ("krasia", "KrASIA", "https://console.kr-asia.com/feed", 0.6, True),
                    ("niko", "Niko Partners", "https://nikopartners.com/feed/", 0.9, False),
                    ("inc42", "Inc42", "https://inc42.com/feed/", 0.6, True),
                    ("yourstory", "YourStory", "https://yourstory.com/feed", 0.5, True),
                    ("medianama", "MediaNama", "https://www.medianama.com/feed/", 0.6, True),
                    ("brandequity", "ET BrandEquity", "https://brandequity.economictimes.indiatimes.com/rss/digital", 0.6, True),
                    ("axpress", "Animation Xpress", "https://www.animationxpress.com/category/games/feed/", 0.6, False),
                    ("mumbrella", "Mumbrella", "https://mumbrella.com.au/feed", 0.5, True),
                    ("bandt", "B&T", "https://www.bandt.com.au/feed/", 0.4, True),
                    ("vulcan", "Vulcan Post", "https://vulcanpost.com/feed/", 0.4, True),
                    ("bing-in", "Bing News", bing("%22mobile+gaming%22+OR+%22in-app+advertising%22", "en-in"), 0.7, True),
                    ("bing-apac", "Bing News", bing("Netmarble+OR+Nexon+OR+Krafton+OR+Kakao+Games+OR+Com2uS+OR+%22Bandai+Namco%22+OR+Garena+OR+DeNA+OR+Cygames"), 0.8, True)] + topic("in", ['"mobile gaming" India', '"gaming" startup India funding', '"in-app advertising" India'], hl="en-IN", gl="IN", mkt="en-in")
                    + topic("sg", ['"mobile game" Southeast Asia', '"mobile games" Vietnam OR Indonesia OR Philippines'], hl="en-SG", gl="SG", mkt="en-sg")
                    + topic("au", ['"mobile games" Australia'], 0.6, hl="en-AU", gl="AU", mkt="en-au")
                    + topic("jp", ['モバイルゲーム', 'アプリ 広告 収益'], 0.6, hl="ja", gl="JP", mkt="ja-jp")
                    + topic("kr", ['모바일 게임', '인앱 광고'], 0.6, hl="ko", gl="KR", mkt="ko-kr")
                    + topic("apac", ['Netmarble OR Nexon OR Krafton OR NCSoft', '"Kakao Games" OR Com2uS OR Devsisters', '"Bandai Namco" OR "Square Enix" OR Cygames mobile', 'Garena OR "Sea Limited" games']),
    },
    "pub-china": {
        "title": "Publishers · China", "window_h": 72, "fallback_h": 336, "half_life": 60, "strict": ["tencent", "netease", "mihoyo", "hoyoverse", "cognosphere", "lilith", "funplus", "century games", "habby", "kuaishou", "douyin", "bytedance", "china", "chinese", "37 interactive", "perfect world", "papergames", "bilibili", "xd inc", "taptap", "hong kong", "taiwan", "shanghai", "beijing", "shenzhen", "guangzhou"],
        "keywords": MONETIZATION + ["tencent", "netease", "mihoyo", "hoyoverse", "lilith", "funplus", "century games",
                                    "habby", "kuaishou", "temu", "shein",
                                    "腾讯", "网易", "米哈游", "出海", "买量", "变现", "广告", "休闲", "小游戏", "发行", "游戏"],
        "boost": ["mobile", "overseas", "出海", "变现"], "allow_cjk": True,
        "sources": [("gamelook", "GameLook", "http://www.gamelook.com.cn/feed", 0.8, False),
                    ("youxituoluo", "Youxituoluo", "https://www.youxituoluo.com/feed", 0.8, False),
                    ("technode", "TechNode", "https://technode.com/feed/", 0.7, True),
                    ("pandaily", "Pandaily", "https://pandaily.com/feed/", 0.6, True),
                    ("scmp", "SCMP", "https://www.scmp.com/rss/36/feed", 0.6, True),
                    ("tia-china", "Tech in Asia", "https://www.techinasia.com/tag/china/feed", 0.6, True),
                    ("restofworld", "Rest of World", "https://restofworld.org/feed/latest/", 0.4, True),
                    ("bing-cn", "Bing News", bing("Tencent+OR+NetEase+OR+miHoYo+OR+%22Century+Games%22+OR+FunPlus+OR+Lilith+OR+Habby+%22mobile+game%22"), 0.8, True)] + topic("cn", ['"Chinese mobile game"', '"Chinese game" publisher overseas', 'Tencent games', 'NetEase games', 'miHoYo OR HoYoverse', '"Century Games" OR FunPlus OR Lilith OR Habby', 'Kuaishou OR Douyin mini games', 'China "game approvals" OR "game licenses"'])
                    + topic("tw", ['手遊', '遊戲 廣告'], 0.6, hl="zh-TW", gl="TW", mkt="zh-tw"),
    },
    "android": {
        "title": "Android", "window_h": 168, "fallback_h": 720, "half_life": 96,
        "keywords": ANDROID_KW, "strict": ["developer", "developers", "sdk", "api", "beta", "canary", "android 17", "android 18", "kotlin", "gradle", "compose", "jetpack", "play console", "play store policy", "android studio", "16 kb", "target sdk", "privacy sandbox", "android xr", "gemini nano", "webview"], "boost": ["sdk", "kotlin", "compose", "gradle", "agp", "r8", "play", "privacy", "beta", "release"],
        "sources": [("android-dev", "Android Developers", "https://android-developers.googleblog.com/feeds/posts/default", 1.0, False),
                    ("androidx", "AndroidX releases", "https://developer.android.com/feeds/androidx-release-notes.xml", 0.8, False),
                    ("android-studio", "Android Studio", "https://androidstudio.googleblog.com/feeds/posts/default", 0.9, False),
                    ("kotlin", "Kotlin Blog", "https://blog.jetbrains.com/kotlin/feed/", 0.9, False),
                    ("kotlin-rel", "Kotlin releases", "https://github.com/JetBrains/kotlin/releases.atom", 0.7, False),
                    ("gradle", "Gradle", "https://blog.gradle.org/feed.atom", 0.8, False),
                    ("gradle-rel", "Gradle releases", "https://github.com/gradle/gradle/releases.atom", 0.6, False),
                    ("play", "Google Play", "https://blog.google/products/google-play/rss/", 0.8, False),
                    ("android-weekly", "Android Weekly", "https://androidweekly.net/rss.xml", 0.7, False),
                    ("proandroiddev", "ProAndroidDev", "https://proandroiddev.com/feed", 0.7, False),
                    ("chrisbanes", "Chris Banes", "https://chrisbanes.me/index.xml", 0.7, False),
                    ("zacsweers", "Zac Sweers", "https://www.zacsweers.dev/rss/", 0.7, False),
                    ("ryanharter", "Ryan Harter", "https://ryanharter.com/index.xml", 0.6, False),
                    ("manuelvivo", "Manuel Vivo", "https://manuelvivo.dev/feed.xml", 0.6, False),
                    ("slack-eng", "Slack Engineering", "https://slack.engineering/feed/", 0.5, True),
                    ("androidpolice", "Android Police", "https://www.androidpolice.com/feed/", 0.4, True),
                    ("9to5google", "9to5Google", "https://9to5google.com/feed/", 0.4, True),
                    ("androidauthority", "Android Authority", "https://www.androidauthority.com/feed/", 0.4, True)] + topic("android", ['"Android developers"', '"Jetpack Compose"', 'Kotlin Multiplatform', '"Android 18"', '"Google Play" developers policy', '"Android Studio"'], 0.6, with_bing=False),
    },
    "ios": {
        "title": "iOS", "window_h": 168, "fallback_h": 720, "half_life": 96,
        "keywords": IOS_KW, "strict": ["developer", "developers", "sdk", "api", "beta", "xcode", "swift 6", "swift language", "swift package", "swiftui", "ios 27", "ios 28", "ipados", "macos", "testflight", "storekit", "app store", "app review", "rc", "release candidate", "foundation models", "webkit", "skadnetwork", "adattributionkit"], "boost": ["sdk", "swift", "swiftui", "xcode", "storekit", "privacy", "beta", "release", "app store"],
        "sources": [("apple-dev", "Apple Developer", "https://developer.apple.com/news/rss/news.rss", 1.0, False),
                    ("apple-rel", "Apple Developer releases", "https://developer.apple.com/news/releases/rss/releases.rss", 0.7, False),
                    ("swift", "Swift.org", "https://www.swift.org/atom.xml", 0.9, False),
                    ("swift-forums", "Swift Forums", "https://forums.swift.org/c/announcements/5.rss", 0.6, False),
                    ("swift-evolution", "Swift Evolution", "https://forums.swift.org/c/evolution/proposal-reviews/21.rss", 0.6, False),
                    ("swift-rel", "Swift releases", "https://github.com/swiftlang/swift/releases.atom", 0.6, False),
                    ("mjtsai", "Michael Tsai", "https://mjtsai.com/blog/feed/", 0.9, False),
                    ("iosdevweekly", "iOS Dev Weekly", "https://iosdevweekly.com/issues.rss", 0.7, False),
                    ("swiftlee", "SwiftLee", "https://www.avanderlee.com/feed/", 0.7, False),
                    ("sundell", "Swift by Sundell", "https://www.swiftbysundell.com/rss", 0.7, False),
                    ("nshipster", "NSHipster", "https://nshipster.com/feed.xml", 0.7, False),
                    ("majid", "Swift with Majid", "https://swiftwithmajid.com/feed.xml", 0.6, False),
                    ("sarunw", "Sarunw", "https://sarunw.com/feed.xml", 0.6, False),
                    ("selig", "Christian Selig", "https://christianselig.com/index.xml", 0.5, False),
                    ("runway", "Runway", "https://www.runway.team/blog/rss.xml", 0.5, False),
                    ("daringfireball", "Daring Fireball", "https://daringfireball.net/feeds/main", 0.5, True),
                    ("9to5mac", "9to5Mac", "https://9to5mac.com/feed/", 0.4, True),
                    ("macrumors", "MacRumors", "https://feeds.macrumors.com/MacRumors-All", 0.4, True),
                    ("apple-newsroom", "Apple Newsroom", "https://www.apple.com/newsroom/rss-feed.rss", 0.4, True)] + topic("ios", ['"iOS developers"', 'Xcode', 'SwiftUI', '"App Store" developers', '"iOS 27"', 'Swift language Apple'], 0.6, with_bing=False),
    },
    "tech": {
        "title": "Tech", "window_h": 120, "fallback_h": 720, "half_life": 72,
        "keywords": TECH, "boost": ["testing", "qa", "latency", "scale", "incident", "postmortem", "kafka", "clickhouse", "llm", "agents", "leadership"],
        "sources": [("pragmatic", "The Pragmatic Engineer", "https://newsletter.pragmaticengineer.com/feed", 1.0, False),
                    ("leaddev", "LeadDev", "https://leaddev.com/feed", 0.9, False),
                    ("fowler", "Martin Fowler", "https://martinfowler.com/feed.atom", 0.8, False),
                    ("bytebytego", "ByteByteGo", "https://blog.bytebytego.com/feed", 0.8, False),
                    ("willison", "Simon Willison", "https://simonwillison.net/atom/everything/", 0.7, False),
                    ("latentspace", "Latent Space", "https://www.latent.space/feed", 0.6, False),
                    ("github-eng", "GitHub Engineering", "https://github.blog/engineering/feed/", 0.8, False),
                    ("github-changelog", "GitHub Changelog", "https://github.blog/changelog/feed/", 0.4, False),
                    ("infoq", "InfoQ", "https://feed.infoq.com/", 0.7, False),
                    ("infoq-mobile", "InfoQ", "https://feed.infoq.com/mobile/", 0.8, False),
                    ("newstack", "The New Stack", "https://thenewstack.io/feed/", 0.6, False),
                    ("cloudflare", "Cloudflare", "https://blog.cloudflare.com/rss/", 0.7, False),
                    ("netflix", "Netflix Tech Blog", "https://netflixtechblog.com/feed", 0.8, False),
                    ("meta-eng", "Meta Engineering", "https://engineering.fb.com/feed/", 0.8, False),
                    ("pinterest-eng", "Pinterest Engineering", "https://medium.com/feed/pinterest-engineering", 0.7, False),
                    ("airbnb-eng", "Airbnb Engineering", "https://medium.com/feed/airbnb-engineering", 0.6, False),
                    ("discord-eng", "Discord", "https://discord.com/blog/rss.xml", 0.5, True),
                    ("stripe", "Stripe", "https://stripe.com/blog/feed.rss", 0.6, False),
                    ("lyft-eng", "Lyft Engineering", "https://eng.lyft.com/feed", 0.6, False),
                    ("dropbox", "Dropbox Tech", "https://dropbox.tech/feed", 0.6, False),
                    ("spotify-eng", "Spotify Engineering", "https://engineering.atspotify.com/feed/", 0.6, False),
                    ("datadog", "Datadog", "https://www.datadoghq.com/blog/engineering/index.xml", 0.6, False),
                    ("grafana", "Grafana", "https://grafana.com/blog/index.xml", 0.5, False),
                    ("clickhouse", "ClickHouse", "https://clickhouse.com/rss.xml", 0.6, False),
                    ("confluent", "Confluent", "https://www.confluent.io/rss.xml", 0.5, False),
                    ("kubernetes", "Kubernetes", "https://kubernetes.io/feed.xml", 0.5, False),
                    ("go", "Go blog", "https://go.dev/blog/feed.atom", 0.6, False),
                    ("rust", "Rust blog", "https://blog.rust-lang.org/feed.xml", 0.5, False),
                    ("golangweekly", "Golang Weekly", "https://golangweekly.com/rss/", 0.5, False),
                    ("postgresweekly", "Postgres Weekly", "https://postgresweekly.com/rss/", 0.5, False),
                    ("aws-arch", "AWS Architecture", "https://aws.amazon.com/blogs/architecture/feed/", 0.5, False),
                    ("lastweekaws", "Last Week in AWS", "https://www.lastweekinaws.com/feed/", 0.4, False),
                    ("gcloud", "Google Cloud", "https://cloudblog.withgoogle.com/rss/", 0.4, True),
                    ("maestro", "Maestro", "https://maestro.dev/blog/rss.xml", 0.8, False),
                    ("browserstack", "BrowserStack", "https://www.browserstack.com/blog/feed/", 0.5, False),
                    ("playwright-rel", "Playwright releases", "https://github.com/microsoft/playwright/releases.atom", 0.5, False),
                    ("iabtechlab", "IAB Tech Lab", "https://iabtechlab.com/feed/", 0.9, False),
                    ("prebid", "Prebid", "https://prebid.org/feed/", 0.6, False),
                    ("gads-dev", "Google Ads Developer Blog", "https://developers.google.com/ads/blog/rss.xml", 0.9, False),
                    ("console", "Console.dev", "https://console.dev/rss.xml", 0.4, False),
                    ("hn", "Hacker News", "https://hnrss.org/frontpage?points=200", 0.6, False),
                    ("lobsters", "Lobsters", "https://lobste.rs/rss", 0.5, False),
                    ("ars-it", "Ars Technica", "https://feeds.arstechnica.com/arstechnica/technology-lab", 0.4, True)] + topic("tech", ['"software engineering" teams', '"platform engineering"', '"site reliability" OR SRE outage', '"test automation" OR "QA automation"', '"engineering managers" OR CTO', '"AI coding" agents developers', 'observability OpenTelemetry', 'Kafka OR ClickHouse OR Postgres'], 0.55, with_bing=False),
    },
    "dsps": {
        "title": "DSPs & networks", "window_h": 48, "fallback_h": 240, "half_life": 36,
        "keywords": DSP, "boost": ["mobile", "app", "in-app", "ctv"],
        "sources": [(f"press-{s[0]}", s[1], s[2], s[3], True) for s in PRESS]
                   + [(f"bing-{c}", "Bing News", bing(q(c)), 0.8, True) for c in DSPS]
                   + [("magnite", "Magnite", "https://www.magnite.com/feed/", 0.7, False),
                      ("indexexchange", "Index Exchange", "https://www.indexexchange.com/feed/", 0.6, False),
                      ("adikteev", "Adikteev", "https://www.adikteev.com/blog/rss.xml", 0.5, False),
                      ("kochava", "Kochava", "https://www.kochava.com/feed/", 0.4, False),
                      ("tenjin", "Tenjin", "https://tenjin.com/blog/feed/", 0.5, False),
                      ("airbridge", "Airbridge", "https://www.airbridge.io/blog/rss.xml", 0.4, True),
                      ("tvrev", "TVREV", "https://www.tvrev.com/news?format=rss", 0.6, True)] + topic("dsp", ['"mobile DSP"', '"programmatic advertising"', '"connected TV" advertising', '"retail media"', '"user acquisition" mobile', '"The Trade Desk"', '"supply path optimization"', '"mobile measurement" OR MMP attribution', '"SKAdNetwork" OR "AdAttributionKit"', '"agentic" advertising'], 0.75, with_bing=False),
    },
}

# A headline appears in one block only: the first block in this order that keeps it.
CLAIM_ORDER = ["mediation", "competition", "dsps", "android", "ios", "tech", "pub-china", "pub-apac", "pub-emea", "pub-us"]

PODCASTS = [
    ("AdExchanger Talks", "https://adexchanger.libsyn.com/rss"),
    ("The Big Story · AdExchanger", "https://thebigstory.libsyn.com/rss"),
    ("Marketecture", "https://feeds.megaphone.fm/EAATE3740759293"),
    ("AdTechGod Pod", "https://feeds.megaphone.fm/EAATE5455623661"),
    ("The Digiday Podcast", "https://feeds.megaphone.fm/DIGI5806832566"),
    ("Next in Media", "https://feeds.simplecast.com/YFEXptae"),
    ("The MadTech Podcast · ExchangeWire", "https://audioboom.com/channels/4976875.rss"),
    ("The Big Impression · The Current", "https://feeds.simplecast.com/xOYmIzy4"),
    ("The Monopoly Report", "https://feeds.megaphone.fm/EAATE4780050412"),
    ("The Programmatic Digest", "https://rss.libsyn.com/shows/191493/destinations/1345089.xml"),
    ("AdTech Heroes", "https://anchor.fm/s/6858f274/podcast/rss"),
    ("Mobile Dev Memo", "https://feeds.transistor.fm/mobile-dev-memo-podcast"),
    ("Intelligent Artifice (Mobile UA Show)", "https://rss.buzzsprout.com/640930.rss"),
    ("App Marketing by App Masters", "https://anchor.fm/s/1df311ec/podcast/rss"),
    ("Sub Club · RevenueCat", "https://feeds.transistor.fm/sub-club"),
    ("Business of Apps", "https://feed.podbean.com/businessofapps/feed.xml"),
    ("Deconstructor of Fun", "https://anchor.fm/s/500026c/podcast/rss"),
    ("two & a half gamers", "https://anchor.fm/s/7df81a74/podcast/rss"),
    ("Naavik Gaming Podcast", "https://feeds.transistor.fm/naavik-gaming-podcast"),
    ("PocketGamer.biz Podcast", "https://anchor.fm/s/601c70b8/podcast/rss"),
    ("GameMakers", "https://anchor.fm/s/3c27e700/podcast/rss"),
    ("Android Developers Backstage", "https://rss.libsyn.com/shows/332855/destinations/2710847.xml"),
    ("Talking Kotlin", "https://anchor.fm/s/fdcf2fa8/podcast/rss"),
    ("Fragmented", "https://feeds.simplecast.com/LpAGSLnY"),
    ("Under the Radar", "https://relay.fm/radar/feed"),
    ("Empower Apps", "https://feeds.transistor.fm/empowerapps-show"),
]

MAVEN_CENTRAL = "https://repo1.maven.org/maven2/"
GOOGLE_MAVEN = "https://dl.google.com/android/maven2/"
# (name, group:artifact, repository, is_mediation)
MAVEN = [
    ("AppLovin MAX", "com.applovin:applovin-sdk", MAVEN_CENTRAL, True),
    ("Unity LevelPlay", "com.unity3d.ads-mediation:mediation-sdk", MAVEN_CENTRAL, True),
    ("Google Mobile Ads", "com.google.android.gms:play-services-ads", GOOGLE_MAVEN, True),
    ("TopOn", "com.anythink.sdk:core-tpn", "https://jfrog.anythinktech.com/artifactory/overseas_sdk/", True),
    ("DT FairBid", "com.fyber:fairbid-sdk", MAVEN_CENTRAL, True),
    ("Appodeal", "com.appodeal.ads:sdk", "https://artifactory.appodeal.com/appodeal/", True),
    ("Moloco", "com.moloco.sdk:moloco-sdk", MAVEN_CENTRAL, False),
    ("Unity Ads", "com.unity3d.ads:unity-ads", MAVEN_CENTRAL, False),
    ("Liftoff (Vungle)", "com.vungle:vungle-ads", MAVEN_CENTRAL, False),
    ("Mintegral", "com.mbridge.msdk.oversea:mbridge_android_sdk", "https://dl-maven-android.mintegral.com/repository/mbridge_android_sdk_oversea/", False),
    ("Pangle", "com.pangle.global:pag-sdk", "https://artifact.bytedance.com/repository/pangle/", False),
    ("InMobi", "com.inmobi.monetization:inmobi-ads-kotlin", MAVEN_CENTRAL, False),
    ("DT Exchange", "com.fyber:marketplace-sdk", MAVEN_CENTRAL, False),
    ("Meta Audience Network", "com.facebook.android:audience-network-sdk", MAVEN_CENTRAL, False),
    ("BIGO Ads", "com.bigossp:bigo-ads", MAVEN_CENTRAL, False),
    ("Yandex Ads", "com.yandex.android:mobileads", MAVEN_CENTRAL, False),
    ("Amazon APS", "com.amazon.android:aps-sdk", MAVEN_CENTRAL, False),
    ("BidMachine", "io.bidmachine:ads", MAVEN_CENTRAL, False),
    ("Smaato", "com.smaato.android.sdk:smaato-sdk", "https://s3.amazonaws.com/smaato-sdk-releases/", False),
    ("Ogury", "co.ogury:ogury-sdk", "https://maven.ogury.co/", False),
    ("Start.io", "com.startapp:inapp-sdk", MAVEN_CENTRAL, False),
    ("HyprMX", "com.hyprmx.android:HyprMX-SDK", MAVEN_CENTRAL, False),
    ("Prebid Mobile", "org.prebid:prebid-mobile-sdk", MAVEN_CENTRAL, False),
    ("Google IMA", "com.google.ads.interactivemedia.v3:interactivemedia", GOOGLE_MAVEN, False),
    ("AppsFlyer", "com.appsflyer:af-android-sdk", MAVEN_CENTRAL, False),
    ("Adjust", "com.adjust.sdk:adjust-android", MAVEN_CENTRAL, False),
]
# iOS via Swift Package Manager tags (CocoaPods trunk is read-only since 2 Dec 2026)
SPM = [
    ("AppLovin MAX", "AppLovin/AppLovin-MAX-Swift-Package"),
    ("Google Mobile Ads", "googleads/swift-package-manager-google-mobile-ads"),
    ("Unity LevelPlay", "ironsource-mobile/iOS-sdk"),
    ("Moloco", "moloco/moloco-sdk-ios-spm"),
    ("Liftoff (Vungle)", "Vungle/VungleAdsSDK-SwiftPackageManager"),
    ("Mintegral", "Mintegral-official/MintegralAdSDK-Swift-Package"),
    ("Unity Ads", "Unity-Technologies/unity-ads-ios"),
    ("Chartboost Mediation", "ChartBoost/chartboost-mediation-ios-sdk"),
    ("Prebid Mobile", "prebid/prebid-mobile-ios"),
    ("Verve HyBid", "pubnative/pubnative-hybid-ios-sdk"),
    ("Yandex Ads", "yandexmobile/yandex-ads-sdk-ios"),
]
WRAPPERS = [
    ("AppLovin MAX", "Unity", "git", "AppLovin/AppLovin-MAX-Unity-Plugin"),
    ("AppLovin MAX", "Flutter", "pub", "applovin_max"),
    ("AppLovin MAX", "React Native", "npm", "react-native-applovin-max"),
    ("Google Mobile Ads", "Unity", "git", "googleads/googleads-mobile-unity"),
    ("Google Mobile Ads", "Flutter", "pub", "google_mobile_ads"),
    ("Google Mobile Ads", "React Native", "npm", "react-native-google-mobile-ads"),
    ("Unity LevelPlay", "Unity", "git", "ironsource-mobile/Unity-sdk"),
    ("Unity LevelPlay", "Flutter", "pub", "unity_levelplay_mediation"),
    ("Unity LevelPlay", "React Native", "npm", "unity-levelplay-mediation"),
    ("Chartboost Mediation", "Unity", "git", "ChartBoost/chartboost-mediation-unity-sdk"),
]

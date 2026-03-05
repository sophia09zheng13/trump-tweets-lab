'''
import json
import glob
import matplotlib.pyplot as plt


# ----------------------
# load all tweet files
# ----------------------
tweets = []

files = sorted(glob.glob("trump_tweet_data_archive-master/condensed_*.json"))

for filename in files:
    print(f"Loading: {filename}")
    with open(filename, "r", encoding="utf8") as f:
        data = json.load(f)

        for tweet in data:
            if "text" in tweet:
                tweets.append(tweet["text"])
            else:
                tweets.append(tweet)

total = len(tweets)
print("len(tweets) =", total)

with open(DATA_FILE, "r", encoding= "utf-8") as f: 
    tweets = json.load(f) 


#def load_tweets_from_json(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in ["tweets", "data", "results"]:
            if key in data and isinstance(data[key], list):
                return data[key]
    raise ValueError(f"Unrecognized JSON structure in {path}")

#zip_paths = ['trump_tweet_data_archive/master_2009.json.zip']
#tweets = [] #put this into a for loop 
#for zip_path in zip_paths: 
    with zipfile.ZipFile(zip_path, "r") as z:
        for file_name in z.namelist():
            with z.open(file_name) as f:
                for line in f:
                    text = line.decode("utf-8").strip()
                    tweets += json.loads(text) 

#num_tweets = 0 
##trump_tweets = 0
#for tweet in tweets: 
    num_tweets += 1
    if 'Trump' in tweet ["text"].lower():
        trump_tweets += 1
        #print(tweet['text'])
#print('num_tweets =', num_tweets)
#print('trump_tweets=', trump_tweets)

#word_counts = {
    'trump' : 0,
    'donald' : 0,
    'obama':0, 
}
#for tweet in tweets: 
    #for word in word_counts: 
        #if word in tweet['text'].lower():
            #word_counts[word]+=1

#print('word_counts=', word_counts)

def load_all_tweets(data_dir=None, single_json=None):
    """
    Load tweets from:
      - all master_*.json.zip files in data_dir (recommended)
      - optional single_json file (like tweets_01-08-2021.json)
    """
    tweets = []

    if data_dir is not None:
        pattern = os.path.join(data_dir, "master_*.json.zip")
        zip_files = sorted(glob.glob(pattern))
        if not zip_files:
            print(f"[WARN] No files matched {pattern}")
        for zp in zip_files:
            tweets.extend(load_tweets_from_zip(zp))

    if single_json is not None:
        tweets.extend(load_tweets_from_json(single_json))

    return tweets


def count_phrases(tweets, phrases):
    """
    Count how many tweets contain each phrase (case-insensitive).
    Count is per-tweet (not total occurrences).
    """
    counts = {p: 0 for p in phrases}
    for t in tweets:
        text = (t.get("text") or "").lower()
        for p in phrases:
            if p in text:
                counts[p] += 1
    return counts


def percent_table(counts, total):
    """Return dict phrase -> percent (0-100)."""
    return {p: (counts[p] / total * 100.0 if total else 0.0) for p in counts}


def make_markdown_table(percents):
    """
    Make a markdown table where:
      - phrase column is right-justified
      - percent formatted like 07.47 (two decimals, leading zeros)
    """
    phrases_sorted = sorted(percents.keys())
    width = max(len(p) for p in phrases_sorted)

    lines = []
    lines.append("| phrase" + " " * (width - len("phrase")) + " | percent of tweets |")
    lines.append("| " + "-" * width + " | ----------------- |")

    for p in phrases_sorted:
        pct = percents[p]
        # right-justify phrase; percent like 07.47 or 00.17
        lines.append(f"| {p:>{width}} | {pct:05.2f}             |")

    return "\n".join(lines)


def plot_phrase_percents(percents, out_path):
    phrases = sorted(percents.keys())
    values = [percents[p] for p in phrases]

    plt.figure()
    plt.bar(phrases, values)
    plt.xticks(rotation=45, ha="right")
    plt.ylabel("Percent of tweets")
    plt.title("Percent of tweets containing each phrase")
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()


def parse_created_at(created_at_str):
    """
    Typical Twitter format: 'Mon Mar 06 23:49:53 +0000 2017'
    """
    return datetime.strptime(created_at_str, "%a %b %d %H:%M:%S %z %Y")


def plot_tweets_by_hour(tweets, out_path):
    """
    Extra credit plot (not using 'text'):
    Count tweets by hour-of-day using 'created_at'.
    """
    hour_counts = [0] * 24

    for t in tweets:
        created = t.get("created_at")
        if not created:
            continue
        try:
            dt = parse_created_at(created)
            hour_counts[dt.hour] += 1
        except Exception:
            continue

    plt.figure()
    plt.bar(list(range(24)), hour_counts)
    plt.xticks(list(range(24)))
    plt.xlabel("Hour of day (0-23)")
    plt.ylabel("Number of tweets")
    plt.title("Trump tweets by hour of day (from created_at)")
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()


def main():
    # ---- SETTINGS (edit these two lines to match your folder/files) ----
    DATA_DIR = "trump_tweet_data_archive"     # folder holding master_2009.json.zip ... master_2018.json.zip etc
    SINGLE_JSON = "tweets_01-08-2021.json"    # your file; set to None if you don’t want to include it
    # ------------------------------------------------------------------

    tweets = load_all_tweets(data_dir=DATA_DIR, single_json=SINGLE_JSON)

    print("len(tweets)=", len(tweets))

    # required + 3 extra
    phrases = [
        "obama",
        "trump",
        "mexico",
        "russia",
        "fake news",
        # extra phrases:
        "daca",
        "wall",
        "mainstream media",
    ]

    counts = count_phrases(tweets, phrases)
    print("counts=", counts)

    percents = percent_table(counts, len(tweets))

    md_table = make_markdown_table(percents)
    print("\n" + md_table + "\n")

    # plots
    phrase_plot_path = "phrase_percents.png"
    plot_phrase_percents(percents, phrase_plot_path)

    hour_plot_path = "tweets_by_hour.png"
    plot_tweets_by_hour(tweets, hour_plot_path)
'''
import json
import glob
import os
import re
from datetime import datetime, timezone
import matplotlib.pyplot as plt

# ============================================================
# Extra credit goals:
# 1) Use the UPDATED Trump Archive dataset (latest data)
#    - Put the downloaded JSON file(s) into a folder, e.g. data_latest/
#    - This code will load:
#        - data_latest/*.json  (recommended for extra credit)
#        - trump_tweet_data_archive-master/condensed_*.json (your current setup)
#
# 2) Make an extra plot using NON-"text" fields (extra credit #2):
#    - Plot tweets by hour-of-day (UTC or local-ish depending on timestamps).
#    - Also includes an optional plot of tweet sources/clients if present.
# ============================================================

# ----------------------
# helpers
# ----------------------
def load_json_any(path: str):
    """Load JSON from a file that could be either a list or a dict."""
    with open(path, "r", encoding="utf8") as f:
        return json.load(f)


def normalize_tweet_objects(raw):
    """
    Normalize to a list of tweet dicts.
    Supports:
      - list[dict]
      - dict with 'tweets' key
      - dict keyed by id -> tweet_dict
    """
    if isinstance(raw, list):
        # Sometimes lists contain strings (condensed text-only); we handle that later
        return raw

    if isinstance(raw, dict):
        if "tweets" in raw and isinstance(raw["tweets"], list):
            return raw["tweets"]

        # Sometimes data is a dict keyed by tweet id
        # If values look like tweet dicts, return them
        values = list(raw.values())
        if values and all(isinstance(v, dict) for v in values):
            return values

    return []


def extract_text(tweet):
    """
    Return text for counting.
    Supports tweet dict formats and condensed text strings.
    """
    if isinstance(tweet, str):
        return tweet

    if not isinstance(tweet, dict):
        return ""

    if "text" in tweet and isinstance(tweet["text"], str):
        return tweet["text"]

    if "full_text" in tweet and isinstance(tweet["full_text"], str):
        return tweet["full_text"]

    return ""


def parse_created_at(tweet):
    """
    Parse a tweet timestamp into a datetime object.
    Tries multiple formats because archives differ.
    Returns None if missing/unparseable.
    """
    if not isinstance(tweet, dict):
        return None

    ts = (
        tweet.get("created_at")
        or tweet.get("createdAt")
        or tweet.get("date")
        or tweet.get("timestamp")
    )
    if not ts or not isinstance(ts, str):
        return None

    ts = ts.strip()

    
    fmts = [
        "%a %b %d %H:%M:%S %z %Y",
        "%Y-%m-%dT%H:%M:%S%z",      # ISO with tz
        "%Y-%m-%dT%H:%M:%S.%f%z",   # ISO with ms + tz
        "%Y-%m-%dT%H:%M:%S",        # ISO no tz
        "%Y-%m-%d %H:%M:%S",        # space separated
    ]

    
    if ts.endswith("Z"):
        ts = ts[:-1] + "+0000"

    
    if re.search(r"[+-]\d\d:\d\d$", ts):
        ts = ts[:-3] + ts[-2:]

    for fmt in fmts:
        try:
            dt = datetime.strptime(ts, fmt)
            # If no tzinfo provided, assume UTC (reasonable default for archive exports)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except ValueError:
            continue

    return None


def extract_source(tweet):
    """
    Extract tweet source/client if available.
    Different archives store this differently.
    Returns a readable string or None.
    """
    if not isinstance(tweet, dict):
        return None


    src = tweet.get("source")
    if isinstance(src, str) and src.strip():
        # If HTML anchor, extract text inside >...<
        m = re.search(r">(.*?)<", src)
        return (m.group(1) if m else src).strip()

  
    src = tweet.get("client")
    if isinstance(src, str) and src.strip():
        return src.strip()

    return None



LATEST_DATA_GLOB = "data_latest/*.json"

# Your current condensed archive files (works too, but the extra credit expects the "latest")
CONDENSED_GLOB = "trump_tweet_data_archive-master/condensed_*.json"


# ----------------------
# load tweets (keep full tweet objects for extra-credit plots)
# ----------------------
tweet_objs = []

latest_files = sorted(glob.glob(LATEST_DATA_GLOB))
condensed_files = sorted(glob.glob(CONDENSED_GLOB))

files_to_load = latest_files if latest_files else condensed_files

if not files_to_load:
    raise FileNotFoundError(
        "No tweet JSON files found.\n"
        "Create a folder 'data_latest/' and put your updated Trump Archive JSON file(s) there, OR\n"
        "make sure 'trump_tweet_data_archive-master/condensed_*.json' exists."
    )

print("\nLoading tweet data from:")
for filename in files_to_load:
    print(" -", filename)
    raw = load_json_any(filename)
    tweet_objs.extend(normalize_tweet_objects(raw))

print("\nTotal raw records loaded =", len(tweet_objs))


# ----------------------
# build texts list (for counting words)
# ----------------------
tweets_text = []
kept_objs = []  # keep dict tweets for extra-credit plots

for t in tweet_objs:
    txt = extract_text(t)
    if txt:
        tweets_text.append(txt)
    # Keep tweet dicts for extra credit plots
    if isinstance(t, dict):
        kept_objs.append(t)

total = len(tweets_text)
print("len(tweets_text) =", total)

if total == 0:
    raise ValueError(
        "I loaded data but extracted 0 tweet texts.\n"
        "This usually means your JSON format doesn't use 'text'/'full_text'.\n"
        "Open one JSON file and check what the text field is called."
    )


# ----------------------
# phrases to count (you already have 8; that's enough)
# ----------------------
phrases = [
    "obama",
    "trump",
    "mexico",
    "russia",
    "fake news",
    "mainstream media",
    "daca",
    "wall",
]

# ----------------------
# count occurrences (case-insensitive)
# ----------------------
counts = {p: 0 for p in phrases}

for tweet in tweets_text:
    text = tweet.lower()
    for phrase in phrases:
        if phrase in text:
            counts[phrase] += 1

print("counts=", counts)


# ----------------------
# compute percentages
# ----------------------
percents = {p: (counts[p] / total) * 100 for p in phrases}


# ----------------------
# markdown table output
# ----------------------
print("\n| phrase            | percent of tweets |")
print("| ----------------- | ----------------- |")

for phrase in sorted(phrases):
    # Right-justify phrase; percent formatted like 00.55
    print(f"| {phrase:>17} | {percents[phrase]:05.2f}             |")


# ----------------------
# bar chart (assignment requirement)
# ----------------------
labels = list(percents.keys())
values = list(percents.values())

plt.figure()
plt.bar(labels, values)
plt.xticks(rotation=45, ha="right")
plt.ylabel("Percent of Tweets")
plt.title("Keyword Frequency in Tweets")
plt.tight_layout()
plt.savefig("plot.png")
plt.show()


# ============================================================
# EXTRA CREDIT #2: Plot something NOT using "text"
# Option A (recommended): Tweets by hour-of-day using created_at
# ============================================================
hours = [0] * 24
parsed_count = 0

for t in kept_objs:
    dt = parse_created_at(t)
    if dt is None:
        continue
    hours[dt.hour] += 1
    parsed_count += 1

print("\nParsed timestamps for", parsed_count, "tweets (for hour-of-day plot).")

if parsed_count > 0:
    plt.figure()
    plt.bar(list(range(24)), hours)
    plt.xticks(list(range(24)))
    plt.xlabel("Hour of Day (0–23)")
    plt.ylabel("Number of Tweets")
    plt.title("Trump Tweets by Hour of Day (from created_at)")
    plt.tight_layout()
    plt.savefig("plot_hours.png")
    plt.show()
else:
    print("Could not parse any created_at timestamps; skipping plot_hours.png.")


# ============================================================
# OPTIONAL bonus extra-credit-ish plot:
# Tweet source/client distribution (if present)
# ============================================================
source_counts = {}
for t in kept_objs:
    src = extract_source(t)
    if not src:
        continue
    source_counts[src] = source_counts.get(src, 0) + 1

if source_counts:
    # take top 10 sources
    top = sorted(source_counts.items(), key=lambda kv: kv[1], reverse=True)[:10]
    src_labels = [k for k, _ in top]
    src_values = [v for _, v in top]

    plt.figure()
    plt.bar(src_labels, src_values)
    plt.xticks(rotation=45, ha="right")
    plt.ylabel("Number of Tweets")
    plt.title("Top Tweet Sources/Clients (non-text field)")
    plt.tight_layout()
    plt.savefig("plot_sources.png")
    plt.show()
    print("Saved plot_sources.png (top tweet sources).")
else:
    print("No tweet source/client field found; skipping plot_sources.png.")

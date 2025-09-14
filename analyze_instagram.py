# analyze_instagram.py
# Run: python analyze_instagram.py
import os, json, glob
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

sns.set(style="whitegrid")
OUTDIR = "ig_outputs"
os.makedirs(OUTDIR, exist_ok=True)

# --------- EDIT THIS: put the full path of the extracted Instagram folder here ----------
BASE_PATH = r"C:\Users\yavan\OneDrive\Desktop\instaCS"   # <<< REPLACE THIS
# --------------------------------------------------------------------------------------

def load_json(path):
    if not path or not os.path.exists(path):
        # print(f"❌ Not found: {path}")
        return None
    with open(path, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except Exception as e:
            print("❌ JSON load error for", path, e)
            return None

# Find files (robust)
def find_files(base, *parts, pattern="*.json"):
    path = os.path.join(base, *parts)
    if not os.path.exists(path):
        return []
    return sorted(glob.glob(os.path.join(path, pattern)))

# ----- Followers & Following -----
def extract_usernames_from_list_json(path):
    data = load_json(path)
    if not data:
        return []
    usernames = []
    # data expected as list of entries with "string_list_data"
    for entry in data:
        if isinstance(entry, dict) and entry.get("string_list_data"):
            try:
                usernames.append(entry["string_list_data"][0]["value"])
            except:
                pass
    return usernames

def extract_usernames_from_relationships(path, key_name):
    data = load_json(path)
    if not data or not isinstance(data, dict):
        return []
    usernames = []
    arr = data.get(key_name, [])
    for entry in arr:
        if entry and isinstance(entry, dict) and entry.get("string_list_data"):
            try:
                usernames.append(entry["string_list_data"][0]["value"])
            except:
                pass
    return usernames

# ----- Generic activity loader -----
def load_activity_files(base, folder_rel):
    files = find_files(base, *folder_rel.split("/"), pattern="*.json")
    rows = []
    for f in files:
        d = load_json(f)
        if isinstance(d, list):
            rows.extend(d)
        elif isinstance(d, dict):
            # sometimes dict contains nested arrays - try to pull the top array
            for v in d.values():
                if isinstance(v, list):
                    rows.extend(v)
    return rows, files

# ---- Try to discover followers/following files ----
conn_dir = os.path.join(BASE_PATH, "connections", "followers_and_following")
followers_files = []
following_files = []
if os.path.exists(conn_dir):
    for fname in os.listdir(conn_dir):
        if fname.lower().startswith("followers"):
            followers_files.append(os.path.join(conn_dir, fname))
        if fname.lower().startswith("following"):
            following_files.append(os.path.join(conn_dir, fname))

# load followers
followers = []
for f in followers_files:
    # some exports are list-of-entries, some are dict wrappers
    data = load_json(f)
    if isinstance(data, list):
        followers += extract_usernames_from_list_json(f)
    elif isinstance(data, dict):
        # try common keys
        if "relationships_followers" in data:
            followers += extract_usernames_from_relationships(f, "relationships_followers")
        else:
            # fallback: try to treat dict like list-of-values
            # e.g., sometimes the json itself is a list stored as value
            for v in data.values():
                if isinstance(v, list):
                    # save to a temp file then extract
                    for entry in v:
                        if isinstance(entry, dict) and entry.get("string_list_data"):
                            try:
                                followers.append(entry["string_list_data"][0]["value"])
                            except:
                                pass

# load following
following = []
for f in following_files:
    data = load_json(f)
    if isinstance(data, list):
        following += extract_usernames_from_list_json(f)
    elif isinstance(data, dict):
        if "relationships_following" in data:
            following += extract_usernames_from_relationships(f, "relationships_following")
        else:
            for v in data.values():
                if isinstance(v, list):
                    for entry in v:
                        if isinstance(entry, dict) and entry.get("string_list_data"):
                            try:
                                following.append(entry["string_list_data"][0]["value"])
                            except:
                                pass

# dedupe
followers = list(dict.fromkeys(followers))
following = list(dict.fromkeys(following))

# ---- Load likes and comments activity ----
liked_rows, liked_files = load_activity_files(BASE_PATH, "your_instagram_activity/likes")
comment_rows, comment_files = load_activity_files(BASE_PATH, "your_instagram_activity/comments")

# Try to find post-media (your posts) - several possible places
media_rows = []
media_candidate_paths = [
    os.path.join(BASE_PATH, "your_instagram_activity", "media", "media.json"),
    os.path.join(BASE_PATH, "your_instagram_activity", "media", "media_posts.json"),
    os.path.join(BASE_PATH, "media", "media.json"),
    os.path.join(BASE_PATH, "media", "media_posts.json"),
]
for p in media_candidate_paths:
    if os.path.exists(p):
        data = load_json(p)
        if isinstance(data, list):
            media_rows = data
            break

# If not found, also try any json under your_instagram_activity/media
if not media_rows:
    files = find_files(BASE_PATH, "your_instagram_activity", "media", pattern="*.json")
    for f in files:
        d = load_json(f)
        if isinstance(d, list) and len(d) > 0:
            media_rows = d
            break

# ----- Make DataFrames -----
df_followers = pd.DataFrame({"username": followers})
df_following = pd.DataFrame({"username": following})

df_likes = pd.DataFrame(liked_rows) if liked_rows else pd.DataFrame()
df_comments = pd.DataFrame(comment_rows) if comment_rows else pd.DataFrame()
df_media = pd.json_normalize(media_rows) if media_rows else pd.DataFrame()

# Save CSVs for Power BI
df_followers.to_csv(os.path.join(OUTDIR, "followers.csv"), index=False)
df_following.to_csv(os.path.join(OUTDIR, "following.csv"), index=False)
df_likes.to_csv(os.path.join(OUTDIR, "liked_posts_raw.csv"), index=False)
df_comments.to_csv(os.path.join(OUTDIR, "comments_raw.csv"), index=False)
df_media.to_csv(os.path.join(OUTDIR, "my_posts_raw.csv"), index=False)

# ----- Basic summary print -----
print()
for f in followers_files:
    print("📂 followers file:", os.path.basename(f), "exists")
for f in following_files:
    print("📂 following file:", os.path.basename(f), "exists")
for f in liked_files:
    print("📂 likes file:", os.path.basename(f))
for f in comment_files:
    print("📂 comments file:", os.path.basename(f))

print("\n📊 Summary (saved CSVs to ig_outputs/)\n")
print("✅ Followers count:", len(df_followers))
print("✅ Following count:", len(df_following))
print("✅ Liked posts records:", len(df_likes))
print("✅ Comment records:", len(df_comments))
print("✅ My posts records (media):", len(df_media))

# ----- Export "not following back" lists -----
followers_set = set(df_followers["username"].dropna().astype(str))
following_set = set(df_following["username"].dropna().astype(str))

not_following_back = sorted(list(following_set - followers_set))
you_dont_follow_back = sorted(list(followers_set - following_set))

pd.DataFrame({"username": not_following_back}).to_csv(os.path.join(OUTDIR, "not_following_back.csv"), index=False)
pd.DataFrame({"username": you_dont_follow_back}).to_csv(os.path.join(OUTDIR, "you_dont_follow_back.csv"), index=False)

print("\n👀 Not following you back:", len(not_following_back))
print("🤝 You don't follow back:", len(you_dont_follow_back))

# ----- Quick visualizations (if we have timestamps/likes) -----
# My posts: attempt to parse creation timestamp if present
if not df_media.empty:
    # common timestamp keys
    ts_key = None
    for candidate in ["media.creation_timestamp", "creation_timestamp", "media.creation_time", "timestamp", "taken_at_timestamp"]:
        if candidate in df_media.columns:
            ts_key = candidate
            break
    if ts_key:
        df_media["created_dt"] = pd.to_datetime(df_media[ts_key], unit='s', errors='coerce')
        df_media["year_month"] = df_media["created_dt"].dt.to_period("M")
        monthly = df_media.groupby("year_month").size().rename("post_count").reset_index()
        monthly.to_csv(os.path.join(OUTDIR, "posts_per_month.csv"), index=False)
        # plot posts per month
        plt.figure(figsize=(10,4))
        monthly["year_month"] = monthly["year_month"].astype(str)
        sns.barplot(data=monthly, x="year_month", y="post_count")
        plt.xticks(rotation=45, ha="right")
        plt.title("My posts per month")
        plt.tight_layout()
        plt.savefig(os.path.join(OUTDIR, "posts_per_month.png"))
        plt.clf()
    # attempt likes field
    like_fields = [c for c in df_media.columns if "like" in c.lower() or "likes" in c.lower()]
    if like_fields:
        lf = like_fields[0]
        df_media[lf] = pd.to_numeric(df_media[lf], errors='coerce')
        top_by_likes = df_media.sort_values(lf, ascending=False).head(10)
        top_by_likes.to_csv(os.path.join(OUTDIR, "top_posts_by_likes.csv"), index=False)
        # plot
        plt.figure(figsize=(8,5))
        sns.barplot(y=top_by_likes.get("caption", top_by_likes.columns[0])[:10], x=top_by_likes[lf])
        plt.title("Top posts by likes (top 10)")
        plt.tight_layout()
        plt.savefig(os.path.join(OUTDIR, "top_posts_by_likes.png"))
        plt.clf()

# liked posts: if we have timestamps, show monthly liked count
if not df_likes.empty:
    # try to find timestamp/key names
    for key in ["time", "timestamp", "created_at", "date"]:
        if key in df_likes.columns:
            df_likes["liked_dt"] = pd.to_datetime(df_likes[key], unit='s', errors='coerce')
            break
    if "liked_dt" in df_likes.columns:
        df_likes["ym"] = df_likes["liked_dt"].dt.to_period("M")
        liked_monthly = df_likes.groupby("ym").size().rename("liked_count").reset_index()
        liked_monthly.to_csv(os.path.join(OUTDIR, "liked_per_month.csv"), index=False)
        plt.figure(figsize=(10,4))
        liked_monthly["ym"] = liked_monthly["ym"].astype(str)
        sns.lineplot(data=liked_monthly, x="ym", y="liked_count", marker="o")
        plt.xticks(rotation=45)
        plt.title("Posts you liked - monthly")
        plt.tight_layout()
        plt.savefig(os.path.join(OUTDIR, "liked_per_month.png"))
        plt.clf()

print("\n✅ Outputs saved in folder:", OUTDIR)
print("Open the CSVs and PNGs in that folder and upload to Power BI / include in your repo.")

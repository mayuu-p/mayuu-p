#!/usr/bin/env python3
"""Refresh the verified public GitHub metrics embedded in assets/profile.svg."""
import json, os, urllib.request, xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
USER="mayuu-p"; PATH="assets/profile.svg"; NS="{http://www.w3.org/2000/svg}"
ET.register_namespace("", "http://www.w3.org/2000/svg")
def api(url):
    headers={"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"MayuuLabs-Profile-Metrics"}
    token=os.getenv("GITHUB_TOKEN")
    if token: headers["Authorization"]="Bearer "+token
    with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=30) as r: return json.load(r)
user=api(f"https://api.github.com/users/{USER}")
repos=api(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner&sort=updated")
if not isinstance(repos,list): raise RuntimeError("GitHub repository API did not return a list")
stars=sum(x.get("stargazers_count",0) for x in repos); forks=sum(x.get("forks_count",0) for x in repos)
counts=Counter(x.get("language") or "Other" for x in repos); top=counts.most_common(3); other=sum(v for k,v in counts.items() if k not in dict(top)); total=len(repos)
tree=ET.parse(PATH); nodes={e.attrib.get("id"):e for e in tree.getroot().iter() if e.attrib.get("id")}
def put(key,value):
    if key not in nodes: raise RuntimeError("Missing SVG metric "+key)
    nodes[key].text=str(value)
put("stat-stars",stars); put("stat-forks",forks); put("stat-repos",total); put("stat-followers",user.get("followers","—"))
put("snapshot-date","UPDATED "+datetime.now(timezone.utc).strftime("%Y-%m-%d")+" · LIVE REPO DATA")
for i,prefix in enumerate(("lang-html","lang-js","lang-ts")):
    lang,n=top[i] if i<len(top) else ("—",0); pct=(n/total*100) if total else 0
    put(prefix+"-name",lang); put(prefix+"-value",f"{n} repos · {pct:.1f}%")
put("lang-other-name","Other / unclassified"); put("lang-other-value",f"{other} · {(other/total*100 if total else 0):.1f}%")
tree.write(PATH,encoding="UTF-8",xml_declaration=True)
print(f"Updated {total} repos / {stars} stars / {forks} forks / {user.get('followers',0)} followers")

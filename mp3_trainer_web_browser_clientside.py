import streamlit as st
import os, base64, json
from pathlib import Path
import streamlit.components.v1 as components

# ============================================================
# SIMPLE CADENCES — PURE CLIENT-SIDE AUDIO (iPad-safe)
# Added ⛔ Stop button
# ============================================================

FOLDER_PATH = Path.cwd()
FOLDER_NAME = FOLDER_PATH.name

st.set_page_config(page_title=f"🎵 {FOLDER_NAME}", page_icon="🎼", layout="centered")
st.markdown(f"<h2 style='text-align:center;'>🎼 {FOLDER_NAME}</h2>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;color:gray;'>Tap Next to play; Reveal shows the file name.</p>", unsafe_allow_html=True)
st.divider()

# Collect MP3 files
files = sorted([f for f in FOLDER_PATH.iterdir() if f.suffix.lower() == ".mp3"])
if not files:
    st.error("❌ No MP3 files found in this folder.")
    st.stop()

# Build inline base64 data URLs
def to_data_url(p: Path) -> dict:
    data = p.read_bytes()
    b64 = base64.b64encode(data).decode("ascii")
    return {"name": p.name, "url": f"data:audio/mp3;base64,{b64}"}

all_items = [to_data_url(p) for p in files]

def is_major(name: str): return "major" in name.lower() and "minor" not in name.lower()
def is_minor(name: str): return "minor" in name.lower()

major_items = [x for x in all_items if is_major(x["name"])]
minor_items = [x for x in all_items if is_minor(x["name"])]

payload = {"all": all_items, "major": major_items, "minor": minor_items}

components.html(f"""
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<style>
  body {{ font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; }}
  .wrap {{ max-width: 720px; margin: 0 auto; }}
  .row {{ display:flex; gap:.5rem; justify-content:space-between; margin:.5rem 0; flex-wrap:wrap; }}
  button {{
    flex:1 1 22%; padding:.75rem 1rem; border:0; border-radius:12px;
    background:#111; color:#fff; font-size:16px; cursor:pointer;
  }}
  button:active {{ transform:scale(0.97); }}
  .pill {{
    display:inline-block; padding:.4rem .75rem; border-radius:999px; background:#f2f2f2; margin-right:.5rem;
    cursor:pointer; user-select:none;
  }}
  #status {{ color:#888; text-align:center; margin-top:.5rem; }}
  #answer {{ text-align:center; font-weight:600; color:#00b37d; }}
  audio {{ width:100%; margin-top:.5rem; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="row">
    <button id="nextBtn">▶️ Next</button>
    <button id="replayBtn">🔁 Replay</button>
    <button id="revealBtn">👀 Reveal</button>
    <button id="stopBtn">⛔ Stop</button>
  </div>

  <div class="row" style="justify-content:center;">
    <label class="pill"><input type="radio" name="mode" value="all" checked> All</label>
    <label class="pill"><input type="radio" name="mode" value="major"> Major</label>
    <label class="pill"><input type="radio" name="mode" value="minor"> Minor</label>
  </div>

  <audio id="player" controls></audio>
  <div id="status">Press ▶️ Next to begin</div>
  <div id="answer" style="display:none;"></div>
  <div style="text-align:center; font-size:12px; color:#777; margin-top:12px;">
    Made for Charlie’s Baroque Compendium 🎹
  </div>
</div>

<script>
  const DATA = {json.dumps(payload)};
  const player = document.getElementById('player');
  const statusEl = document.getElementById('status');
  const answerEl = document.getElementById('answer');
  const nextBtn = document.getElementById('nextBtn');
  const replayBtn = document.getElementById('replayBtn');
  const revealBtn = document.getElementById('revealBtn');
  const stopBtn = document.getElementById('stopBtn');
  const modeInputs = [...document.querySelectorAll('input[name="mode"]')];
  let current = null;

  function candidates(mode) {{
    if (mode==='major' && DATA.major.length) return DATA.major;
    if (mode==='minor' && DATA.minor.length) return DATA.minor;
    return DATA.all;
  }}
  function pickRandom(arr) {{ return arr[Math.floor(Math.random()*arr.length)]; }}
  function setStatus(msg) {{ statusEl.textContent = msg; }}
  function hideAnswer() {{ answerEl.style.display='none'; answerEl.textContent=''; }}
  function showAnswer() {{
    if (current) {{
      answerEl.textContent = '🎵 ' + current.name;
      answerEl.style.display = 'block';
    }}
  }}

  function playItem(item) {{
    current = item;
    hideAnswer();
    player.src = item.url;
    player.load();
    player.play().catch(()=>{{}});
    setStatus('Playing — guess the key!');
  }}

  function onNext() {{
    const mode = (modeInputs.find(i=>i.checked)||{{value:'all'}}).value;
    const list = candidates(mode);
    if (!list.length) return setStatus('No files for this mode.');
    playItem(pickRandom(list));
  }}
  function onReplay() {{
    if (!current) return setStatus('Nothing to replay.');
    playItem(current);
  }}
  function onReveal() {{ showAnswer(); }}
  function onStop() {{
    player.pause();
    player.currentTime = 0;
    setStatus('⛔ Stopped');
  }}

  nextBtn.onclick = onNext;
  replayBtn.onclick = onReplay;
  revealBtn.onclick = onReveal;
  stopBtn.onclick = onStop;
  modeInputs.forEach(r=>r.addEventListener('change', hideAnswer));
</script>
</body>
</html>
""",
height=520,
scrolling=False,
)

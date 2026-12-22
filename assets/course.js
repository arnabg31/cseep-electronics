/* course.js — সব মডিউল পেজের সাধারণ ফাংশন (অডিও, পাঠ, ভিডিও, কুইজ, চেকলিস্ট) */
var P = window.PAGE || {};
var textbookData = P.textbook || {};
var audioCandidateMatrix = P.audio || {};
var allUnitKeys = P.unitKeys || [];
var currentActiveUnit = allUnitKeys[0] || '';

function toBn(n) { return String(n).replace(/[0-9]/g, function (d) { return "০১২৩৪৫৬৭৮৯".charAt(d); }); }
function lsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
function lsSet(k, v) { try { if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) {} }

/* ---------- ট্রেইনার ভিডিও (video-store.js এগুলো ওভাররাইড করে) ---------- */
function storageKeyForUnit(unitKey) { return P.storagePrefix + unitKey; }
function getSavedTrainerUrl(unitKey) { return (lsGet(storageKeyForUnit(unitKey)) || '').trim(); }
function setSavedTrainerUrl(unitKey, url) { lsSet(storageKeyForUnit(unitKey), url ? url.trim() : null); }

function refreshTrainerHubUI() {
    var selectEl = document.getElementById('hubUnitSelect');
    var inputEl = document.getElementById('hubVideoUrlInput');
    var statusEl = document.getElementById('trainerHubStatus');
    if (!selectEl || !inputEl || !statusEl) return;
    inputEl.value = window.getSavedTrainerUrl(selectEl.value);
    var saved = 0;
    for (var i = 0; i < allUnitKeys.length; i++) if (window.getSavedTrainerUrl(allUnitKeys[i])) saved++;
    statusEl.innerText = toBn(saved) + ' / ' + toBn(allUnitKeys.length) + ' সেকশনে কাস্টম লিংক সেভড';
}
function onHubUnitChange() {
    var s = document.getElementById('hubUnitSelect');
    document.getElementById('hubVideoUrlInput').value = window.getSavedTrainerUrl(s.value);
}
function saveHubVideo() {
    var s = document.getElementById('hubUnitSelect');
    var val = document.getElementById('hubVideoUrlInput').value.trim();
    if (!val) { alert("দয়া করে একটি YouTube বা Google Drive ভিডিও লিংক পেস্ট করুন।"); return; }
    window.setSavedTrainerUrl(s.value, val);
    alert("এই সেকশনের ভিডিও লিংক মডিউল ফোল্ডারে (videos.js ফাইলে) সেভ করা হচ্ছে।");
}
function previewHubVideo() {
    var s = document.getElementById('hubUnitSelect');
    var unitKey = s.value;
    var label = s.options[s.selectedIndex].text;
    var val = document.getElementById('hubVideoUrlInput').value.trim() || window.getSavedTrainerUrl(unitKey);
    if (!val) { alert("এই সেকশনের জন্য এখনো কোনো লিংক সেভ করা হয়নি।"); return; }
    window.setSavedTrainerUrl(unitKey, val);
    window.openVideo(val, label + " (ট্রেইনার ভিডিও)", unitKey);
}
function resetHubVideo() {
    var s = document.getElementById('hubUnitSelect');
    window.setSavedTrainerUrl(s.value, "");
    document.getElementById('hubVideoUrlInput').value = "";
    alert("এই সেকশনের সেভ করা লিংক মুছে ফেলা হয়েছে।");
}

/* ---------- অডিও ---------- */
function playAudioTrack(key, title) {
    var player = document.getElementById('globalAudioPlayer');
    var sub = document.getElementById('playerStatusSub');
    document.getElementById('bottomAudioBar').classList.add('active');
    document.getElementById('playerTrackTitle').innerText = '🎙️ ' + title;
    sub.innerText = 'ফাইল খোঁজা হচ্ছে...'; sub.style.color = '';
    var candidates = audioCandidateMatrix[key] || [];
    var i = 0;
    function next() {
        if (i < candidates.length) {
            var f = candidates[i++];
            player.src = f;
            player.play().then(function () {
                sub.innerText = 'সক্রিয় ফাইল: ' + f; sub.style.color = '#d9f99d';
            }).catch(next);
        } else {
            sub.innerText = '⚠️ ফোল্ডারে ' + (candidates[0] || '') + ' ফাইলটি পাওয়া যায়নি। রেকর্ড করে ফোল্ডারে রাখুন বা "ফাইল লোড" চাপুন।';
            sub.style.color = '#fecaca';
        }
    }
    next();
}
function manualLoadAudio(event) {
    var file = event.target.files[0];
    if (!file) return;
    var player = document.getElementById('globalAudioPlayer');
    player.src = URL.createObjectURL(file); player.play();
    document.getElementById('playerTrackTitle').innerText = '🎙️ ম্যানুয়াল প্লেব্যাক';
    var sub = document.getElementById('playerStatusSub');
    sub.innerText = 'চলছে: ' + file.name; sub.style.color = '#d9f99d';
}
function closeBottomBar() {
    document.getElementById('globalAudioPlayer').pause();
    document.getElementById('bottomAudioBar').classList.remove('active');
}

/* ---------- বিস্তারিত পাঠ ---------- */
function openDetail(key) {
    document.getElementById('modalTitle').innerText = (P.titles && P.titles[key] ? P.titles[key] : 'বিস্তারিত পাঠ') + ' (বিস্তারিত পাঠ)';
    document.getElementById('modalText').innerHTML = textbookData[key] || '<p>তথ্য লোড হচ্ছে...</p>';
    document.getElementById('detailModal').classList.add('active');
    document.body.style.overflow = 'hidden';
}
function closeModal(id) {
    document.getElementById(id).classList.remove('active');
    document.body.style.overflow = '';
}

/* ---------- ভিডিও ---------- */
function extractYouTubeEmbed(url) {
    var id = "";
    if (url.indexOf("shorts/") !== -1) id = url.split("shorts/")[1].split("?")[0].split("/")[0];
    else if (url.indexOf("v=") !== -1) id = url.split("v=")[1].split("&")[0];
    else if (url.indexOf("youtu.be/") !== -1) id = url.split("youtu.be/")[1].split("?")[0];
    else if (url.indexOf("embed/") !== -1) id = url.split("embed/")[1].split("?")[0];
    else if (/^[a-zA-Z0-9_-]{11}$/.test(url)) id = url;
    return id ? "https://www.youtube.com/embed/" + id + "?autoplay=1" : "";
}
function openVideo(videoSource, title, unitKey) {
    if (unitKey) currentActiveUnit = unitKey;
    var saved = unitKey ? window.getSavedTrainerUrl(unitKey) : "";
    var raw = (saved || videoSource || "").trim();
    var iframe = document.getElementById('videoPlayerFrame');
    var vid = document.getElementById('directVideoPlayer');
    var hint = document.getElementById('videoEmptyHint');
    document.getElementById('videoModalTitle').innerText = saved ? (title + " [সেভড ট্রেইনার ভিডিও]") : title;
    hint.style.display = raw ? 'none' : 'block';
    if (raw.indexOf("blob:") === 0) {
        iframe.style.display = "none"; iframe.src = "";
        vid.style.display = "block"; vid.src = raw; vid.play().catch(function () {});
    } else {
        vid.pause(); vid.style.display = "none"; vid.removeAttribute('src');
        iframe.style.display = raw ? "block" : "none";
        if (!raw) iframe.src = "";
        else if (raw.indexOf("drive.google.com") !== -1) {
            var m = raw.match(/\/file\/d\/([a-zA-Z0-9_-]+)/) || raw.match(/[?&]id=([a-zA-Z0-9_-]+)/);
            iframe.src = (m && m[1]) ? "https://drive.google.com/file/d/" + m[1] + "/preview" : raw;
        } else iframe.src = extractYouTubeEmbed(raw) || raw;
    }
    document.getElementById('videoModal').classList.add('active');
    document.body.style.overflow = 'hidden';
}
function closeVideoModal() {
    var iframe = document.getElementById('videoPlayerFrame');
    var vid = document.getElementById('directVideoPlayer');
    iframe.src = ""; vid.onerror = null; vid.pause(); vid.removeAttribute("src");
    document.getElementById('videoModal').classList.remove('active');
    document.body.style.overflow = '';
}

/* ---------- সত্য/মিথ্যা ---------- */
function answerTF(btn, val) {
    var item = btn.closest('.tf-item');
    var ok = (val === (item.getAttribute('data-ans') === 't'));
    item.classList.remove('right', 'wrong');
    item.classList.add(ok ? 'right' : 'wrong');
    item.setAttribute('data-ok', ok ? '1' : '0');
    item.querySelector('.tf-fb').innerText = (ok ? '✔ সঠিক উত্তর! ' : '✘ ভুল উত্তর। ') + item.getAttribute('data-fb');
    var all = document.querySelectorAll('.tf-item'), done = 0, good = 0;
    for (var i = 0; i < all.length; i++) if (all[i].hasAttribute('data-ok')) { done++; if (all[i].getAttribute('data-ok') === '1') good++; }
    document.getElementById('tfScore').innerText = 'আপনার স্কোর: ' + toBn(good) + ' / ' + toBn(all.length) + (done === all.length ? ' — সম্পন্ন!' : '');
}

/* ---------- চেকলিস্ট (ব্রাউজারে মনে রাখে) ---------- */
function syncChecklist(save) {
    var groups = document.querySelectorAll('[data-chk-group]');
    for (var g = 0; g < groups.length; g++) {
        var grp = groups[g], id = grp.getAttribute('data-chk-group');
        var items = grp.querySelectorAll('.chk-item'), n = 0, state = [];
        for (var i = 0; i < items.length; i++) {
            var c = items[i].querySelector('input');
            items[i].classList.toggle('checked', c.checked);
            if (c.checked) n++;
            state.push(c.checked ? 1 : 0);
        }
        if (save) lsSet(P.storagePrefix + 'chk_' + id, state.join(''));
        var pct = items.length ? Math.round(n / items.length * 100) : 0;
        var bar = document.getElementById('bar_' + id), st = document.getElementById('st_' + id);
        if (bar) bar.style.width = pct + '%';
        if (st) st.innerText = toBn(n) + ' / ' + toBn(items.length) + ' টি সম্পন্ন';
    }
}
function restoreChecklist() {
    var groups = document.querySelectorAll('[data-chk-group]');
    for (var g = 0; g < groups.length; g++) {
        var id = groups[g].getAttribute('data-chk-group');
        var s = lsGet(P.storagePrefix + 'chk_' + id) || '';
        var inputs = groups[g].querySelectorAll('.chk-item input');
        for (var i = 0; i < inputs.length; i++) inputs[i].checked = s.charAt(i) === '1';
    }
    syncChecklist(false);
}

/* ---------- দক্ষতা-চেকলিস্ট (মডিউল ৬) ---------- */
function setComp(btn, level) {
    var row = btn.closest('.comp-row');
    var bs = row.querySelectorAll('button');
    for (var i = 0; i < bs.length; i++) bs[i].classList.toggle('on', bs[i] === btn);
    row.setAttribute('data-level', level);
    saveComp();
}
function saveComp() {
    var rows = document.querySelectorAll('.comp-row'), s = '', comp = 0;
    for (var i = 0; i < rows.length; i++) {
        var l = rows[i].getAttribute('data-level'); s += (l === null ? '-' : l);
        if (l === '2') comp++;
    }
    lsSet(P.storagePrefix + 'comp', s);
    var st = document.getElementById('compStatus'), bar = document.getElementById('compBar');
    if (st) st.innerText = toBn(comp) + ' / ' + toBn(rows.length) + ' টি দক্ষতায় "দক্ষ"';
    if (bar) bar.style.width = (rows.length ? Math.round(comp / rows.length * 100) : 0) + '%';
}
function restoreComp() {
    var rows = document.querySelectorAll('.comp-row');
    if (!rows.length) return;
    var s = lsGet(P.storagePrefix + 'comp') || '';
    for (var i = 0; i < rows.length; i++) {
        var l = s.charAt(i);
        if (l && l !== '-') {
            rows[i].setAttribute('data-level', l);
            var b = rows[i].querySelector('button.l' + l); if (b) b.classList.add('on');
        }
    }
    saveComp();
}

/* ---------- নোট (textarea) ব্রাউজারে মনে রাখা ---------- */
function bindNotes() {
    var tas = document.querySelectorAll('textarea[data-note]');
    for (var i = 0; i < tas.length; i++) (function (ta) {
        var k = P.storagePrefix + 'note_' + ta.getAttribute('data-note');
        ta.value = lsGet(k) || '';
        ta.addEventListener('input', function () { lsSet(k, ta.value); });
    })(tas[i]);
}

window.addEventListener('click', function (e) {
    if (e.target.classList && e.target.classList.contains('modal-overlay')) { closeModal('detailModal'); closeVideoModal(); }
});
window.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { closeModal('detailModal'); closeVideoModal(); }
});
document.addEventListener('DOMContentLoaded', function () {
    refreshTrainerHubUI(); restoreChecklist(); restoreComp(); bindNotes();
});

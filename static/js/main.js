const socket = io();
let running  = false;
let riskHist = new Array(20).fill(0);

const ZONE_COLORS = {A:"#00e5ff",B:"#ff2d55",C:"#00ff88",D:"#ffd60a",E:"#bf5af2",F:"#ff6b00"};
const EM_COLORS   = {neutral:"#4a7a9b",focused:"#00e5ff",stressed:"#ff6b00",tired:"#a855f7",alert:"#00ff88",confused:"#ffd60a"};

/* SLIDESHOW */
(function(){
  var slides = document.querySelectorAll('.slide');
  var dots   = document.querySelectorAll('.sdot');
  var cur = 0, timer;
  function go(n){
    cur = (n + slides.length) % slides.length;
    document.querySelector('.slideshow-inner').style.transform = 'translateX(-' + (cur * 100) + '%)';
    dots.forEach(function(d,i){ d.classList.toggle('active', i === cur); });
  }
  dots.forEach(function(d,i){ d.addEventListener('click', function(){ clearInterval(timer); go(i); start(); }); });
  function start(){ timer = setInterval(function(){ go(cur+1); }, 5500); }
  go(0); start();
})();

/* CLOCK */
function tick(){ document.getElementById('clk').textContent = new Date().toLocaleTimeString('en-GB'); }
setInterval(tick, 1000); tick();

/* TOGGLE */
function toggleSystem(){ socket.emit(running ? 'stop' : 'start'); }

/* SOCKET */
socket.on('status', function(d){ running = d.running; syncBtn(); });

socket.on('frame_update', function(d){
  riskHist.push(d.risk); riskHist.shift();
  updateGauge(d.risk);
  updateSignals(d);
  updateMetrics(d);
  updateSparkline();
  updateProcedure(d);
  updateEmotion(d);
  updateAnalytics(d);
});

socket.on('new_alert', function(a){ prependAlert(a); flashCamera(); });

function syncBtn(){
  var b = document.getElementById('startBtn');
  b.textContent = running ? 'STOP SYSTEM' : 'ACTIVATE';
  b.classList.toggle('live', running);
  document.getElementById('camStatus').textContent = running ? 'LIVE - ML ACTIVE' : 'OFFLINE';
  var dot = document.getElementById('liveDot');
  dot.style.background = running ? '#ff2d55' : '#3d6080';
  dot.style.boxShadow  = running ? '0 0 8px #ff2d55' : 'none';
  dot.style.animation  = running ? 'blinkDot 1s step-end infinite' : 'none';
  var sb = document.getElementById('scanBar');
  sb.style.animation = running ? 'scanAnim 4s ease-in-out infinite' : 'none';
}

/* GAUGE */
function updateGauge(risk){
  var off   = 470 - (risk/100)*470;
  var color = risk>75 ? 'var(--r)' : risk>45 ? 'var(--o)' : risk>20 ? 'var(--y)' : 'var(--c)';
  var fill  = document.getElementById('gFill');
  var val   = document.getElementById('gVal');
  fill.style.strokeDashoffset = off;
  fill.style.stroke = color;
  fill.style.filter = 'drop-shadow(0 0 8px ' + color + ')';
  val.textContent   = Math.round(risk) + '%';
  val.style.color   = color;
  var gs = document.getElementById('gStatus');
  if(risk>75)      { gs.textContent='!! CRITICAL'; gs.style.color='var(--r)'; gs.style.borderColor='var(--r)'; gs.style.background='rgba(255,45,85,.12)'; }
  else if(risk>45) { gs.textContent='>> HIGH RISK'; gs.style.color='var(--o)'; gs.style.borderColor='var(--o)'; gs.style.background='rgba(255,107,0,.1)'; }
  else if(risk>20) { gs.textContent='~ MODERATE';  gs.style.color='var(--y)'; gs.style.borderColor='var(--y)'; gs.style.background='rgba(255,214,10,.08)'; }
  else             { gs.textContent='OK NOMINAL';  gs.style.color='var(--g)'; gs.style.borderColor='var(--g)'; gs.style.background='rgba(0,255,136,.08)'; }
}

/* ML SIGNALS */
function updateSignals(d){
  setSig('sFatigue',   d.fatigue,   d.fatigue>70  ? 'var(--r)' : d.fatigue>45  ? 'var(--o)' : 'var(--p)');
  setSig('sAttention', d.attention, d.attention<35 ? 'var(--r)' : d.attention<60 ? 'var(--o)' : 'var(--g)');
  setSig('sAnomaly',   d.anomaly,   d.anomaly>65  ? 'var(--r)' : d.anomaly>35  ? 'var(--o)' : 'var(--b)');
  setTxt('eyeState',  d.eye_state  || '--');
  setTxt('gazeState', d.gaze_state || '--');
  setTxt('detCount',  (d.detections || 0) + ' obj');
}
function setSig(id, pct, color){
  var row = document.getElementById(id); if(!row) return;
  row.querySelector('.sig-val').textContent = Math.round(pct) + '%';
  row.querySelector('.sig-val').style.color = color;
  var bar = row.querySelector('.sig-bar');
  bar.style.width = pct + '%'; bar.style.background = color;
}
function setTxt(id, v){ var e = document.getElementById(id); if(e) e.textContent = v; }

/* METRICS */
function updateMetrics(d){
  var s = d.stats || {};
  setMet('mRisk',      Math.round(d.risk),      d.risk,                          'var(--r)');
  setMet('mFatigue',   Math.round(d.fatigue),   d.fatigue,                       'var(--p)');
  setMet('mAttention', Math.round(d.attention), d.attention,                     'var(--g)');
  setMet('mIncidents', s.total_incidents||0,    Math.min((s.total_incidents||0)*3,100), 'var(--o)');
  setMet('mPrevented', s.prevented||0,          Math.min((s.prevented||0)*3,100),      'var(--c)');
  setMet('mAnomaly',   Math.round(d.anomaly),   d.anomaly,                       'var(--b)');
}
function setMet(id, val, pct, color){
  var el = document.getElementById(id); if(!el) return;
  el.querySelector('.met-val').textContent = val;
  el.querySelector('.met-val').style.color = color;
  var b = el.querySelector('.met-bar');
  b.style.width = pct + '%'; b.style.background = color;
}

/* SPARKLINE */
function updateSparkline(){
  var w = document.getElementById('sparkWrap'); if(!w) return;
  w.innerHTML = '';
  riskHist.forEach(function(v){
    var h     = Math.max((v/100)*108, 3);
    var color = v>75 ? 'var(--r)' : v>45 ? 'var(--o)' : v>20 ? 'var(--y)' : 'var(--c)';
    w.innerHTML += '<div class="spark-bar" style="height:'+h+'px;background:linear-gradient(180deg,'+color+','+color+'44)"></div>';
  });
}

/* PROCEDURE */
function updateProcedure(d){
  var wrap  = document.getElementById('procSteps'); if(!wrap) return;
  var STEPS = ['check_guard','power_on','set_params','operate','power_off'];
  var prog  = Math.round((d.seq_progress||0) * STEPS.length);
  wrap.innerHTML = STEPS.map(function(s,i){
    var cls  = i < prog ? 'done' : i === prog ? 'active' : '';
    var icon = i < prog ? 'V' : i === prog ? '>' : (i+1);
    return '<div class="ps"><div class="ps-dot '+cls+'">'+icon+'</div><div class="ps-lbl">'+s.replace('_',' ')+'</div></div>';
  }).join('');
  setTxt('curStep', d.seq_step || '--');
}

/* EMOTION */
function updateEmotion(d){
  var grid = document.getElementById('emGrid'); if(!grid) return;
  var EMOS     = ['neutral','focused','stressed','tired','alert','confused'];
  var dominant = d.emotion || 'neutral';
  var scores   = {}; var rem = 1.0;
  EMOS.forEach(function(e){
    if(e === dominant){ scores[e] = 0.35 + Math.random()*0.25; rem -= scores[e]; }
  });
  EMOS.forEach(function(e){ if(!(e in scores)){ scores[e] = Math.random() * rem / (EMOS.length - 1); } });
  grid.innerHTML = EMOS.map(function(e){
    var pct = Math.round((scores[e]||0)*100);
    var col = EM_COLORS[e] || 'var(--c)';
    return '<div class="em-item '+(e===dominant?'top':'')+'">'+
      '<div class="em-name">'+e+'</div>'+
      '<div class="em-bar-wrap"><div class="em-bar" style="width:'+pct+'%;background:'+col+'"></div></div>'+
      '<div class="em-pct">'+pct+'%</div></div>';
  }).join('');
}

/* ANALYTICS */
function updateAnalytics(d){
  var s  = d.stats || {};
  var ze = s.zone_events || {};
  var wrap = document.getElementById('zoneWrap'); if(!wrap) return;
  var vals = Object.values(ze);
  var max  = vals.length ? Math.max.apply(null, vals) : 1;
  wrap.innerHTML = Object.keys(ZONE_COLORS).map(function(k){
    var col = ZONE_COLORS[k];
    var cnt = ze[k] || 0;
    return '<div class="zone-row">'+
      '<div class="zone-dot" style="background:'+col+'"></div>'+
      '<div class="zone-name">Zone '+k+'</div>'+
      '<div class="zone-count">'+cnt+'</div></div>'+
      '<div class="zone-bar-wrap"><div class="zone-bar" style="width:'+(cnt/max*100)+'%;background:'+col+'"></div></div>';
  }).join('');
  setTxt('sessUptime', s.session_uptime || '00:00:00');
  setTxt('critCount',  s.critical_count || 0);
  setTxt('highCount',  s.high_count     || 0);
}

/* ALERT LOG */
function prependAlert(a){
  var list = document.getElementById('alertsList'); if(!list) return;
  var ph   = list.querySelector('.no-alerts'); if(ph) ph.remove();
  var div  = document.createElement('div');
  div.className = 'ali';
  div.style.borderColor = (a.color||'#333') + '44';
  div.innerHTML =
    '<div class="ali-icon" style="background:'+a.color+'22;border:1px solid '+a.color+'44">'+a.icon+'</div>'+
    '<div>'+
      '<div class="ali-type" style="color:'+a.color+'">'+((a.type||'').replace(/_/g,' '))+'</div>'+
      '<div class="ali-msg">'+(a.msg||a.message||'')+'</div>'+
      '<div class="ali-meta">'+(a.zone||'--')+' | '+(a.timestamp||'')+' | '+(a.action_taken||'')+' | '+(a.faces||'--')+'</div>'+
    '</div>'+
    '<div class="ali-right">'+
      '<div class="badge '+(a.severity||'LOW')+'">'+(a.severity||'--')+'</div>'+
      '<div style="font-family:JetBrains Mono,monospace;font-size:10px;color:var(--muted);margin-top:5px">'+(a.risk_score||0)+'%</div>'+
    '</div>';
  list.prepend(div);
  while(list.children.length > 30) list.lastChild.remove();
}

/* FLASH */
function flashCamera(){
  var el = document.getElementById('slideSection');
  if(!el) return;
  el.classList.add('flash-anim');
  setTimeout(function(){ el.classList.remove('flash-anim'); }, 1600);
}

/* VIDEO UPLOAD & ANALYSIS */
(function(){
  var videoFileInput = document.getElementById('videoFile');
  var uploadBox = document.getElementById('uploadBox');
  var videoInfo = document.getElementById('videoInfo');
  var videoFileName = document.getElementById('videoFileName');
  var videoFileSize = document.getElementById('videoFileSize');
  var analyzeBtn = document.getElementById('analyzeBtn');
  var videoProgress = document.getElementById('videoProgress');
  var videoResults = document.getElementById('videoResults');
  var currentFileId = null;

  if(videoFileInput){
    videoFileInput.addEventListener('change', function(e){
      var file = e.target.files[0];
      if(file){
        var sizeMB = (file.size / (1024 * 1024)).toFixed(2);
        videoFileName.textContent = file.name;
        videoFileSize.textContent = sizeMB + ' MB';
        videoInfo.style.display = 'block';
        analyzeBtn.disabled = false;
        analyzeBtn.style.background = 'linear-gradient(135deg,var(--c),#005fcc)';
        analyzeBtn.style.color = '#fff';
        analyzeBtn.style.cursor = 'pointer';
        analyzeBtn.style.boxShadow = 'var(--gc)';
        videoResults.style.display = 'none';
      }
    });

    uploadBox.addEventListener('click', function(){
      videoFileInput.click();
    });

    uploadBox.addEventListener('dragover', function(e){
      e.preventDefault();
      uploadBox.style.borderColor = 'var(--c)';
      uploadBox.style.background = 'rgba(0,229,255,.1)';
    });

    uploadBox.addEventListener('dragleave', function(e){
      e.preventDefault();
      uploadBox.style.borderColor = 'var(--border)';
      uploadBox.style.background = 'rgba(18,32,64,.5)';
    });

    uploadBox.addEventListener('drop', function(e){
      e.preventDefault();
      uploadBox.style.borderColor = 'var(--border)';
      uploadBox.style.background = 'rgba(18,32,64,.5)';
      var files = e.dataTransfer.files;
      if(files.length > 0){
        videoFileInput.files = files;
        videoFileInput.dispatchEvent(new Event('change'));
      }
    });
  }
})();

function analyzeVideo(){
  var fileInput = document.getElementById('videoFile');
  if(!fileInput || !fileInput.files[0]) return;

  var formData = new FormData();
  formData.append('video', fileInput.files[0]);

  var analyzeBtn = document.getElementById('analyzeBtn');
  var videoProgress = document.getElementById('videoProgress');
  var videoResults = document.getElementById('videoResults');

  analyzeBtn.disabled = true;
  analyzeBtn.textContent = 'UPLOADING...';
  videoProgress.style.display = 'block';
  videoResults.style.display = 'none';

  fetch('/api/upload-video', {
    method: 'POST',
    body: formData
  })
  .then(function(response){ return response.json(); })
  .then(function(data){
    if(data.success){
      currentFileId = data.file_id;
      analyzeBtn.textContent = 'ANALYZING...';
    } else {
      alert('Upload failed: ' + (data.error || 'Unknown error'));
      analyzeBtn.disabled = false;
      analyzeBtn.textContent = 'ANALYZE VIDEO';
      videoProgress.style.display = 'none';
    }
  })
  .catch(function(error){
    alert('Error: ' + error.message);
    analyzeBtn.disabled = false;
    analyzeBtn.textContent = 'ANALYZE VIDEO';
    videoProgress.style.display = 'none';
  });
}

socket.on('video_progress', function(data){
  if(data.file_id === currentFileId){
    var progressBar = document.getElementById('progressBar');
    var progressText = document.getElementById('progressText');
    var progressFrame = document.getElementById('progressFrame');
    var progressTotal = document.getElementById('progressTotal');
    var progressRisk = document.getElementById('progressRisk');

    if(progressBar){
      progressBar.style.width = data.progress + '%';
      progressText.textContent = data.progress + '%';
    }
    if(progressFrame) progressFrame.textContent = data.frame || 0;
    if(progressTotal) progressTotal.textContent = data.total_frames || 0;
    if(progressRisk){
      progressRisk.textContent = (data.current_risk || 0).toFixed(1) + '%';
      var risk = data.current_risk || 0;
      progressRisk.style.color = risk>75 ? 'var(--r)' : risk>45 ? 'var(--o)' : risk>20 ? 'var(--y)' : 'var(--c)';
    }
  }
});

socket.on('video_complete', function(data){
  if(data.file_id === currentFileId){
    var analyzeBtn = document.getElementById('analyzeBtn');
    var videoResults = document.getElementById('videoResults');
    var results = data.results || {};
    var summary = results.summary || {};

    analyzeBtn.disabled = false;
    analyzeBtn.textContent = 'ANALYZE VIDEO';
    analyzeBtn.style.background = 'linear-gradient(135deg,var(--c),#005fcc)';

    // Display results
    if(videoResults){
      var resultFrames = document.getElementById('resultFrames');
      var resultDuration = document.getElementById('resultDuration');
      var resultMaxRisk = document.getElementById('resultMaxRisk');
      var resultAvgRisk = document.getElementById('resultAvgRisk');
      var resultDetections = document.getElementById('resultDetections');
      var resultAlerts = document.getElementById('resultAlerts');

      if(resultFrames) resultFrames.textContent = results.total_frames || 0;
      if(resultDuration) resultDuration.textContent = (results.duration || 0).toFixed(1) + 's';
      if(resultMaxRisk){
        resultMaxRisk.textContent = (summary.max_risk || 0).toFixed(1) + '%';
        var maxRisk = summary.max_risk || 0;
        resultMaxRisk.style.color = maxRisk>75 ? 'var(--r)' : maxRisk>45 ? 'var(--o)' : maxRisk>20 ? 'var(--y)' : 'var(--c)';
      }
      if(resultAvgRisk){
        resultAvgRisk.textContent = (summary.avg_risk || 0).toFixed(1) + '%';
        var avgRisk = summary.avg_risk || 0;
        resultAvgRisk.style.color = avgRisk>75 ? 'var(--r)' : avgRisk>45 ? 'var(--o)' : avgRisk>20 ? 'var(--y)' : 'var(--c)';
      }
      if(resultDetections) resultDetections.textContent = summary.total_detections || 0;
      if(resultAlerts) resultAlerts.textContent = (summary.alerts || []).length;

      videoResults.style.display = 'block';

      // Add alerts to main alert log
      if(summary.alerts && summary.alerts.length > 0){
        summary.alerts.forEach(function(alert){
          var alertObj = {
            id: alert.frame,
            timestamp: new Date(alert.timestamp * 1000).toLocaleTimeString('en-GB'),
            type: alert.type,
            icon: alert.icon,
            color: alert.color,
            msg: alert.msg + ' (Frame ' + alert.frame + ')',
            severity: alert.severity,
            risk_score: alert.risk_score,
            zone: 'Video Analysis',
            action_taken: 'Video Alert',
            detections: 0,
            faces: '--'
          };
          prependAlert(alertObj);
        });
      }
    }
  }
});

socket.on('video_error', function(data){
  if(data.file_id === currentFileId){
    alert('Video processing error: ' + (data.error || 'Unknown error'));
    var analyzeBtn = document.getElementById('analyzeBtn');
    analyzeBtn.disabled = false;
    analyzeBtn.textContent = 'ANALYZE VIDEO';
    document.getElementById('videoProgress').style.display = 'none';
  }
});

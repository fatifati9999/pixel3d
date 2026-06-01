# -*- coding: utf-8 -*-
from flask import Flask, render_template_string, Response
import os

app = Flask(__name__)

INDEX_HTML = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8" />
  <meta http-equiv="Content-Type" content="text/html; charset=utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>بيكسل → ثلاثي الأبعاد</title>
  <link rel="stylesheet" href="/static/css/style.css"/>
  <style>
    .export-controls { display:inline-flex; align-items:center; gap:12px; font-size:0.95rem; margin-right:6px; flex-wrap:wrap; }
    .export-controls label { display:inline-flex; align-items:center; gap:6px; cursor:pointer; user-select:none; }
    .tol-wrap { display:inline-flex; align-items:center; gap:6px; }
    .tol-value { min-width:36px; text-align:center; display:inline-block; font-weight:600; }
    .tools { display:flex; gap:12px; flex-wrap:wrap; align-items:center; margin-bottom:8px; }
    .tools .group { display:inline-flex; gap:8px; align-items:center; }
    .canvas-wrap { display:flex; justify-content:center; align-items:center; padding:8px; background:var(--panel,#fff); border:1px dashed var(--border,#ddd); border-radius:10px; }
    #pix { image-rendering:pixelated; touch-action:none; border-radius:8px; background:var(--bg,#0a0f14); max-width:100%; height:auto; display:block; }
    .pixelate-ui { display:flex; gap:10px; align-items:center; flex-wrap:wrap; }
    .pixelate-ui label { display:inline-flex; align-items:center; gap:6px; }
    .subtools { margin-top:8px; display:flex; gap:8px; align-items:center; flex-wrap:wrap; }
    @media (max-width:720px) { .tools { flex-direction:column; align-items:stretch; } .pixelate-ui { flex-direction:column; align-items:stretch; } }
    .model-scale-wrap { display:flex; flex-direction:column; align-items:flex-end; gap:6px; }
    .model-scale-row { display:flex; gap:8px; align-items:center; direction:ltr; }
    .model-scale-row input[type="number"] { width:72px; }
    .model-scale-actions { display:flex; gap:8px; margin-top:6px; }

    .bg-tools { margin-top:12px; padding:10px; border:1px dashed var(--border,#ddd); border-radius:10px; background:var(--panel,#fff); }
    .bg-tools h3 { margin:0 0 8px 0; font-size:15px; }
    .bg-row { display:flex; flex-wrap:wrap; gap:8px; align-items:center; }
    .bg-row label { display:inline-flex; align-items:center; gap:6px; }

    .heightmap-wrap, .sculpt-wrap, .shapes-wrap, .symmetry-wrap { display:inline-flex; align-items:center; gap:10px; flex-wrap:wrap; padding:8px 10px; border:1px dashed var(--border,#ddd); border-radius:8px; background:rgba(255,255,255,0.02); }
    .heightmap-wrap label, .sculpt-wrap label, .shapes-wrap label, .symmetry-wrap label { display:inline-flex; align-items:center; gap:6px; }
    .heightmap-wrap input[type="range"], .sculpt-wrap input[type="range"], .shapes-wrap input[type="range"], .symmetry-wrap input[type="range"] { width:110px; }
    .heightmap-val, .sculpt-val, .shapes-val, .symmetry-val { min-width:24px; text-align:center; font-weight:600; }
    .heightmap-icon, .sculpt-icon, .shapes-icon, .symmetry-icon { font-size:1.1rem; }

    .shape-palette { display:flex; gap:4px; flex-wrap:wrap; }
    .shape-btn {
      width:36px; height:36px; display:inline-flex; align-items:center; justify-content:center;
      border:1px solid var(--border,#ddd); border-radius:6px; background:transparent;
      cursor:pointer; font-size:18px; transition:all .2s; color:var(--text,#fff);
    }
    .shape-btn:hover { background:rgba(255,255,255,0.1); }
    .shape-btn.active { background:var(--accent,#3b82f6); color:#fff; border-color:var(--accent,#3b82f6); box-shadow:0 0 0 2px rgba(59,130,246,0.3); }
  </style>
</head>
<body>

<header class="bar">
  <h1>بيكسل → ثلاثي الأبعاد</h1>
  <div class="spacer"></div>
  <button id="themeToggle" class="btn ghost">ثيم</button>
</header>

<main class="layout">
  <section class="panel">
    <h2>لوحة البكسل</h2>

    <div class="tools" aria-label="أدوات">
      <div class="group">
        <label style="font-weight:600; margin-right:6px;">الوضع:</label>
        <select id="drawMode" aria-label="وضع">
          <option value="pixel" selected>شبكة</option>
          <option value="free">حر</option>
          <option value="text">نص</option>
          <option value="shapes">أشكال</option>
          <option value="symmetry">تماثل</option>
        </select>
      </div>

      <div class="group">
        <label>أداة:
          <select id="tool" aria-label="أداة">
            <option value="pencil">قلم</option>
            <option value="eraser">ممحاة</option>
            <option value="fill">تعبئة</option>
          </select>
        </label>
      </div>

      <div class="group">
        <label>حجم القلم:
          <input id="brush" type="number" min="1" max="48" value="1" style="width:72px" />
        </label>
      </div>

      <div class="group">
        <label style="display:inline-flex; align-items:center; gap:6px;">
          <span>حجم الشبكة:</span>
          <input id="gridSlider" type="range" min="8" max="128" step="2" value="32">
          <span id="gridLabel">32×32</span>
        </label>
      </div>
      <div class="group">
        <label>اللون:
          <input id="color" type="color" value="#ff0055" />
        </label>
      </div>

      <div class="group">
        <button id="clear" class="btn">مسح</button>
        <button id="exportPNG" class="btn">تصدير PNG</button>
      </div>
      <div class="group">
        <label style="display:inline-flex; align-items:center; gap:6px;">
          <input id="showGrid" type="checkbox" checked />
          <span>شبكة</span>
        </label>
      </div>

      <div class="group">
        <label>تكبير</label>
        <input id="zoom" type="range" min="0.5" max="4" step="0.25" value="1" />
        <span id="zoomVal" style="min-width:48px;text-align:center;font-weight:600">100%</span>
      </div>
    </div>

    <div class="pixelate-ui" aria-label="تحويل" style="margin-top:10px;">
      <input id="file" type="file" accept="image/*" style="display:none" />
      <button id="pixelateBtn" type="button" class="btn">صورة → بكسل</button>
      <button id="plainImageBtn" type="button" class="btn">صورة عادية</button>
      <label style="display:inline-flex; align-items:center; gap:6px;">
        <input id="mapToGrid" type="checkbox" />
        <span>خرّط للشبكة</span>
      </label>
    </div>

    <div class="bg-tools" id="shapesTools" aria-label="أشكال" style="display:none;">
      <h3>رسم الأشكال الهندسية</h3>
      <div class="bg-row">
        <label style="font-weight:600;">اختر شكلاً:</label>
        <div class="shape-palette" id="shapePalette">
          <button class="shape-btn active" data-shape="circle" title="دائرة">⭕</button>
          <button class="shape-btn" data-shape="square" title="مربع">⬜</button>
          <button class="shape-btn" data-shape="triangle" title="مثلث">🔺</button>
          <button class="shape-btn" data-shape="star" title="نجمة">⭐</button>
          <button class="shape-btn" data-shape="heart" title="قلب">❤️</button>
          <button class="shape-btn" data-shape="hexagon" title="سداسي">⬡</button>
          <button class="shape-btn" data-shape="diamond" title="معين">🔷</button>
          <button class="shape-btn" data-shape="cross" title="صليب">➕</button>
          <button class="shape-btn" data-shape="arrow" title="سهم">➡️</button>
        </div>
      </div>
      <div class="bg-row" style="margin-top:8px;">
        <label>الحجم:
          <input id="shapeSize" type="range" min="20" max="300" step="5" value="80" />
          <span id="shapeSizeVal" class="shapes-val">80</span>px
        </label>
        <label>التدوير:
          <input id="shapeRotation" type="range" min="0" max="360" step="5" value="0" />
          <span id="shapeRotationVal" class="shapes-val">0</span>°
        </label>
        <label>
          <input id="shapeFilled" type="checkbox" checked />
          <span>مملوء</span>
        </label>
        <label>سُمك الحدود:
          <input id="shapeStrokeWidth" type="number" min="0" max="20" value="0" style="width:64px;" />
        </label>
        <label>نوع التحويل 3D:
          <select id="shape3DType" style="width:120px;">
            <option value="extrude" selected>بثق (Extrude)</option>
            <option value="sphere">كرة (Sphere)</option>
            <option value="cylinder">أسطوانة</option>
            <option value="cone">مخروط</option>
            <option value="box">مكعب</option>
          </select>
        </label>
        <label>عمق البثق:
          <input id="shapeDepth" type="number" min="0.1" max="50" step="0.5" value="5" style="width:64px;" />
        </label>
        <label>
          <input id="shapeBevel" type="checkbox" />
          <span>حواف مشطوفة</span>
        </label>
        <label>
          <input id="shapeSnapGrid" type="checkbox" />
          <span>جذب للشبكة</span>
        </label>
      </div>
      <div class="subtools">
        <button id="clearAllShapes" class="btn ghost">حذف كل الأشكال</button>
      </div>
    </div>

    <div class="bg-tools" id="symmetryTools" aria-label="تماثل" style="display:none;">
      <h3>وضع التماثل</h3>
      <div class="bg-row">
        <label>عدد المحاور:
          <select id="symmetryAxes">
            <option value="2">2 محاور (مرآة)</option>
            <option value="4">4 محاور (صلب)</option>
            <option value="6" selected>6 محاور (سداسي)</option>
            <option value="8">8 محاور (ثماني)</option>
            <option value="12">12 محور (نجمة)</option>
            <option value="16">16 محور (ماندالا)</option>
          </select>
        </label>
        <label>نوع التماثل:
          <select id="symmetryType">
            <option value="radial" selected>دائري</option>
            <option value="mirror">مرآتي</option>
            <option value="spiral">لولبي</option>
          </select>
        </label>
        <label>
          <input id="symmetryColorRotation" type="checkbox" />
          <span>تدوير الألوان</span>
        </label>
        <label>
          <input id="symmetryShowGuides" type="checkbox" checked />
          <span>إظهار خطوط الإرشاد</span>
        </label>
      </div>
    </div>

    <div class="bg-tools" id="textTools" aria-label="نص" style="display:none;">
      <h3>رسم النص</h3>
      <div class="bg-row">
        <label>النص:
          <input id="textInput" type="text" value="مرحبا" style="min-width:220px;" />
        </label>
        <label>الخط:
          <select id="textFont">
            <option value="Cairo, sans-serif" selected>Cairo</option>
            <option value="Amiri, serif">Amiri</option>
            <option value="Tahoma, sans-serif">Tahoma</option>
            <option value="Arial, sans-serif">Arial</option>
            <option value="'Times New Roman', serif">Times</option>
            <option value="monospace">Monospace</option>
          </select>
        </label>
        <label>الحجم(px):
          <input id="textSize" type="number" min="8" max="512" value="128" style="width:88px"/>
        </label>
        <label><input id="textBold" type="checkbox" /> عريض</label>
        <label><input id="textItalic" type="checkbox" /> مائل</label>
        <label>محاذاة:
          <select id="textAlign">
            <option value="center" selected>وسط</option>
            <option value="right">يمين</option>
            <option value="left">يسار</option>
          </select>
        </label>
        <label>لون التعبئة:
          <input id="textFillColor" type="color" value="#ffffff"/>
        </label>
        <label>حد (px):
          <input id="textStrokeWidth" type="number" min="0" max="20" value="0" style="width:72px"/>
        </label>
        <label>لون الحد:
          <input id="textStrokeColor" type="color" value="#000000"/>
        </label>
        <label><input id="textShadow" type="checkbox"/> ظل</label>
        <label>تمويه:
          <input id="textShadowBlur" type="number" min="0" max="50" value="0" style="width:64px"/>
        </label>
        <label>إزاحة X:
          <input id="textShadowX" type="number" min="-50" max="50" value="0" style="width:64px"/>
        </label>
        <label>إزاحة Y:
          <input id="textShadowY" type="number" min="-50" max="50" value="0" style="width:64px"/>
        </label>
        <label>لون الظل:
          <input id="textShadowColor" type="color" value="#000000"/>
        </label>
        <label><input id="textAs3DMesh" type="checkbox" /> نص مجسّم 3D</label>
      </div>
      <div class="subtools">
        <button id="applyText" class="btn primary">تطبيق النص</button>
        <button id="clearTextPreview" class="btn">مسح النص المؤقت</button>
        <button id="clearAllTexts" class="btn ghost">حذف كل النصوص</button>
      </div>
    </div>

    <div class="bg-tools" aria-label="إزالة الخلفية">
      <h3>إزالة الخلفية</h3>
      <div class="bg-row">
        <label>الطريقة:
          <select id="bgMethod">
            <option value="tolerance" selected>تسامح</option>
            <option value="magic">عصا</option>
            <option value="kmeans">K-Means</option>
            <option value="deeplab">DeepLab</option>
          </select>
        </label>
        <label>التسامح:
          <input id="bgTol2" type="range" min="0" max="200" value="40" />
          <span id="bgTol2Val">40</span>
        </label>
        <label>
          <input id="keepLargest" type="checkbox" checked />
          أكبر عنصر
        </label>
        <button id="applyRemoveBg" class="btn">تطبيق</button>
        <button id="restoreOriginal" class="btn ghost">استرجاع</button>
      </div>
    </div>

    <div class="canvas-wrap" style="margin-top:12px;">
      <canvas id="pix" width="512" height="512" aria-label="لوحة"></canvas>
    </div>
  </section>

  <section class="panel">
    <h2>معاينة ثلاثية الأبعاد وتصدير</h2>

    <div class="actions" style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
      <button id="build3d" class="btn primary">تحويل إلى 3D</button>
      <button id="exportGLB" class="btn" disabled>تحميل GLB</button>
      <button id="exportSTLBtn" class="btn" disabled style="display:inline-block">تحميل STL</button>
      <div class="export-controls">
        <label for="exportBinary">
          <input id="exportBinary" type="checkbox" checked />
          .glb
        </label>
        <label for="perColorMaterial">
          <input id="perColorMaterial" type="checkbox" checked />
          مادة لكل لون
        </label>
        <label for="removeBg">
          <input id="removeBg" type="checkbox" />
          إزالة الخلفية
        </label>
        <label for="embedTexture">
          <input id="embedTexture" type="checkbox" checked />
          تضمين خامة
        </label>
        <label for="topOnly">
          <input id="topOnly" type="checkbox" />
          وجه علوي فقط
        </label>
        <label for="mergeGeometry">
          <input id="mergeGeometry" type="checkbox" checked />
          دمج هندسة
        </label>
        <label for="exportSTL">
          <input id="exportSTL" type="checkbox" checked /> STL
        </label>
        <label for="stlFormat">
          <select id="stlFormat" aria-label="STL">
            <option value="binary" selected>ثنائي</option>
            <option value="ascii">ASCII</option>
          </select>
        </label>
        <label style="display:inline-flex; flex-direction:column; align-items:flex-end; gap:6px;">
          <span style="font-weight:600; font-size:0.92rem;">مقياس التصدير</span>
          <div style="display:flex; gap:8px; align-items:center;">
            <input id="exportScaleFactor" type="number" step="0.01" min="0.01" value="1.00" style="width:84px" />
            <select id="exportScaleUnit">
              <option value="mm" selected>مم</option>
              <option value="cm">سم</option>
              <option value="m">متر</option>
            </select>
          </div>
        </label>
        <label style="display:inline-flex; align-items:center; gap:8px;">
          <input id="flipYZ" type="checkbox" />
          <span>قلب المحاور</span>
        </label>
        <div class="model-scale-wrap">
          <span style="font-weight:600; font-size:0.92rem;">مقياس المجسم</span>
          <div class="model-scale-row" role="group" aria-label="XYZ">
            <label style="display:inline-flex; flex-direction:column; align-items:center;">
              <small>X</small>
              <input id="modelScaleX" type="number" step="0.01" min="0.01" value="1.00" />
            </label>
            <label style="display:inline-flex; flex-direction:column; align-items:center;">
              <small>Y</small>
              <input id="modelScaleY" type="number" step="0.01" min="0.01" value="1.00" />
            </label>
            <label style="display:inline-flex; flex-direction:column; align-items:center;">
              <small>Z</small>
              <input id="modelScaleZ" type="number" step="0.01" min="0.01" value="1.00" />
            </label>
            <label style="display:inline-flex; align-items:center; gap:6px; margin-left:6px;">
              <input id="lockUniformScale" type="checkbox" checked />
              <span>متساوي</span>
            </label>
          </div>
          <div class="model-scale-actions">
            <button id="applyModelScale" class="btn">تطبيق</button>
            <button id="resetModelScale" class="btn ghost">إعادة</button>
          </div>
        </div>
        <div class="tol-wrap">
          <label for="bgTolerance">تحمّل الخلفية</label>
          <input id="bgTolerance" type="range" min="0" max="200" value="40" />
          <span id="bgTolVal" class="tol-value">40</span>
        </div>

        <div class="heightmap-wrap" aria-label="خريطة ارتفاعية">
          <label style="font-weight:600;">
            <input id="heightMapEnabled" type="checkbox" />
            <span>خريطة ارتفاعية</span>
          </label>
          <label>
            <span>الارتفاع:</span>
            <input id="heightMapScale" type="range" min="0" max="10" step="0.1" value="3" />
            <span id="heightMapScaleVal" class="heightmap-val">3</span>
          </label>
          <label>
            <input id="heightMapInvert" type="checkbox" />
            <span>عكس</span>
          </label>
          <label>
            <input id="heightMapOnly" type="checkbox" />
            <span>ارتفاع فقط (أبيض)</span>
          </label>
        </div>

        <div class="sculpt-wrap" aria-label="نحت فضائي">
          <label style="font-weight:600;">
            <input id="spaceSculptEnabled" type="checkbox" />
            <span>نحت فضائي</span>
          </label>
          <label>
            <span>القطر:</span>
            <input id="sculptRadius" type="range" min="0.1" max="5" step="0.1" value="0.5" />
            <span id="sculptRadiusVal" class="sculpt-val">0.5</span>
          </label>
          <label>
            <span>ارتفاع Z:</span>
            <input id="sculptZOffset" type="range" min="-10" max="10" step="0.5" value="0" />
            <span id="sculptZOffsetVal" class="sculpt-val">0</span>
          </label>
          <label>
            <span>تصعيد تلقائي:</span>
            <input id="sculptAutoZ" type="number" min="0" max="5" step="0.1" value="0.5" style="width:60px;" />
          </label>
          <label>
            <input id="sculptRainbow" type="checkbox" />
            <span>ألوان قوس قزح</span>
          </label>
          <label>
            <input id="sculptGlow" type="checkbox" />
            <span>توهج</span>
          </label>
        </div>

      </div>
    </div>

    <div class="progress" id="progress" style="display:none; margin-top:8px;">
      <div class="bar" id="bar" style="height:8px; background:#4caf50; width:0%"></div>
      <div class="label" id="progressLabel">0%</div>
    </div>

    <div class="three-wrap" style="margin-top:12px;">
      <div id="spinner" class="spinner hidden"></div>
      <div id="three" role="application" aria-label="معاينة"></div>
    </div>

    <div class="subtools" style="margin-top:8px;">
      <button id="autoRotate" class="btn">⟳ تدوير</button>
      <button id="resetCam" class="btn">↺ الكاميرا</button>
      <label>مقياس :
        <input id="scale" type="range" min="0.5" max="3" step="0.1" value="1">
      </label>
    </div>
  </section>
</main>
<footer class="foot" style="margin-top:12px;"></footer>

<script defer src="/static/js/app.js"></script>
<script>
  function trapFocus(container) {
    if (!container) return () => {};
    const focusable = 'a,button,input,select,textarea,[tabindex]:not([tabindex="-1"])';
    const nodes = Array.from(container.querySelectorAll(focusable)).filter(n => !n.hasAttribute('disabled') && n.offsetParent !== null);
    if (!nodes.length) return () => {};
    const first = nodes[0];
    const last = nodes[nodes.length - 1];
    function keyHandler(e) {
      if (e.key !== 'Tab') return;
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
    container.addEventListener('keydown', keyHandler);
    return () => container.removeEventListener('keydown', keyHandler);
  }

  (function(){
    const slider = document.getElementById('bgTolerance');
    const val = document.getElementById('bgTolVal');
    if (!slider || !val) return;
    const update = () => { val.textContent = slider.value; };
    slider.addEventListener('input', update);
    update();
  })();

  (function(){
    const slider = document.getElementById('heightMapScale');
    const val = document.getElementById('heightMapScaleVal');
    if (!slider || !val) return;
    const update = () => { val.textContent = slider.value; };
    slider.addEventListener('input', update);
    update();
  })();

  (function(){
    const rSlider = document.getElementById('sculptRadius');
    const rVal = document.getElementById('sculptRadiusVal');
    if (rSlider && rVal){
      const upd = () => { rVal.textContent = rSlider.value; };
      rSlider.addEventListener('input', upd);
      upd();
    }
    const zSlider = document.getElementById('sculptZOffset');
    const zVal = document.getElementById('sculptZOffsetVal');
    if (zSlider && zVal){
      const upd = () => { zVal.textContent = zSlider.value; };
      zSlider.addEventListener('input', upd);
      upd();
    }
  })();

  (function(){
    const sizeSlider = document.getElementById('shapeSize');
    const sizeVal = document.getElementById('shapeSizeVal');
    if (sizeSlider && sizeVal){
      const upd = () => { sizeVal.textContent = sizeSlider.value; };
      sizeSlider.addEventListener('input', upd);
      upd();
    }
    const rotSlider = document.getElementById('shapeRotation');
    const rotVal = document.getElementById('shapeRotationVal');
    if (rotSlider && rotVal){
      const upd = () => { rotVal.textContent = rotSlider.value; };
      rotSlider.addEventListener('input', upd);
      upd();
    }
    const palette = document.getElementById('shapePalette');
    if (palette){
      palette.addEventListener('click', (e) => {
        const btn = e.target.closest('.shape-btn');
        if (!btn) return;
        palette.querySelectorAll('.shape-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        if (typeof window.onShapeTypeChange === 'function') {
          window.onShapeTypeChange(btn.dataset.shape);
        }
      });
    }
  })();

  (function(){
    const slider = document.getElementById("gridSlider");
    const label = document.getElementById("gridLabel");
    if (!slider || !label) return;
    const update = () => {
      label.textContent = slider.value + "×" + slider.value;
      if (window.updateGrid) { window.updateGrid(parseInt(slider.value)); }
    };
    slider.addEventListener("input", update);
    update();
  })();
  (function(){
    const btn = document.getElementById('pixelateBtn');
    const file = document.getElementById('file');
    if (!btn || !file) return;
    btn.addEventListener('click', () => { file._invokeType = { type: 'pixel' }; file.click(); });
    const plainBtn = document.getElementById('plainImageBtn');
    if (plainBtn) { plainBtn.addEventListener('click', () => { file._invokeType = { type: 'plain' }; file.click(); }); }
  })();

  (function(){
    const file = document.getElementById('file');
    if (!file) return;
    file.addEventListener('change', (e) => {
      const f = e.target.files?.[0];
      if (!f) return;
      const maxMB = 40;
      if (f.size > maxMB * 1024 * 1024) { alert('الملف أكبر من '+maxMB+'MB'); file.value = ''; return; }
      if (!f.type.startsWith('image/')) { alert('الملف ليس صورة'); file.value = ''; return; }
    });
  })();

  (function(){
    const dm = document.getElementById('drawMode');
    if (!dm) return;
    function syncModeTools(){
      const t = document.getElementById('textTools');
      const s = document.getElementById('shapesTools');
      const sym = document.getElementById('symmetryTools');
      if (t) t.style.display = (dm.value === 'text') ? 'block' : 'none';
      if (s) s.style.display = (dm.value === 'shapes') ? 'block' : 'none';
      if (sym) sym.style.display = (dm.value === 'symmetry') ? 'block' : 'none';
    }
    dm.addEventListener('change', () => {
      const mode = dm.value;
      if (typeof window.onDrawModeChange === 'function') window.onDrawModeChange(mode);
      const sg = document.getElementById('showGrid');
      if ((mode === 'free' || mode === 'text' || mode === 'shapes' || mode === 'symmetry') && sg) sg.checked = false;
      syncModeTools();
    });
    syncModeTools();
  })();

  (function(){
    const sg = document.getElementById('showGrid');
    if (!sg) return;
    sg.addEventListener('change', () => { if (typeof window.onGridToggle === 'function') window.onGridToggle(sg.checked); });
  })();

  (function(){
    const glbBtn = document.getElementById('exportGLB');
    const stlBtn = document.getElementById('exportSTLBtn');
    const stlChk = document.getElementById('exportSTL');
    if (!glbBtn || !stlBtn || !stlChk) return;
    const sync = () => { const glbReady = !glbBtn.disabled; stlBtn.disabled = !(glbReady && stlChk.checked); };
    stlChk.addEventListener('change', sync);
    const mo = new MutationObserver(muts => { for (const m of muts) { if (m.type === 'attributes' && m.attributeName === 'disabled') { sync(); break; } } });
    mo.observe(glbBtn, { attributes: true });
    sync();
    stlBtn.addEventListener('click', () => {
      const evt = new CustomEvent('exportSTLRequested', {
        detail: {
          format: document.getElementById('stlFormat')?.value || 'binary',
          scaleFactor: parseFloat(document.getElementById('exportScaleFactor')?.value || '1'),
          unit: document.getElementById('exportScaleUnit')?.value || 'mm',
          flipYZ: document.getElementById('flipYZ')?.checked ?? false
        }
      });
      document.dispatchEvent(evt);
    });
  })();

  (function(){
    document.addEventListener('exportPNGRequested', (ev) => {
      const btn = document.getElementById('exportPNG');
      if (btn) btn.click();
    });
    const pngBtn = document.getElementById('exportPNG');
    if (pngBtn) {
      pngBtn.addEventListener('click', () => {
        document.dispatchEvent(new CustomEvent('exportPNGClicked', { detail: { mode: (document.getElementById('drawMode')?.value || 'pixel') } }));
      });
    }
  })();

  (function(){
    const canvas = document.getElementById('pix');
    const ctx = canvas.getContext('2d');
    let currentGridSize = 32;
    window.updateGrid = function(newSize) {
      if (!canvas || !ctx) return;
      const savedImage = ctx.getImageData(0, 0, canvas.width, canvas.height);
      const oldSize = currentGridSize;
      currentGridSize = newSize;
      const displaySize = 512;
      canvas.width = displaySize;
      canvas.height = displaySize;
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      if (savedImage) {
        const tempCanvas = document.createElement('canvas');
        tempCanvas.width = displaySize;
        tempCanvas.height = displaySize;
        const tempCtx = tempCanvas.getContext('2d');
        tempCtx.putImageData(savedImage, 0, 0);
        ctx.imageSmoothingEnabled = false;
        ctx.drawImage(tempCanvas, 0, 0, displaySize, displaySize, 0, 0, displaySize, displaySize);
      }
      if (document.getElementById('showGrid')?.checked) {
        ctx.strokeStyle = '#ffffff30';
        ctx.lineWidth = 1;
        const cellSize = displaySize / newSize;
        for (let i = 0; i <= newSize; i++) {
          const pos = i * cellSize;
          ctx.beginPath(); ctx.moveTo(pos, 0); ctx.lineTo(pos, displaySize); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(0, pos); ctx.lineTo(displaySize, pos); ctx.stroke();
        }
      }
    };
    window.addEventListener('DOMContentLoaded', () => {
      const slider = document.getElementById("gridSlider");
      if (slider) { currentGridSize = parseInt(slider.value); }
    });
    const zoomSlider = document.getElementById('zoom');
    const zoomVal = document.getElementById('zoomVal');
    if (zoomSlider && zoomVal) {
      zoomSlider.addEventListener('input', () => {
        const val = parseFloat(zoomSlider.value);
        zoomVal.textContent = Math.round(val * 100) + '%';
        const canvasWrap = document.querySelector('.canvas-wrap');
        if (canvasWrap) { canvasWrap.style.transform = `scale(${val})`; canvasWrap.style.transformOrigin = 'center'; }
      });
    }
  })();

  (function(){
    const btn = document.getElementById('clearAllShapes');
    if (btn) btn.addEventListener('click', () => {
      if (typeof window.clearAllShapes === 'function') window.clearAllShapes();
    });
  })();
</script>

<noscript>
  <div style="padding:12px; background:#ffefef; color:#7a1a1a; border-radius:6px; margin:12px;">
    يلزم تفعيل جافاسكربت.
  </div>
</noscript>
</body>
</html>
"""

STYLE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&family=Amiri:wght@400;700&display=swap');

:root{
  --bg:#0b1016; --panel:#121a22; --text:#e8eef6; --muted:#94a3b8; --accent:#3b82f6;
  --ok:#16a34a; --warn:#f59e0b; --border:rgba(255,255,255,0.08)
}
*{box-sizing:border-box}
html, body { height:100%; }
body{
  margin:0; background:var(--bg); color:var(--text);
  font:15px/1.5 "Cairo","Amiri","Noto Naskh Arabic","Tahoma",Arial,ui-sans-serif,system-ui;
  transition:background .3s,color .3s;
  direction: rtl;
}
input,select,button,textarea{ font-family:inherit; }
input[type="text"]{ direction: rtl; }
.bar{
  display:flex; gap:16px; align-items:center; padding:12px 16px;
  border-bottom:1px solid var(--border); background:var(--panel);
  position:sticky; top:0; z-index:2
}
.bar h1{font-size:18px;margin:0}
.spacer{flex:1}
.layout{display:grid;grid-template-columns:1fr 1fr;gap:16px;padding:16px}
@media (max-width:900px){.layout{grid-template-columns:1fr}}
.panel{
  background:var(--panel); border:1px solid var(--border); border-radius:12px;
  padding:12px; box-shadow:0 8px 24px rgba(0,0,0,.25)
}
.panel h2{margin:4px 0 12px; font-size:16px}
.actions,.subtools,.tools{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-bottom:10px}
label{color:var(--muted)}
button,input,select{
  font:inherit; border:1px solid var(--border); border-radius:8px;
  background:var(--panel); color:var(--text); padding:6px 8px; transition:background .3s,color .3s
}
input[type=file]{padding:5px;background:transparent;border:none}
.btn{cursor:pointer}
.btn.primary{background:var(--accent);border-color:transparent;color:#fff}
.btn.ghost{background:transparent}
.btn:disabled{opacity:.5;cursor:not-allowed}
.canvas-wrap{
  display:flex;justify-content:center;align-items:center;padding:8px;background:var(--panel);
  border:1px dashed var(--border);border-radius:10px
}
#pix{image-rendering:pixelated;touch-action:none;border-radius:8px;background:var(--bg)}
.three-wrap{
  position:relative;min-height:360px;background:var(--panel);border:1px dashed var(--border);
  border-radius:10px;display:flex;justify-content:center;align-items:center
}
#three canvas{border-radius:8px;display:block;max-width:100%}
.progress{
  position:relative;height:14px;background:rgba(255,255,255,.06);border-radius:999px;border:1px solid var(--border);
  overflow:hidden;margin:8px 0;display:none
}
.progress .bar{height:100%;width:0;background:linear-gradient(90deg,var(--accent),#22c55e)}
.progress .label{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;color:var(--text);font-size:12px;text-shadow:0 1px 2px rgba(0,0,0,.5)}
.spinner{width:40px;height:40px;border-radius:50%;border:4px solid rgba(255,255,255,.2);border-top-color:var(--text);animation:spin 1s linear infinite}
.hidden{display:none}
@keyframes spin{to{transform:rotate(360deg)}}
.foot{padding:12px 16px;color:var(--muted);border-top:1px solid var(--border);background:var(--panel)}
body.light{
  --bg:#f6f8fc; --panel:#ffffff; --text:#0b1220; --muted:#475569; --border:rgba(0,0,0,0.08)
}
"""

APP_JS = """
function loadScript(src){
  return new Promise((resolve, reject) => {
    if (document.querySelector('script[src="'+src+'"]')) return resolve();
    const s = document.createElement('script');
    s.src = src; s.async = true;
    s.onload = () => resolve();
    s.onerror = () => reject(new Error('Failed loading ' + src));
    document.head.appendChild(s);
  });
}
async function importModule(url) { return await import(url); }
function uiLog(msg) { console.log('[Pixel→3D] ' + msg); }

function rgbToHex(r,g,b){ return "#" + ((1<<24)+(r<<16)+(g<<8)+b).toString(16).slice(1); }
function hexToRgb(hex){ if(!hex) return null; const m=hex.replace('#',''); return {r:parseInt(m.slice(0,2),16),g:parseInt(m.slice(2,4),16),b:parseInt(m.slice(4,6),16)}; }
function colorDistanceSq(a,b){ const dr=a.r-b.r,dg=a.g-b.g,db=a.b-b.b; return dr*dr+dg*dg+db*db; }

function srgbToLinear(c){ c/=255; return (c<=0.04045)?(c/12.92):Math.pow((c+0.055)/1.055,2.4); }
function rgb2xyz(r,g,b){
  const R=srgbToLinear(r), G=srgbToLinear(g), B=srgbToLinear(b);
  return {
    x: R*0.4124564+G*0.3575761+B*0.1804375,
    y: R*0.2126729+G*0.7151522+B*0.0721750,
    z: R*0.0193339+G*0.1191920+B*0.9503041
  };
}
function xyz2lab(x,y,z){
  const Xr=0.95047, Yr=1.00000, Zr=1.08883;
  let fx = x/Xr, fy = y/Yr, fz = z/Zr;
  function f(t){ return t>0.008856 ? Math.cbrt(t) : (7.787*t + 16/116); }
  fx=f(fx); fy=f(fy); fz=f(fz);
  return { L: 116*fy-16, a: 500*(fx-fy), b: 200*(fy-fz) };
}
function rgb2lab(r,g,b){ const xyz=rgb2xyz(r,g,b); return xyz2lab(xyz.x,xyz.y,xyz.z); }
function deltaE76(lab1, lab2){ const dL=lab1.L-lab2.L, da=lab1.a-lab2.a, db=lab1.b-lab2.b; return Math.sqrt(dL*dL+da*da+db*db); }

function getBrightness(hexColor) {
  const rgb = hexToRgb(hexColor);
  if (!rgb) return 0;
  return (0.299 * rgb.r + 0.587 * rgb.g + 0.114 * rgb.b) / 255;
}

function getHeightMapOptions() {
  return {
    enabled: !!document.getElementById('heightMapEnabled')?.checked,
    scale: parseFloat(document.getElementById('heightMapScale')?.value || '3'),
    invert: !!document.getElementById('heightMapInvert')?.checked,
    onlyHeight: !!document.getElementById('heightMapOnly')?.checked
  };
}

function getSpaceSculptOptions() {
  return {
    enabled: !!document.getElementById('spaceSculptEnabled')?.checked,
    radius: Math.max(0.05, parseFloat(document.getElementById('sculptRadius')?.value || '0.5')),
    zOffset: parseFloat(document.getElementById('sculptZOffset')?.value || '0'),
    autoZ: Math.max(0, parseFloat(document.getElementById('sculptAutoZ')?.value || '0.5')),
    rainbow: !!document.getElementById('sculptRainbow')?.checked,
    glow: !!document.getElementById('sculptGlow')?.checked
  };
}

function hsvToHex(h, s, v) {
  h = h % 360; if (h < 0) h += 360;
  const c = v * s;
  const x = c * (1 - Math.abs(((h / 60) % 2) - 1));
  const m = v - c;
  let r = 0, g = 0, b = 0;
  if (h < 60) { r = c; g = x; b = 0; }
  else if (h < 120) { r = x; g = c; b = 0; }
  else if (h < 180) { r = 0; g = c; b = x; }
  else if (h < 240) { r = 0; g = x; b = c; }
  else if (h < 300) { r = x; g = 0; b = c; }
  else { r = c; g = 0; b = x; }
  const R = Math.round((r + m) * 255);
  const G = Math.round((g + m) * 255);
  const B = Math.round((b + m) * 255);
  return '#' + ((1 << 24) + (R << 16) + (G << 8) + B).toString(16).slice(1);
}

function getShapesOptions() {
  const activeBtn = document.querySelector('#shapePalette .shape-btn.active');
  return {
    shape: activeBtn ? activeBtn.dataset.shape : 'circle',
    size: parseFloat(document.getElementById('shapeSize')?.value || '80'),
    rotation: parseFloat(document.getElementById('shapeRotation')?.value || '0') * Math.PI / 180,
    filled: !!document.getElementById('shapeFilled')?.checked,
    strokeWidth: parseInt(document.getElementById('shapeStrokeWidth')?.value || '0', 10),
    type3D: document.getElementById('shape3DType')?.value || 'extrude',
    depth: Math.max(0.1, parseFloat(document.getElementById('shapeDepth')?.value || '5')),
    bevel: !!document.getElementById('shapeBevel')?.checked,
    snapGrid: !!document.getElementById('shapeSnapGrid')?.checked,
    color: document.getElementById('color')?.value || '#ff0055'
  };
}

function getSymmetryOptions() {
  return {
    axes: parseInt(document.getElementById('symmetryAxes')?.value || '6', 10),
    type: document.getElementById('symmetryType')?.value || 'radial',
    colorRotation: !!document.getElementById('symmetryColorRotation')?.checked,
    showGuides: !!document.getElementById('symmetryShowGuides')?.checked
  };
}

function createShapePath2D(shape, size) {
  const path = new Path2D();
  const r = size / 2;
  switch (shape) {
    case 'circle':
      path.arc(0, 0, r, 0, Math.PI * 2);
      break;
    case 'square':
      path.rect(-r, -r, size, size);
      break;
    case 'triangle': {
      const h = r * Math.sqrt(3);
      path.moveTo(0, -r);
      path.lineTo(h/2, r/2);
      path.lineTo(-h/2, r/2);
      path.closePath();
      break;
    }
    case 'star': {
      const spikes = 5;
      const outer = r;
      const inner = r * 0.4;
      let rot = -Math.PI / 2;
      const step = Math.PI / spikes;
      path.moveTo(Math.cos(rot) * outer, Math.sin(rot) * outer);
      for (let i = 0; i < spikes; i++) {
        rot += step;
        path.lineTo(Math.cos(rot) * inner, Math.sin(rot) * inner);
        rot += step;
        path.lineTo(Math.cos(rot) * outer, Math.sin(rot) * outer);
      }
      path.closePath();
      break;
    }
    case 'heart': {
      const s = size / 30;
      path.moveTo(0, -s * 5);
      path.bezierCurveTo(s * 5, -s * 15, s * 15, -s * 5, 0, s * 10);
      path.moveTo(0, -s * 5);
      path.bezierCurveTo(-s * 5, -s * 15, -s * 15, -s * 5, 0, s * 10);
      path.closePath();
      break;
    }
    case 'hexagon': {
      for (let i = 0; i < 6; i++) {
        const angle = (Math.PI / 3) * i - Math.PI / 2;
        const px = Math.cos(angle) * r;
        const py = Math.sin(angle) * r;
        if (i === 0) path.moveTo(px, py); else path.lineTo(px, py);
      }
      path.closePath();
      break;
    }
    case 'diamond': {
      path.moveTo(0, -r);
      path.lineTo(r * 0.7, 0);
      path.lineTo(0, r);
      path.lineTo(-r * 0.7, 0);
      path.closePath();
      break;
    }
    case 'cross': {
      const t = r * 0.35;
      path.moveTo(-t, -r); path.lineTo(t, -r); path.lineTo(t, -t);
      path.lineTo(r, -t); path.lineTo(r, t); path.lineTo(t, t);
      path.lineTo(t, r); path.lineTo(-t, r); path.lineTo(-t, t);
      path.lineTo(-r, t); path.lineTo(-r, -t); path.lineTo(-t, -t);
      path.closePath();
      break;
    }
    case 'arrow': {
      const w = r * 0.4;
      path.moveTo(r, 0);
      path.lineTo(0, -r * 0.7);
      path.lineTo(0, -w);
      path.lineTo(-r, -w);
      path.lineTo(-r, w);
      path.lineTo(0, w);
      path.lineTo(0, r * 0.7);
      path.closePath();
      break;
    }
  }
  return path;
}

function isPointInShape(shape, x, y, cx, cy, size, rotation) {
  const dx = x - cx, dy = y - cy;
  const cos = Math.cos(-rotation), sin = Math.sin(-rotation);
  const lx = dx * cos - dy * sin;
  const ly = dx * sin + dy * cos;
  const path = createShapePath2D(shape, size);
  const tmpCtx = document.createElement('canvas').getContext('2d');
  return tmpCtx.isPointInPath(path, lx, ly);
}

function createThreeShape(shape, size) {
  const shape3D = new THREE.Shape();
  const r = size / 2;
  switch (shape) {
    case 'circle':
      shape3D.absarc(0, 0, r, 0, Math.PI * 2, false);
      break;
    case 'square':
      shape3D.moveTo(-r, -r);
      shape3D.lineTo(r, -r);
      shape3D.lineTo(r, r);
      shape3D.lineTo(-r, r);
      shape3D.closePath();
      break;
    case 'triangle': {
      const h = r * Math.sqrt(3);
      shape3D.moveTo(0, r);
      shape3D.lineTo(h/2, -r/2);
      shape3D.lineTo(-h/2, -r/2);
      shape3D.closePath();
      break;
    }
    case 'star': {
      const spikes = 5;
      const outer = r;
      const inner = r * 0.4;
      let rot = Math.PI / 2;
      const step = Math.PI / spikes;
      shape3D.moveTo(Math.cos(rot) * outer, Math.sin(rot) * outer);
      for (let i = 0; i < spikes; i++) {
        rot -= step;
        shape3D.lineTo(Math.cos(rot) * inner, Math.sin(rot) * inner);
        rot -= step;
        shape3D.lineTo(Math.cos(rot) * outer, Math.sin(rot) * outer);
      }
      break;
    }
    case 'heart': {
      const s = size / 30;
      shape3D.moveTo(0, s * 5);
      shape3D.bezierCurveTo(s * 5, s * 15, s * 15, s * 5, 0, -s * 10);
      shape3D.moveTo(0, s * 5);
      shape3D.bezierCurveTo(-s * 5, s * 15, -s * 15, s * 5, 0, -s * 10);
      break;
    }
    case 'hexagon': {
      for (let i = 0; i < 6; i++) {
        const angle = (Math.PI / 3) * i;
        const px = Math.cos(angle) * r;
        const py = Math.sin(angle) * r;
        if (i === 0) shape3D.moveTo(px, py); else shape3D.lineTo(px, py);
      }
      shape3D.closePath();
      break;
    }
    case 'diamond': {
      shape3D.moveTo(0, r);
      shape3D.lineTo(r * 0.7, 0);
      shape3D.lineTo(0, -r);
      shape3D.lineTo(-r * 0.7, 0);
      shape3D.closePath();
      break;
    }
    case 'cross': {
      const t = r * 0.35;
      shape3D.moveTo(-t, r);
      shape3D.lineTo(t, r);
      shape3D.lineTo(t, t);
      shape3D.lineTo(r, t);
      shape3D.lineTo(r, -t);
      shape3D.lineTo(t, -t);
      shape3D.lineTo(t, -r);
      shape3D.lineTo(-t, -r);
      shape3D.lineTo(-t, -t);
      shape3D.lineTo(-r, -t);
      shape3D.lineTo(-r, t);
      shape3D.lineTo(-t, t);
      shape3D.closePath();
      break;
    }
    case 'arrow': {
      const w = r * 0.4;
      shape3D.moveTo(r, 0);
      shape3D.lineTo(0, r * 0.7);
      shape3D.lineTo(0, w);
      shape3D.lineTo(-r, w);
      shape3D.lineTo(-r, -w);
      shape3D.lineTo(0, -w);
      shape3D.lineTo(0, -r * 0.7);
      shape3D.closePath();
      break;
    }
  }
  return shape3D;
}

const canvas = document.getElementById('pix');
const ctx = canvas?.getContext('2d');

const drawModeSel = document.getElementById('drawMode');
const toolSel = document.getElementById('tool');
const brushInput = document.getElementById('brush');
const gridSlider = document.getElementById('gridSlider');
const gridLabel = document.getElementById('gridLabel');
const colorInput = document.getElementById('color');
const fileInput = document.getElementById('file');
const clearBtn = document.getElementById('clear');
const showGridCheckbox = document.getElementById('showGrid');
const zoomInput = document.getElementById('zoom');
const zoomVal = document.getElementById('zoomVal');

const textTools = document.getElementById('textTools');
const textInput = document.getElementById('textInput');
const textFont = document.getElementById('textFont');
const textSize = document.getElementById('textSize');
const textBold = document.getElementById('textBold');
const textItalic = document.getElementById('textItalic');
const textAlignSel = document.getElementById('textAlign');
const textFillColor = document.getElementById('textFillColor');
const textStrokeWidth = document.getElementById('textStrokeWidth');
const textStrokeColor = document.getElementById('textStrokeColor');
const textShadow = document.getElementById('textShadow');
const textShadowBlur = document.getElementById('textShadowBlur');
const textShadowX = document.getElementById('textShadowX');
const textShadowY = document.getElementById('textShadowY');
const textShadowColor = document.getElementById('textShadowColor');
const textAs3DMesh = document.getElementById('textAs3DMesh');
const applyTextBtn = document.getElementById('applyText');
const clearTextPreviewBtn = document.getElementById('clearTextPreview');
const clearAllTextsBtn = document.getElementById('clearAllTexts');

const buildBtn = document.getElementById('build3d');
const exportBtn = document.getElementById('exportGLB');
let exportSTLBtn = document.getElementById('exportSTLBtn');
const progress = document.getElementById('progress');
const bar = document.getElementById('bar');
const progressLabel = document.getElementById('progressLabel');
const spinner = document.getElementById('spinner');
const threeDiv = document.getElementById('three');

const autoRotateBtn = document.getElementById('autoRotate');
const resetCamBtn = document.getElementById('resetCam');
const scaleSlider = document.getElementById('scale');
const themeToggle = document.getElementById('themeToggle');

const bgMethodSel = document.getElementById('bgMethod');
const bgTol2 = document.getElementById('bgTol2');
const bgTol2Val = document.getElementById('bgTol2Val');
const keepLargestChk = document.getElementById('keepLargest');
const applyRemoveBgBtn = document.getElementById('applyRemoveBg');
const restoreOriginalBtn = document.getElementById('restoreOriginal');
if (bgTol2 && bgTol2Val) bgTol2.addEventListener('input', ()=> bgTol2Val.textContent = bgTol2.value);
if (bgTol2Val) bgTol2Val.textContent = bgTol2?.value || '40';

let imageImportLastType = 'pixel';
let lastPlainImage = null;
let lastPlainEdited = false;
let pixelsBackup = null;
let textPreview = {
  text: (textInput && textInput.value) || 'مرحبا',
  font: (textFont && textFont.value) || 'Cairo, sans-serif',
  size: (textSize && parseInt(textSize.value,10)) || 128,
  bold: !!(textBold && textBold.checked),
  italic: !!(textItalic && textItalic.checked),
  align: (textAlignSel && textAlignSel.value) || 'center',
  fill: (textFillColor && textFillColor.value) || '#ffffff',
  strokeW: (textStrokeWidth && parseInt(textStrokeWidth.value,10)) || 0,
  stroke: (textStrokeColor && textStrokeColor.value) || '#000000',
  shadow: !!(textShadow && textShadow.checked),
  shBlur: (textShadowBlur && parseInt(textShadowBlur.value,10)) || 0,
  shX: (textShadowX && parseInt(textShadowX.value,10)) || 0,
  shY: (textShadowY && parseInt(textShadowY.value,10)) || 0,
  shColor: (textShadowColor && textShadowColor.value) || '#000000',
  as3D: !!(textAs3DMesh && textAs3DMesh.checked),
  x: canvas ? canvas.width/2 : 256,
  y: canvas ? canvas.height/2 : 256
};
let textObjects = [];
let draggingText = false, dragDX = 0, dragDY = 0;

let shapeObjects = [];
let shapeIdCounter = 0;
let draggingShape = null;
let shapeDragDX = 0, shapeDragDY = 0;
let selectedShapeType = 'circle';

window.onShapeTypeChange = (type) => { selectedShapeType = type; };
window.clearAllShapes = () => { shapeObjects = []; redraw(); };

// Symmetry state
let symmetryStrokes = [];
let currentSymmetryStroke = null;
let symmetryDrawing = false;
let symmetryLast = null;

function readImageConversionOptions() {
  return {
    mapToGrid: !!document.getElementById('mapToGrid')?.checked,
    removeBg: !!document.getElementById('removeBg')?.checked,
    bgTolerance: parseInt(document.getElementById('bgTolerance')?.value || '40', 10),
    embedTexture: !!document.getElementById('embedTexture')?.checked,
    topOnly: !!document.getElementById('topOnly')?.checked
  };
}

(function ensureUiExtras(){
  try {
    const exportEl = exportBtn || buildBtn;
    if (!exportEl) return;
    const already = document.getElementById('exportBinary') || document.getElementById('exportSTL');
    if (already) return;
    const wrapper = document.createElement('span');
    wrapper.style.marginLeft='8px'; wrapper.style.fontSize='0.9rem'; wrapper.style.display='inline-flex'; wrapper.style.alignItems='center';
    function mk(id, checked, text){
      const lab=document.createElement('label'); lab.style.display='inline-flex'; lab.style.alignItems='center'; lab.style.marginRight='8px';
      const cb=document.createElement('input'); cb.type='checkbox'; cb.id=id; cb.checked=!!checked; cb.style.marginRight='6px';
      lab.appendChild(cb); lab.appendChild(document.createTextNode(text)); return lab;
    }
    wrapper.appendChild(mk('exportBinary', true, '.glb'));
    wrapper.appendChild(mk('perColorMaterial', true, 'مادة/لون'));
    wrapper.appendChild(mk('removeBg', true, 'إزالة الخلفية'));
    const tolLab=document.createElement('label'); tolLab.style.display='inline-flex'; tolLab.style.alignItems='center'; tolLab.style.marginLeft='6px'; tolLab.textContent='تحمّل: ';
    const tolInput=document.createElement('input'); tolInput.type='range'; tolInput.id='bgTolerance'; tolInput.min='0'; tolInput.max='200'; tolInput.value='40'; tolInput.style.margin='0 8px';
    tolLab.appendChild(tolInput); wrapper.appendChild(tolLab);
    const stlChkLab=document.createElement('label'); stlChkLab.style.display='inline-flex'; stlChkLab.style.alignItems='center'; stlChkLab.style.marginRight='8px';
    const stlChk=document.createElement('input'); stlChk.type='checkbox'; stlChk.id='exportSTL'; stlChk.checked=true; stlChk.style.marginRight='6px';
    stlChkLab.appendChild(stlChk); stlChkLab.appendChild(document.createTextNode('STL')); wrapper.appendChild(stlChkLab);
    const fmtSel=document.createElement('select'); fmtSel.id='stlFormat'; fmtSel.style.marginRight='6px';
    const o1=document.createElement('option'); o1.value='binary'; o1.textContent='binary';
    const o2=document.createElement('option'); o2.value='ascii'; o2.textContent='ascii';
    fmtSel.appendChild(o1); fmtSel.appendChild(o2); wrapper.appendChild(fmtSel);
    const scaleInput=document.createElement('input'); scaleInput.type='number'; scaleInput.id='stlScale'; scaleInput.min='0.01'; scaleInput.step='0.01'; scaleInput.value='1'; scaleInput.style.width='64px'; scaleInput.style.marginLeft='6px';
    wrapper.appendChild(scaleInput);
    const stlBtn=document.createElement('button'); stlBtn.type='button'; stlBtn.id='exportSTLBtn'; stlBtn.textContent='STL'; stlBtn.disabled=true; stlBtn.style.marginLeft='8px';
    wrapper.appendChild(stlBtn);
    exportEl.insertAdjacentElement('afterend', wrapper);
    exportSTLBtn = document.getElementById('exportSTLBtn');
  } catch(e){ uiLog('ensureUiExtras failed'); }
})();

let GRID = parseInt(gridSlider?.value || 32, 10); if (isNaN(GRID)||GRID<=0) GRID=32;
canvas.width = canvas.width || 512; canvas.height = canvas.height || 512;
let cell = canvas.width / GRID;
let pixels = makeGrid(GRID, null);
function makeGrid(n, val){ return Array.from({length:n},()=>Array.from({length:n},()=>val)); }
function clonePixels(mat){ return mat.map(col=>col.slice()); }

const freeCanvas = document.createElement('canvas');
freeCanvas.width = canvas.width; freeCanvas.height = canvas.height;
const fctx = freeCanvas.getContext('2d');
fctx.lineJoin='round'; fctx.lineCap='round';
let freeStrokes = []; let currentStroke = null; let currentMode = (drawModeSel?.value || 'pixel');
let isFreeDrawing = false; let freeLast = null; let currentZoom = parseFloat(zoomInput?.value || 1);

function buildCanvasFont(spec){
  const w = spec.bold ? 'bold ' : '';
  const i = spec.italic ? 'italic ' : '';
  const size = Math.max(8, Math.min(512, spec.size|0));
  const families = '"Cairo","Amiri","Noto Naskh Arabic","Tahoma",Arial,sans-serif';
  return i + w + size + 'px ' + (spec.font || families);
}
function renderTextToContext(c, spec, alpha=1.0){
  if (!spec || !spec.text) return;
  const x = spec.x|0, y = spec.y|0;
  const ctx2 = c.getContext('2d');
  ctx2.save();
  ctx2.globalAlpha = alpha;
  ctx2.font = buildCanvasFont(spec);
  if (typeof ctx2.direction !== 'undefined') { ctx2.direction = 'rtl'; }
  ctx2.textAlign = spec.align || 'center';
  ctx2.textBaseline = 'middle';
  if (spec.shadow){
    ctx2.shadowBlur = Math.max(0, spec.shBlur|0);
    ctx2.shadowColor = spec.shColor || '#000';
    ctx2.shadowOffsetX = spec.shX|0;
    ctx2.shadowOffsetY = spec.shY|0;
  }
  if ((spec.strokeW|0) > 0){
    ctx2.lineWidth = spec.strokeW|0;
    ctx2.strokeStyle = spec.stroke || '#000';
    ctx2.strokeText(spec.text, x, y);
  }
  ctx2.fillStyle = spec.fill || '#fff';
  ctx2.fillText(spec.text, x, y);
  ctx2.restore();
}
function measureTextBox(spec){
  const off = document.createElement('canvas'); off.width=canvas.width; off.height=canvas.height;
  const c = off.getContext('2d'); c.font = buildCanvasFont(spec); const m = c.measureText(spec.text||'');
  const h = Math.max(10, spec.size|0);
  const w = Math.max(10, Math.ceil(m.width));
  let x0 = spec.x - (spec.align==='left'?0: spec.align==='right'?w : w/2);
  let y0 = spec.y - h/2;
  return {x:x0, y:y0, w:w, h:h};
}

window.updateGrid = n => setGrid(parseInt(n,10));
window.onZoomChange = z => { currentZoom = z; canvas.style.transformOrigin='0 0'; canvas.style.transform=`scale(${z})`; };
window.onDrawModeChange = mode => {
  if (!mode || (mode!=='pixel' && mode!=='free' && mode!=='text' && mode!=='shapes' && mode!=='symmetry')) return;
  if (mode === currentMode) return;
  if (currentMode === 'free' && (mode === 'pixel')) rasterizeFreeToPixels();
  if (currentMode === 'pixel' && mode === 'free') pixelsToFreeCanvas();
  currentMode = mode; redraw();
};
window.onGridToggle = () => { redraw(); };

function setGrid(n){
  n=Math.max(1,parseInt(n,10)||32);
  GRID=n; cell=canvas.width/GRID; pixels=makeGrid(GRID,null); pixelsBackup=clonePixels(pixels);
  try{ if (gridSlider) gridSlider.value=String(GRID); if (gridLabel) gridLabel.textContent=GRID+'×'+GRID; }catch(e){}
  redraw();
}
function rasterizeFreeToPixels(){
  const off=document.createElement('canvas'); off.width=GRID; off.height=GRID;
  const octx=off.getContext('2d'); octx.imageSmoothingEnabled=false; octx.clearRect(0,0,off.width,off.height);
  octx.drawImage(freeCanvas,0,0,off.width,off.height);
  const data=octx.getImageData(0,0,off.width,off.height).data;
  for(let x=0;x<GRID;x++){ for(let y=0;y<GRID;y++){
    const idx=(y*GRID+x)*4; const r=data[idx],g=data[idx+1],b=data[idx+2],a=data[idx+3];
    pixels[x][y]=(a<16)?null:rgbToHex(r,g,b);
  }} pixelsBackup=clonePixels(pixels);
}
function pixelsToFreeCanvas(){
  fctx.clearRect(0,0,freeCanvas.width,freeCanvas.height);
  const scale=freeCanvas.width/GRID;
  for(let x=0;x<GRID;x++){ for(let y=0;y<GRID;y++){
    const c=pixels[x][y]; if(!c) continue;
    fctx.fillStyle=c; fctx.fillRect(x*scale,y*scale,Math.ceil(scale),Math.ceil(scale));
  }}}

function drawShapeOnContext(targetCtx, s, alpha=1.0) {
  targetCtx.save();
  targetCtx.globalAlpha = alpha;
  targetCtx.translate(s.x, s.y);
  targetCtx.rotate(s.rotation || 0);
  const path = createShapePath2D(s.shape, s.size);
  if (s.filled) {
    targetCtx.fillStyle = s.color;
    targetCtx.fill(path);
  }
  if ((s.strokeWidth|0) > 0) {
    targetCtx.lineWidth = s.strokeWidth|0;
    targetCtx.strokeStyle = s.color;
    targetCtx.lineJoin = 'round';
    targetCtx.stroke(path);
  }
  if (!s.filled && (s.strokeWidth|0) === 0) {
    targetCtx.lineWidth = 2;
    targetCtx.strokeStyle = s.color;
    targetCtx.stroke(path);
  }
  targetCtx.restore();
}

function drawGridLines(alpha=0.06){
  ctx.strokeStyle=`rgba(255,255,255,${alpha})`;
  ctx.lineWidth=Math.max(1,Math.min(2,Math.floor(1*(canvas.width/512))));
  for(let i=0;i<=GRID;i++){ const p=i*cell;
    ctx.beginPath(); ctx.moveTo(p,0); ctx.lineTo(p,canvas.height); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0,p); ctx.lineTo(canvas.width,p); ctx.stroke();
  }
}

// Symmetry helper functions
function applySymmetryToPoint(cx, cy, centerX, centerY, opts, index = 0) {
  const dx = cx - centerX;
  const dy = cy - centerY;
  const points = [];
  
  if (opts.type === 'radial') {
    for (let i = 0; i < opts.axes; i++) {
      const angle = (2 * Math.PI * i) / opts.axes;
      const cos = Math.cos(angle);
      const sin = Math.sin(angle);
      const nx = dx * cos - dy * sin;
      const ny = dx * sin + dy * cos;
      points.push({
        x: centerX + nx,
        y: centerY + ny,
        colorIndex: opts.colorRotation ? i : 0
      });
    }
  } else if (opts.type === 'mirror') {
    // Original
    points.push({ x: cx, y: cy, colorIndex: 0 });
    // Horizontal mirror
    points.push({ x: cx, y: 2 * centerY - cy, colorIndex: opts.colorRotation ? 1 : 0 });
    // Vertical mirror
    points.push({ x: 2 * centerX - cx, y: cy, colorIndex: opts.colorRotation ? 2 : 0 });
    // Both
    points.push({ x: 2 * centerX - cx, y: 2 * centerY - cy, colorIndex: opts.colorRotation ? 3 : 0 });
  } else if (opts.type === 'spiral') {
    for (let i = 0; i < opts.axes; i++) {
      const angle = (2 * Math.PI * i) / opts.axes;
      const spiralOffset = i * 5;
      const cos = Math.cos(angle);
      const sin = Math.sin(angle);
      const nx = dx * cos - dy * sin + spiralOffset * cos;
      const ny = dx * sin + dy * cos + spiralOffset * sin;
      points.push({
        x: centerX + nx,
        y: centerY + ny,
        colorIndex: opts.colorRotation ? i : 0
      });
    }
  }
  
  return points;
}

function getRainbowColor(index, total) {
  const hue = (360 / total) * index;
  return hsvToHex(hue, 0.9, 1.0);
}

function drawSymmetryGuides(opts) {
  if (!opts.showGuides) return;
  
  const centerX = canvas.width / 2;
  const centerY = canvas.height / 2;
  
  ctx.save();
  ctx.strokeStyle = 'rgba(255, 255, 255, 0.2)';
  ctx.lineWidth = 1;
  
  if (opts.type === 'radial') {
    for (let i = 0; i < opts.axes; i++) {
      const angle = (2 * Math.PI * i) / opts.axes;
      const length = Math.max(canvas.width, canvas.height);
      ctx.beginPath();
      ctx.moveTo(centerX, centerY);
      ctx.lineTo(
        centerX + Math.cos(angle) * length,
        centerY + Math.sin(angle) * length
      );
      ctx.stroke();
    }
  } else if (opts.type === 'mirror') {
    // Horizontal line
    ctx.beginPath();
    ctx.moveTo(0, centerY);
    ctx.lineTo(canvas.width, centerY);
    ctx.stroke();
    // Vertical line
    ctx.beginPath();
    ctx.moveTo(centerX, 0);
    ctx.lineTo(centerX, canvas.height);
    ctx.stroke();
  } else if (opts.type === 'spiral') {
    ctx.beginPath();
    for (let i = 0; i < opts.axes * 20; i++) {
      const angle = (2 * Math.PI * i) / (opts.axes * 20) * opts.axes;
      const radius = i * 2;
      const x = centerX + Math.cos(angle) * radius;
      const y = centerY + Math.sin(angle) * radius;
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.stroke();
  }
  
  ctx.restore();
}

function drawSymmetryStrokes() {
  const opts = getSymmetryOptions();
  const centerX = canvas.width / 2;
  const centerY = canvas.height / 2;
  
  // Draw guides
  drawSymmetryGuides(opts);
  
  // Draw all completed strokes
  for (const stroke of symmetryStrokes) {
    drawSymmetryStroke(stroke, opts, centerX, centerY);
  }
  
  // Draw current stroke
  if (currentSymmetryStroke) {
    drawSymmetryStroke(currentSymmetryStroke, opts, centerX, centerY);
  }
}

function drawSymmetryStroke(stroke, opts, centerX, centerY) {
  if (!stroke.points || stroke.points.length === 0) return;
  
  ctx.save();
  ctx.lineJoin = 'round';
  ctx.lineCap = 'round';
  ctx.lineWidth = stroke.width;
  
  // Draw each point with symmetry
  for (let i = 0; i < stroke.points.length; i++) {
    const p = stroke.points[i];
    const symmetricPoints = applySymmetryToPoint(p.x, p.y, centerX, centerY, opts, i);
    
    for (const sp of symmetricPoints) {
      const color = opts.colorRotation ? 
        getRainbowColor(sp.colorIndex, opts.axes) : 
        stroke.color;
      
      ctx.strokeStyle = color;
      ctx.beginPath();
      ctx.arc(sp.x, sp.y, stroke.width / 2, 0, Math.PI * 2);
      ctx.fill();
      
      // Connect to previous point
      if (i > 0) {
        const prevP = stroke.points[i - 1];
        const prevSymmetricPoints = applySymmetryToPoint(prevP.x, prevP.y, centerX, centerY, opts, i - 1);
        const prevSp = prevSymmetricPoints.find(pp => pp.colorIndex === sp.colorIndex);
        if (prevSp) {
          ctx.beginPath();
          ctx.moveTo(prevSp.x, prevSp.y);
          ctx.lineTo(sp.x, sp.y);
          ctx.stroke();
        }
      }
    }
  }
  
  ctx.restore();
}

function redraw(){
  if(!ctx||!canvas) return;
  ctx.clearRect(0,0,canvas.width,canvas.height);
  const bg=getComputedStyle(document.body).getPropertyValue('--bg')||'#0b1016';
  ctx.fillStyle=(bg||'#0b1016').trim(); ctx.fillRect(0,0,canvas.width,canvas.height);

  if (lastPlainImage && !lastPlainImage.mappedToGrid && lastPlainImage.canvas) {
    try{
      ctx.save();
      const src=lastPlainImage.canvas; const srcW=src.width, srcH=src.height;
      const destW=canvas.width, destH=canvas.height; const aspect=srcW/srcH;
      let drawW=destW, drawH=destH, offX=0, offY=0;
      if (aspect>1){ drawW=destW; drawH=Math.round(destW/aspect); offY=Math.floor((destH-drawH)/2); }
      else{ drawH=destH; drawW=Math.round(destH*aspect); offX=Math.floor((destW-drawW)/2); }
      ctx.globalAlpha=0.92; ctx.imageSmoothingEnabled=true;
      ctx.drawImage(src,0,0,srcW,srcH,offX,offY,drawW,drawH);
      ctx.restore();
    }catch(e){}
    for(let x=0;x<GRID;x++){ for(let y=0;y<GRID;y++){
      const c=pixels[x][y]; if(!c) continue; ctx.fillStyle=c; ctx.fillRect(x*cell,y*cell,cell,cell);
    }}
    try{ ctx.save(); ctx.globalCompositeOperation='source-over'; ctx.drawImage(freeCanvas,0,0,canvas.width,canvas.height); ctx.restore(); }catch(e){}
  } else if (currentMode==='free'){
    ctx.drawImage(freeCanvas,0,0,canvas.width,canvas.height);
  } else if (currentMode === 'symmetry') {
    drawSymmetryStrokes();
  } else {
    for(let x=0;x<GRID;x++){ for(let y=0;y<GRID;y++){
      const c=pixels[x][y]; if(!c) continue; ctx.fillStyle=c; ctx.fillRect(x*cell,y*cell,cell,cell);
    }}
  }

  for (const s of shapeObjects) {
    drawShapeOnContext(ctx, s, 1.0);
  }

  for (const t of textObjects) renderTextToContext(canvas, t, 1.0);
  if (currentMode==='text' && textPreview && textPreview.text) renderTextToContext(canvas, textPreview, 0.88);
  if (currentMode==='text' && textPreview && textPreview.text) {
    const bb=measureTextBox(textPreview);
    ctx.save(); ctx.strokeStyle='#ffffff66'; ctx.setLineDash([6,4]); ctx.strokeRect(bb.x,bb.y,bb.w,bb.h); ctx.restore();
  }

  if (showGridCheckbox?.checked && currentMode !== 'symmetry') drawGridLines(0.08);
}

let drawing=false;
function clientToCanvasCoords(ev){
  const rect=canvas.getBoundingClientRect();
  const clientX=ev.touches?ev.touches[0].clientX:(ev.clientX??ev.pageX);
  const clientY=ev.touches?ev.touches[0].clientY:(ev.clientY??ev.pageY);
  const scaleX=canvas.width/rect.width, scaleY=canvas.height/rect.height;
  const cx=(clientX-rect.left)*scaleX, cy=(clientY-rect.top)*scaleY; return {cx,cy};
}
function clientToGrid(ev){ const {cx,cy}=clientToCanvasCoords(ev); let gx=Math.floor(cx/cell), gy=Math.floor(cy/cell);
  gx=Math.max(0,Math.min(GRID-1,gx)); gy=Math.max(0,Math.min(GRID-1,gy)); return {gx,gy}; }

function gridCellToPlainRect(x,y){
  if(!lastPlainImage || !lastPlainImage.canvas) return null;
  const src=lastPlainImage.canvas; const srcW=src.width, srcH=src.height;
  const destW=canvas.width, destH=canvas.height; const aspect=srcW/srcH;
  let drawW=destW, drawH=destH, offX=0, offY=0;
  if (aspect>1){ drawW=destW; drawH=Math.round(destW/aspect); offY=Math.floor((destH-drawH)/2); }
  else{ drawH=destH; drawW=Math.round(destH*aspect); offX=Math.floor((destW-drawW)/2); }
  const x0=x*cell, y0=y*cell, w_canvas=cell, h_canvas=cell;
  const relX=(x0-offX)/drawW, relY=(y0-offY)/drawH, relW=w_canvas/drawW, relH=h_canvas/drawH;
  const sx=Math.round(relX*srcW), sy=Math.round(relY*srcH);
  const sw=Math.max(1,Math.round(relW*srcW)), sh=Math.max(1,Math.round(relH*srcH));
  const cx=Math.max(0,Math.min(srcW-1,sx)), cy=Math.max(0,Math.min(srcH-1,sy));
  const cw=Math.max(1,Math.min(srcW-cx,sw)), ch=Math.max(1,Math.min(srcH-cy,sh));
  return {x:cx,y:cy,w:cw,h:ch};
}

function applyBrushToGrid(gx,gy){
  const size=Math.max(1,parseInt(brushInput?.value||1,10)); const half=Math.floor(size/2);
  if (lastPlainImage && !lastPlainImage.mappedToGrid) {
    const pc=lastPlainImage.canvas; const pcctx=pc.getContext('2d');
    for(let dx=-half;dx<=half;dx++){ for(let dy=-half;dy<=half;dy++){
      const x=gx+dx,y=gy+dy; if(x<0||x>=GRID||y<0||y>=GRID) continue;
      const r=gridCellToPlainRect(x,y); if(!r) continue;
      if (toolSel?.value==='eraser'){ pcctx.clearRect(r.x,r.y,r.w,r.h); }
      else { pcctx.fillStyle=colorInput?.value||'#000000'; pcctx.fillRect(r.x,r.y,r.w,r.h); }
    }} lastPlainEdited=true; redraw(); return;
  }
  for(let dx=-half;dx<=half;dx++){ for(let dy=-half;dy<=half;dy++){
    const x=gx+dx,y=gy+dy; if(x<0||x>=GRID||y<0||y>=GRID) continue;
    if (toolSel?.value==='eraser') pixels[x][y]=null; else pixels[x][y]=colorInput?.value||'#000000';
  }}
}

function findShapeAtPoint(cx, cy) {
  for (let i = shapeObjects.length - 1; i >= 0; i--) {
    const s = shapeObjects[i];
    if (isPointInShape(s.shape, cx, cy, s.x, s.y, s.size, s.rotation)) {
      return i;
    }
  }
  return -1;
}

function pointerDown(ev){
  drawing=true;
  if (currentMode==='shapes') {
    const {cx,cy}=clientToCanvasCoords(ev);
    if (ev.shiftKey) {
      const idx = findShapeAtPoint(cx, cy);
      if (idx >= 0) {
        shapeObjects.splice(idx, 1);
        redraw();
        try{ ev.preventDefault(); }catch(_){}
        return;
      }
    }
    const idx = findShapeAtPoint(cx, cy);
    if (idx >= 0) {
      draggingShape = idx;
      shapeDragDX = cx - shapeObjects[idx].x;
      shapeDragDY = cy - shapeObjects[idx].y;
    } else {
      const opts = getShapesOptions();
      let nx = cx, ny = cy;
      if (opts.snapGrid) {
        const gx = Math.floor(cx / cell);
        const gy = Math.floor(cy / cell);
        nx = gx * cell + cell / 2;
        ny = gy * cell + cell / 2;
      }
      shapeObjects.push({
        id: ++shapeIdCounter,
        shape: opts.shape,
        x: nx, y: ny,
        size: opts.size,
        rotation: opts.rotation,
        color: opts.color,
        filled: opts.filled,
        strokeWidth: opts.strokeWidth,
        type3D: opts.type3D,
        depth: opts.depth,
        bevel: opts.bevel
      });
      redraw();
    }
    try{ ev.preventDefault(); }catch(_){}
    return;
  }
  if (currentMode === 'symmetry') {
    symmetryDrawing = true;
    const {cx,cy} = clientToCanvasCoords(ev);
    symmetryLast = {x: cx, y: cy};
    currentSymmetryStroke = {
      points: [{x: cx, y: cy}],
      color: colorInput?.value || '#ff0055',
      width: Math.max(1, parseInt(brushInput?.value || 1, 10))
    };
    redraw();
    try{ ev.preventDefault(); }catch(_){}
    return;
  }
  if (currentMode==='pixel'){ const {gx,gy}=clientToGrid(ev); applyBrushToGrid(gx,gy); redraw(); }
  else if (currentMode==='free') {
    const {cx,cy}=clientToCanvasCoords(ev); isFreeDrawing=true; freeLast={x:cx,y:cy};
    currentStroke={ points:[{x:cx,y:cy}], color:colorInput?.value||'#000', width:Math.max(1,parseInt(brushInput?.value||1,10)) };
    const drawCtx=fctx; drawCtx.globalCompositeOperation=(toolSel?.value==='eraser')?'destination-out':'source-over';
    drawCtx.strokeStyle=currentStroke.color; drawCtx.lineWidth=currentStroke.width*4; drawCtx.beginPath(); drawCtx.moveTo(freeLast.x,freeLast.y); drawCtx.lineTo(freeLast.x+0.01,freeLast.y+0.01); drawCtx.stroke();
    redraw();
  } else if (currentMode==='text') {
    const {cx,cy}=clientToCanvasCoords(ev);
    const bb=measureTextBox(textPreview);
    if (cx>=bb.x && cx<=bb.x+bb.w && cy>=bb.y && cy<=bb.y+bb.h){
      draggingText=true; dragDX=cx-textPreview.x; dragDY=cy-textPreview.y;
    } else {
      textPreview.x=cx|0; textPreview.y=cy|0; redraw();
    }
  }
  try{ ev.preventDefault(); }catch(_){}
}
function pointerMove(ev){
  if (!drawing) return;
  if (currentMode==='shapes' && draggingShape !== null) {
    const {cx,cy}=clientToCanvasCoords(ev);
    const s = shapeObjects[draggingShape];
    s.x = cx - shapeDragDX;
    s.y = cy - shapeDragDY;
    if (getShapesOptions().snapGrid) {
      const gx = Math.floor(s.x / cell);
      const gy = Math.floor(s.y / cell);
      s.x = gx * cell + cell / 2;
      s.y = gy * cell + cell / 2;
    }
    redraw();
    try{ ev.preventDefault(); }catch(_){}
    return;
  }
  if (currentMode === 'symmetry' && symmetryDrawing && currentSymmetryStroke) {
    const {cx,cy} = clientToCanvasCoords(ev);
    const last = currentSymmetryStroke.points[currentSymmetryStroke.points.length - 1];
    const dx = cx - last.x;
    const dy = cy - last.y;
    if (dx * dx + dy * dy > 9) {
      currentSymmetryStroke.points.push({x: cx, y: cy});
    }
    redraw();
    try{ ev.preventDefault(); }catch(_){}
    return;
  }
  if (currentMode==='pixel'){ const {gx,gy}=clientToGrid(ev); applyBrushToGrid(gx,gy); redraw(); }
  else if (currentMode==='free') {
    if (!isFreeDrawing || !freeLast || !currentStroke) return;
    const {cx,cy}=clientToCanvasCoords(ev);
    const last=currentStroke.points[currentStroke.points.length-1]; const dx=cx-(last?.x||0), dy=cy-(last?.y||0);
    if (!last || (dx*dx+dy*dy)>9) currentStroke.points.push({x:cx,y:cy});
    const drawCtx=fctx; drawCtx.beginPath(); drawCtx.moveTo(freeLast.x,freeLast.y); drawCtx.lineTo(cx,cy); drawCtx.stroke();
    freeLast={x:cx,y:cy}; redraw();
  } else if (currentMode==='text' && draggingText){
    const {cx,cy}=clientToCanvasCoords(ev);
    textPreview.x=(cx - dragDX)|0; textPreview.y=(cy - dragDY)|0; redraw();
  }
  try{ ev.preventDefault(); }catch(_){}
}
function pointerUp(){
  drawing=false;
  if (currentMode === 'symmetry' && currentSymmetryStroke) {
    symmetryStrokes.push(currentSymmetryStroke);
    currentSymmetryStroke = null;
    symmetryDrawing = false;
  }
  if (currentMode==='free' && currentStroke) {
    if (currentStroke.points.length===1){ const p=currentStroke.points[0]; currentStroke.points.push({x:p.x+0.1,y:p.y+0.1}); }
    freeStrokes.push(currentStroke); currentStroke=null;
  }
  if (currentMode==='text') { draggingText=false; }
  if (currentMode==='shapes') { draggingShape = null; }
  isFreeDrawing=false; freeLast=null;
}
if (canvas){
  canvas.addEventListener('pointerdown',pointerDown,{passive:false});
  canvas.addEventListener('pointermove',pointerMove,{passive:false});
  document.addEventListener('pointerup',pointerUp);
  canvas.addEventListener('mousedown',pointerDown);
  canvas.addEventListener('mousemove',pointerMove);
  canvas.addEventListener('touchstart',pointerDown,{passive:false});
  canvas.addEventListener('touchmove',pointerMove,{passive:false});
  canvas.addEventListener('touchend',pointerUp,{passive:false});
}

function drawFreeStrokesOnContext(targetCtx, targetWidth, targetHeight){
  if (!freeStrokes || freeStrokes.length===0) return;
  targetCtx.save(); targetCtx.lineJoin='round'; targetCtx.lineCap='round';
  for (const stroke of freeStrokes){
    targetCtx.beginPath(); targetCtx.strokeStyle=stroke.color||'#000';
    const scaleX=targetWidth/canvas.width, scaleY=targetHeight/canvas.height;
    const lw=Math.max(1, stroke.width*4*((scaleX+scaleY)/2)); targetCtx.lineWidth=lw;
    let moved=false;
    for(let i=0;i<stroke.points.length;i++){
      const p=stroke.points[i]; const tx=Math.round(p.x*scaleX), ty=Math.round(p.y*scaleY);
      if (i===0) targetCtx.moveTo(tx,ty); else targetCtx.lineTo(tx,ty); moved=true;
    }
    if (moved) targetCtx.stroke();
  }
  targetCtx.restore();
}

function detectBorderBackground(imgData, gridSize){
  const counts=new Map(); const add=(r,g,b,a)=>{ if(a<16) return; const key=r+','+g+','+b; counts.set(key,(counts.get(key)||0)+1); };
  for(let x=0;x<gridSize;x++){
    let idx=(0*gridSize+x)*4; add(imgData[idx],imgData[idx+1],imgData[idx+2],imgData[idx+3]);
    idx=((gridSize-1)*gridSize+x)*4; add(imgData[idx],imgData[idx+1],imgData[idx+2],imgData[idx+3]);
  }
  for(let y=1;y<gridSize-1;y++){
    let idx=(y*gridSize+0)*4; add(imgData[idx],imgData[idx+1],imgData[idx+2],imgData[idx+3]);
    idx=(y*gridSize+(gridSize-1))*4; add(imgData[idx],imgData[idx+1],imgData[idx+2],imgData[idx+3]);
  }
  let maxKey=null,maxV=0; for(const [k,v] of counts.entries()){ if(v>maxV){maxV=v;maxKey=k;} }
  if(!maxKey) return null;
  const [r,g,b]=maxKey.split(',').map(n=>parseInt(n,10)); return {r,g,b};
}

fileInput?.addEventListener('change', e => {
  const f=e.target.files && e.target.files[0]; if(!f) return;
  const invoke=e.target._invokeType || {type:'pixel'}; imageImportLastType=invoke.type||'pixel';
  const reader=new FileReader();
  reader.onload = ev => {
    const img=new Image();
    img.onload=()=>{
      const opts=readImageConversionOptions();
      if (imageImportLastType==='plain'){
        const c=document.createElement('canvas'); c.width=img.width; c.height=img.height;
        const cctx=c.getContext('2d'); cctx.imageSmoothingEnabled=true; cctx.clearRect(0,0,c.width,c.height); cctx.drawImage(img,0,0,c.width,c.height);
        lastPlainImage={ dataURL:ev.target.result, originalDataURL:ev.target.result, width:img.width, height:img.height, canvas:c, mappedToGrid:false };
        lastPlainEdited=false;
        if (opts.mapToGrid){ sampleCanvasToGrid(c,false); pixelsBackup=clonePixels(pixels); lastPlainImage.mappedToGrid=true; }
        else { try{ canvas.style.imageRendering='auto'; }catch(e){} }
        if (currentMode==='free') pixelsToFreeCanvas(); redraw(); return;
      }
      const off=document.createElement('canvas'); off.width=GRID; off.height=GRID; const octx=off.getContext('2d'); octx.imageSmoothingEnabled=false; octx.clearRect(0,0,off.width,off.height);
      const aspect=img.width/img.height; let drawW=off.width, drawH=off.height, offsetX=0, offsetY=0;
      if (aspect>1){ drawW=off.width; drawH=Math.round(off.width/aspect); offsetY=Math.floor((off.height-drawH)/2); }
      else { drawH=off.height; drawW=Math.round(off.height*aspect); offsetX=Math.floor((off.width-drawW)/2); }
      octx.drawImage(img,offsetX,offsetY,drawW,drawH);
      const imageData=octx.getImageData(0,0,GRID,GRID); const data=imageData.data;
      const autoRemoveBg=opts.removeBg; const bgTol=opts.bgTolerance||40; const bgTolSq=bgTol*bgTol;
      let bgColor=null;
      if (autoRemoveBg){ bgColor=detectBorderBackground(data,GRID); }
      let nonNullCount=0;
      for(let x=0;x<GRID;x++){ for(let y=0;y<GRID;y++){
        const idx=(y*GRID+x)*4; const r=data[idx],g=data[idx+1],b=data[idx+2],a=data[idx+3];
        if (a<16){ pixels[x][y]=null; continue; }
        if (bgColor){ const d2=colorDistanceSq({r,g,b},bgColor); if (d2<=bgTolSq){ pixels[x][y]=null; continue; } }
        pixels[x][y]=rgbToHex(r,g,b); nonNullCount++;
      }} if (nonNullCount===0 && autoRemoveBg && bgColor){
        for(let x=0;x<GRID;x++) for(let y=0;y<GRID;y++){ const idx=(y*GRID+x)*4; const a=data[idx+3];
          pixels[x][y]=(a<16)?null:rgbToHex(data[idx],data[idx+1],data[idx+2]);
        }
      }
      lastPlainImage=null; pixelsBackup=clonePixels(pixels); if(currentMode==='free') pixelsToFreeCanvas(); redraw();
    };
    img.src = ev.target.result;
  };
  reader.readAsDataURL(f);
});

function sampleCanvasToGrid(srcCanvas, smoothing=false){
  const off=document.createElement('canvas'); off.width=GRID; off.height=GRID; const octx=off.getContext('2d'); octx.imageSmoothingEnabled=!!smoothing;
  const aspect=srcCanvas.width/srcCanvas.height; let drawW=off.width, drawH=off.height, offsetX=0, offsetY=0;
  if (aspect>1){ drawW=off.width; drawH=Math.round(off.width/aspect); offsetY=Math.floor((off.height-drawH)/2); }
  else { drawH=off.height; drawW=Math.round(off.height*aspect); offsetX=Math.floor((off.width-drawW)/2); }
  octx.clearRect(0,0,off.width,off.height); octx.drawImage(srcCanvas,0,0,srcCanvas.width,srcCanvas.height,offsetX,offsetY,drawW,drawH);
  const imageData=octx.getImageData(0,0,GRID,GRID); const data=imageData.data;
  const autoRemoveBg=(document.getElementById('removeBg')?.checked ?? true);
  const bgTol=parseInt(document.getElementById('bgTolerance')?.value ?? '40',10); const bgTolSq=bgTol*bgTol;
  let bgColor=null; if (autoRemoveBg){ bgColor=detectBorderBackground(data,GRID); }
  let nonNullCount=0;
  for(let x=0;x<GRID;x++){ for(let y=0;y<GRID;y++){
    const idx=(y*GRID+x)*4; const r=data[idx],g=data[idx+1],b=data[idx+2],a=data[idx+3];
    if (a<16){ pixels[x][y]=null; continue; }
    if (bgColor){ const d2=colorDistanceSq({r,g,b},bgColor); if (d2<=bgTolSq){ pixels[x][y]=null; continue; } }
    pixels[x][y]=rgbToHex(r,g,b); nonNullCount++;
  }} if (nonNullCount===0 && autoRemoveBg && bgColor){
    for(let x=0;x<GRID;x++) for(let y=0;y<GRID;y++){ const idx=(y*GRID+x)*4; const a=data[idx+3];
      pixels[x][y]=(a<16)?null:rgbToHex(data[idx],data[idx+1],data[idx+2]);
    }
  }
}

function imageDataToMask(imgData){ const w=imgData.width,h=imgData.height; const d=imgData.data; const m=new Uint8Array(w*h);
  for(let i=0;i<w*h;i++){ m[i]= d[i*4+3]>0 ? 1 : 0; } return {mask:m,w,h}; }
function applyMaskToImageData(imgData, mask){ const d=imgData.data; const m=mask.mask||mask; const w=imgData.width,h=imgData.height;
  for(let i=0;i<w*h;i++){ d[i*4+3]= m[i] ? 255 : 0; } return imgData; }
function erodeMask(m,w,h,r){ const out=new Uint8Array(w*h); const rr=r|0; for(let y=0;y<h;y++){ for(let x=0;x<w;x++){
  let keep=1; for(let dy=-rr;dy<=rr && keep;dy++){ const yy=y+dy; if(yy<0||yy>=h){ keep=0; break; }
    for(let dx=-rr;dx<=rr;dx++){ const xx=x+dx; if(xx<0||xx>=w){ keep=0; break; } if(!m[yy*w+xx]){ keep=0; break; } }
  } out[y*w+x]=keep?1:0; }} return out; }
function dilateMask(m,w,h,r){ const out=new Uint8Array(w*h); const rr=r|0; for(let y=0;y<h;y++){ for(let x=0;x<w;x++){
  let any=0; for(let dy=-rr;dy<=rr && !any;dy++){ const yy=y+dy; if(yy<0||yy>=h) continue;
    for(let dx=-rr;dx<=rr;dx++){ const xx=x+dx; if(xx<0||xx>=w) continue; if(m[yy*w+xx]){ any=1; break; } }
  } out[y*w+x]=any?1:0; }} return out; }
function openMask(m,w,h,r){ return dilateMask(erodeMask(m,w,h,r),w,h,r); }
function closeMask(m,w,h,r){ return erodeMask(dilateMask(m,w,h,r),w,h,r); }
function keepLargestComponentOnMask(m,w,h){
  const labels=new Int32Array(w*h); let current=0; const areas=[]; const stack=[];
  function flood(i){ current++; let area=0; stack.length=0; stack.push(i); labels[i]=current;
    while(stack.length){ const p=stack.pop(); area++; const px=p%w, py=(p/w)|0;
      function tryN(q){ if(q>=0 && q<w*h && m[q] && labels[q]===0){ labels[q]=current; stack.push(q);} }
      if(px>0) tryN(p-1); if(px<w-1) tryN(p+1); if(py>0) tryN(p-w); if(py<h-1) tryN(p+w);
    } areas[current]=area;
  }
  for(let i=0;i<w*h;i++){ if(m[i] && labels[i]===0) flood(i); }
  if (current<=1) return m;
  let best=1, bestA=areas[1]||0; for(let l=2;l<=current;l++){ if((areas[l]||0)>bestA){ best=l; bestA=areas[l]; } }
  const out=new Uint8Array(w*h); for(let i=0;i<w*h;i++){ out[i]= (labels[i]===best)?1:0; } return out;
}
function removeSmallComponents(m,w,h,minArea){
  const labels=new Int32Array(w*h); let current=0; const areas=[]; const stack=[];
  function flood(i){ current++; let area=0; stack.length=0; stack.push(i); labels[i]=current;
    while(stack.length){ const p=stack.pop(); area++; const px=p%w, py=(p/w)|0;
      function tryN(q){ if(q>=0 && q<w*h && m[q] && labels[q]===0){ labels[q]=current; stack.push(q);} }
      if(px>0) tryN(p-1); if(px<w-1) tryN(p+1); if(py>0) tryN(p-w); if(py<h-1) tryN(p+w);
    } areas[current]=area;
  }
  for(let i=0;i<w*h;i++){ if(m[i] && labels[i]===0) flood(i); }
  const out=new Uint8Array(w*h);
  for(let i=0;i<w*h;i++){ const lab=labels[i]; out[i] = (lab>0 && (areas[lab]||0)>=minArea) ? 1 : 0; }
  return out;
}
function fillHoles(m,w,h){
  const inv=new Uint8Array(w*h); for(let i=0;i<w*h;i++) inv[i]= m[i]?0:1;
  const visited=new Uint8Array(w*h); const q=[];
  function pushIf(x,y){ if(x<0||x>=w||y<0||y>=h) return; const i=y*w+x; if(!inv[i]||visited[i]) return; visited[i]=1; q.push(i); }
  for(let x=0;x<w;x++){ pushIf(x,0); pushIf(x,h-1); }
  for(let y=1;y<h-1;y++){ pushIf(0,y); pushIf(w-1,y); }
  while(q.length){ const p=q.pop(); const px=p%w, py=(p/w)|0;
    if(px>0) pushIf(px-1,py); if(px<w-1) pushIf(px+1,py); if(py>0) pushIf(px,py-1); if(py<h-1) pushIf(px,py+1);
  }
  const out=new Uint8Array(w*h);
  for(let i=0;i<w*h;i++){ const bgConnected = visited[i]===1; out[i] = (!bgConnected) ? 1 : m[i]; }
  return out;
}
function refineAlphaMaskOnImageData(imgData, opts={}){
  const {mask:wmask,w,h}=imageDataToMask(imgData);
  const maxSide=Math.max(w,h);
  const r1=Math.max(1, Math.round(maxSide/400));
  const r2=Math.max(1, Math.round(maxSide/500));
  let m=wmask.slice(0);
  m=openMask(m,w,h,r1);
  m=closeMask(m,w,h,r2);
  if (opts.keepLargest) { m=keepLargestComponentOnMask(m,w,h); }
  else {
    const minArea=Math.max(16, Math.round(w*h*0.0005));
    m=removeSmallComponents(m,w,h,minArea);
  }
  m=fillHoles(m,w,h);
  applyMaskToImageData(imgData, m);
  return imgData;
}

function borderClusters(imgData, k=3){
  const w=imgData.width,h=imgData.height,d=imgData.data; const samples=[];
  function addPixel(x,y){ const i=(y*w+x)*4; const a=d[i+3]; if (a<16) return;
    samples.push([d[i],d[i+1],d[i+2]]);
  }
  for(let x=0;x<w;x++){ addPixel(x,0); addPixel(x,h-1); }
  for(let y=1;y<h-2;y++){ addPixel(0,y); addPixel(w-1,y); }
  if (samples.length===0) return [];
  const centers=[]; for(let i=0;i<k;i++){ const p=samples[(Math.random()*samples.length)|0]; centers.push([p[0],p[1],p[2]]); }
  let assign=new Int32Array(samples.length);
  function d2(a,b){ const dr=a[0]-b[0],dg=a[1]-b[1],db=a[2]-b[2]; return dr*dr+dg*dg+db*db; }
  for(let iter=0;iter<6;iter++){
    for(let i=0;i<samples.length;i++){ let best=0,bd=1e12; for(let c=0;c<k;c++){ const v=d2(samples[i],centers[c]); if(v<bd){bd=v;best=c;} } assign[i]=best; }
    const sum=Array.from({length:k},()=>[0,0,0,0]);
    for(let i=0;i<samples.length;i++){ const a=assign[i]; sum[a][0]+=samples[i][0]; sum[a][1]+=samples[i][1]; sum[a][2]+=samples[i][2]; sum[a][3]++; }
    for(let c=0;c<k;c++){ if (sum[c][3]>0){ centers[c][0]=sum[c][0]/sum[c][3]; centers[c][1]=sum[c][1]/sum[c][3]; centers[c][2]=sum[c][2]/sum[c][3]; } }
  }
  const counts=new Array(k).fill(0); for(let i=0;i<assign.length;i++) counts[assign[i]]++;
  return centers.map((c,i)=>({ r:c[0], g:c[1], b:c[2], count:counts[i] })).sort((a,b)=>b.count-a.count);
}

function removeBgToleranceOnCanvas(srcCanvas, tol=40, keepLargest=true){
  const c=document.createElement('canvas'); c.width=srcCanvas.width; c.height=srcCanvas.height;
  const cctx=c.getContext('2d'); cctx.drawImage(srcCanvas,0,0);
  const imgData=cctx.getImageData(0,0,c.width,c.height); const d=imgData.data;
  const clusters=borderClusters(imgData, 3);
  let bgLabList=null;
  if (clusters.length>0){ bgLabList=clusters.map(o=>rgb2lab(o.r,o.g,o.b)); }
  else {
    const r=d[0], g=d[1], b=d[2]; bgLabList=[rgb2lab(r,g,b)];
  }
  const labTol = Math.max(0, Math.min(80, tol*0.4));
  for(let i=0;i<c.width*c.height;i++){
    const a=d[i*4+3]; if (a<16){ d[i*4+3]=0; continue; }
    const r=d[i*4], g=d[i*4+1], b=d[i*4+2]; const lab=rgb2lab(r,g,b);
    let nearest=1e9;
    for(const bgLab of bgLabList){ const e=deltaE76(lab,bgLab); if (e<nearest) nearest=e; }
    if (nearest<=labTol) { d[i*4+3]=0; }
  }
  cctx.putImageData(refineAlphaMaskOnImageData(imgData,{keepLargest}),0,0);
  return c;
}

function removeBgMagicOnCanvas(srcCanvas, tol=40, keepLargest=true){
  const c=document.createElement('canvas'); c.width=srcCanvas.width; c.height=srcCanvas.height;
  const cctx=c.getContext('2d'); cctx.drawImage(srcCanvas,0,0);
  const imgData=cctx.getImageData(0,0,c.width,c.height); const data=imgData.data;
  const visited=new Uint8Array(c.width*c.height); const stack=[];
  const seeds=[];
  seeds.push([0,0],[c.width-1,0],[0,c.height-1],[c.width-1,c.height-1],[Math.floor(c.width/2),0],[Math.floor(c.width/2),c.height-1],[0,Math.floor(c.height/2)],[c.width-1,Math.floor(c.height/2)]);
  const clusters=borderClusters(imgData,3);
  const labClusters = clusters.length? clusters.map(o=>rgb2lab(o.r,o.g,o.b)) : null;
  const labTol = Math.max(0, Math.min(80, tol*0.4));
  function idx(x,y){ return y*c.width + x; }
  function getRGB(i){ return { r:data[i*4], g:data[i*4+1], b:data[i*4+2], a:data[i*4+3] }; }
  for (const [sx,sy] of seeds){
    const si=idx(sx,sy); const ref=getRGB(si); if (ref.a<16) continue; if (visited[si]) continue; visited[si]=1; stack.length=0; stack.push(si);
    const refLab = labClusters ? null : rgb2lab(ref.r,ref.g,ref.b);
    while(stack.length){
      const p=stack.pop(); const px=p%c.width, py=(p/c.width)|0; const pix=getRGB(p);
      let pass=false;
      if (pix.a<16) pass=true;
      else {
        if (labClusters){
          let nearest=1e9; const labp=rgb2lab(pix.r,pix.g,pix.b);
          for(const l of labClusters){ const de=deltaE76(labp,l); if (de<nearest) nearest=de; }
          pass = nearest<=labTol;
        } else {
          const de=deltaE76(rgb2lab(pix.r,pix.g,pix.b),refLab);
          pass = de<=labTol;
        }
      }
      if (pass){
        data[p*4+3]=0;
        const left=(px>0)?p-1:-1, right=(px<c.width-1)?p+1:-1, up=(py>0)?p-c.width:-1, down=(py<c.height-1)?p+c.width:-1;
        if (left>=0 && !visited[left]){ visited[left]=1; stack.push(left); }
        if (right>=0 && !visited[right]){ visited[right]=1; stack.push(right); }
        if (up>=0 && !visited[up]){ visited[up]=1; stack.push(up); }
        if (down>=0 && !visited[down]){ visited[down]=1; stack.push(down); }
      }
    }
  }
  cctx.putImageData(refineAlphaMaskOnImageData(imgData,{keepLargest}),0,0);
  return c;
}

function removeBgKMeansOnCanvas(srcCanvas, k=3, keepLargest=true){
  const maxSide=256; const scale=Math.min(1, maxSide/Math.max(srcCanvas.width,srcCanvas.height));
  const ds=document.createElement('canvas'); ds.width=Math.max(1,Math.round(srcCanvas.width*scale)); ds.height=Math.max(1,Math.round(srcCanvas.height*scale));
  const dctx=ds.getContext('2d'); dctx.drawImage(srcCanvas,0,0,ds.width,ds.height);
  const id=dctx.getImageData(0,0,ds.width,ds.height); const data=id.data; const N=ds.width*ds.height;
  const cent=[]; for(let i=0;i<k;i++){ const p=(Math.random()*N)|0; cent.push([data[p*4],data[p*4+1],data[p*4+2]]); }
  const assign=new Int32Array(N); function dist2(a,b){ const dr=a[0]-b[0],dg=a[1]-b[1],db=a[2]-b[2]; return dr*dr+dg*dg+db*db; }
  for(let it=0;it<8;it++){
    for(let i=0;i<N;i++){ const px=[data[i*4],data[i*4+1],data[i*4+2]]; let best=0,bd=1e12; for(let c=0;c<k;c++){ const d=dist2(px,cent[c]); if(d<bd){bd=d;best=c;} } assign[i]=best; }
    const sum=Array.from({length:k},()=>[0,0,0,0]);
    for(let i=0;i<N;i++){ const a=assign[i]; sum[a][0]+=data[i*4]; sum[a][1]+=data[i*4+1]; sum[a][2]+=data[i*4+2]; sum[a][3]++; }
    for(let c=0;c<k;c++){ if(sum[c][3]>0){ cent[c][0]=sum[c][0]/sum[c][3]; cent[c][1]=sum[c][1]/sum[c][3]; cent[c][2]=sum[c][2]/sum[c][3]; } }
  }
  const countBorder=new Array(k).fill(0);
  function addB(x,y){ const i=y*ds.width+x; const a=assign[i]; countBorder[a]++; }
  for(let x=0;x<ds.width;x++){ addB(x,0); addB(x,ds.height-1); }
  for(let y=1;y<ds.height-1;y++){ addB(0,y); addB(ds.width-1,y); }
  let bgLabel=0,bgCount=-1; for(let c=0;c<k;c++){ if(countBorder[c]>bgCount){bgCount=countBorder[c]; bgLabel=c;} }
  const out=document.createElement('canvas'); out.width=srcCanvas.width; out.height=srcCanvas.height;
  const octx=out.getContext('2d'); octx.drawImage(srcCanvas,0,0,out.width,out.height);
  const oid=octx.getImageData(0,0,out.width,out.height); const od=oid.data;
  for(let y=0;y<out.height;y++){ for(let x=0;x<out.width;x++){
    const i=(y*out.width+x); const r=od[i*4], g=od[i*4+1], b=od[i*4+2], a=od[i*4+3];
    if (a<16){ od[i*4+3]=0; continue; }
    let best=0,bd=1e12; for(let c=0;c<k;c++){ const d=(r-cent[c][0])**2+(g-cent[c][1])**2+(b-cent[c][2])**2; if(d<bd){bd=d;best=c;} }
    if (best===bgLabel){ od[i*4+3]=0; }
  }}
  octx.putImageData(refineAlphaMaskOnImageData(oid,{keepLargest}),0,0);
  return out;
}

let _deeplabModel=null;
async function ensureDeepLab(){
  if (_deeplabModel) return _deeplabModel;
  await loadScript('https://cdn.jsdelivr.net/npm/@tensorflow/tfjs@4.20.0/dist/tf.min.js');
  await loadScript('https://cdn.jsdelivr.net/npm/@tensorflow-models/deeplab');
  const deeplab=window.deeplab || (window.tf && window.tf.deeplab);
  _deeplabModel=await deeplab.load({ base:'pascal', quantizationBytes:2 });
  return _deeplabModel;
}
async function removeBgDeepLabOnCanvas(srcCanvas, keepLargest=true){
  const model=await ensureDeepLab();
  const res=await model.segment(srcCanvas);
  const w=res.width,h=res.height, seg=res.segmentationMap;
  const maskCanvas=document.createElement('canvas'); maskCanvas.width=w; maskCanvas.height=h;
  const mctx=maskCanvas.getContext('2d'); const mid=mctx.createImageData(w,h);
  for(let i=0;i<w*h;i++){ const v=(seg[i]===0)?0:255; mid.data[i*4+0]=255; mid.data[i*4+1]=255; mid.data[i*4+2]=255; mid.data[i*4+3]=v; }
  mctx.putImageData(mid,0,0);
  const out=document.createElement('canvas'); out.width=srcCanvas.width; out.height=srcCanvas.height;
  const octx=out.getContext('2d'); octx.clearRect(0,0,out.width,out.height); octx.drawImage(srcCanvas,0,0,out.width,out.height);
  const oid=octx.getImageData(0,0,out.width,out.height);
  const idMask=(()=>{ const tmp=document.createElement('canvas'); tmp.width=out.width; tmp.height=out.height; const tctx=tmp.getContext('2d');
    tctx.imageSmoothingEnabled=false; tctx.drawImage(maskCanvas,0,0,maskCanvas.width,maskCanvas.height,0,0,out.width,out.height); return tctx.getImageData(0,0,out.width,out.height); })();
  const d=oid.data, md=idMask.data;
  for(let i=0;i<out.width*out.height;i++){ d[i*4+3]=Math.min(d[i*4+3], md[i*4+3]); }
  octx.putImageData(refineAlphaMaskOnImageData(oid,{keepLargest}),0,0);
  return out;
}

async function applyBackgroundRemoval(){
  const method=(bgMethodSel?.value||'tolerance'); const tol=parseInt(bgTol2?.value||'40',10); const keepLargest=!!keepLargestChk?.checked;
  let srcCanvas=null, mode='plain';
  if (lastPlainImage && lastPlainImage.canvas && !lastPlainImage.mappedToGrid){ srcCanvas=lastPlainImage.canvas; mode='plain'; }
  else { srcCanvas=makeCanvasFromGrid(); mode='grid'; }
  let outCanvas=null;
  try{
    if (method==='tolerance') outCanvas=removeBgToleranceOnCanvas(srcCanvas, tol, keepLargest);
    else if (method==='magic') outCanvas=removeBgMagicOnCanvas(srcCanvas, tol, keepLargest);
    else if (method==='kmeans') outCanvas=removeBgKMeansOnCanvas(srcCanvas, 3, keepLargest);
    else if (method==='deeplab') outCanvas=await removeBgDeepLabOnCanvas(srcCanvas, keepLargest);
    else outCanvas=removeBgToleranceOnCanvas(srcCanvas, tol, keepLargest);
  }catch(e){
    alert('تعذّرت الإزالة. سيتم استخدام الطريقة السريعة.');
    outCanvas=removeBgToleranceOnCanvas(srcCanvas, tol, keepLargest);
  }
  if (mode==='plain' && lastPlainImage){
    setPlainCanvasFromCanvas(outCanvas);
  } else {
    applyCanvasBackToGrid(outCanvas);
  }
}

function restoreOriginal(){
  if (lastPlainImage && lastPlainImage.originalDataURL){
    const img=new Image(); img.onload=()=>{ const c=document.createElement('canvas'); c.width=img.width; c.height=img.height; c.getContext('2d').drawImage(img,0,0);
      lastPlainImage.canvas=c; lastPlainImage.width=img.width; lastPlainImage.height=img.height; lastPlainImage.mappedToGrid=false; lastPlainEdited=false; redraw();
    }; img.src=lastPlainImage.originalDataURL;
  } else if (pixelsBackup){ pixels=clonePixels(pixelsBackup); redraw(); }
}

applyRemoveBgBtn?.addEventListener('click', () => { applyBackgroundRemoval(); });
restoreOriginalBtn?.addEventListener('click', () => { restoreOriginal(); });

clearBtn?.addEventListener('click', () => {
  if (currentMode==='free'){ fctx.clearRect(0,0,freeCanvas.width,freeCanvas.height); freeStrokes=[]; }
  else if (currentMode === 'symmetry') {
    symmetryStrokes = [];
    currentSymmetryStroke = null;
  }
  else { pixels=makeGrid(GRID,null); pixelsBackup=clonePixels(pixels); }
  lastPlainImage=null; textObjects=[]; shapeObjects=[];
  redraw();
});
gridSlider?.addEventListener('input', e => { const v=parseInt(e.target.value||32,10); setGrid(v); });
drawModeSel?.addEventListener('change', e => {
  const mode=e.target.value; window.onDrawModeChange(mode);
  if ((mode==='free' || mode==='text' || mode==='shapes' || mode==='symmetry') && showGridCheckbox) showGridCheckbox.checked=false;
});
showGridCheckbox?.addEventListener('change', () => { window.onGridToggle?.(showGridCheckbox.checked); redraw(); });
zoomInput?.addEventListener('input', (e) => { const z=parseFloat(e.target.value); window.onZoomChange(z); if (zoomVal) zoomVal.textContent=Math.round(z*100)+'%'; });

function syncTextPreviewFromUI(){
  if (!textPreview) return;
  textPreview.text = textInput?.value ?? textPreview.text;
  textPreview.font = textFont?.value ?? textPreview.font;
  textPreview.size = parseInt(textSize?.value||textPreview.size,10);
  textPreview.bold = !!textBold?.checked;
  textPreview.italic = !!textItalic?.checked;
  textPreview.align = textAlignSel?.value || 'center';
  textPreview.fill = textFillColor?.value || textPreview.fill;
  textPreview.strokeW = parseInt(textStrokeWidth?.value || textPreview.strokeW, 10);
  textPreview.stroke = textStrokeColor?.value || textPreview.stroke;
  textPreview.shadow = !!textShadow?.checked;
  textPreview.shBlur = parseInt(textShadowBlur?.value || textPreview.shBlur,10);
  textPreview.shX = parseInt(textShadowX?.value || textPreview.shX,10);
  textPreview.shY = parseInt(textShadowY?.value || textPreview.shY,10);
  textPreview.shColor = textShadowColor?.value || textPreview.shColor;
  textPreview.as3D = !!textAs3DMesh?.checked;
}
[textInput,textFont,textSize,textBold,textItalic,textAlignSel,textFillColor,textStrokeWidth,textStrokeColor,textShadow,textShadowBlur,textShadowX,textShadowY,textShadowColor,textAs3DMesh]
  .forEach(el => el && el.addEventListener('input', ()=>{ syncTextPreviewFromUI(); redraw(); }));

clearTextPreviewBtn?.addEventListener('click', ()=>{ textPreview.text=''; redraw(); });
clearAllTextsBtn?.addEventListener('click', ()=>{ textObjects=[]; redraw(); });

applyTextBtn?.addEventListener('click', ()=>{
  syncTextPreviewFromUI();
  if (!textPreview.text) { alert('أدخل نصاً أولاً'); return; }
  const spec = JSON.parse(JSON.stringify(textPreview));
  const opts = readImageConversionOptions();
  if (currentMode==='pixel' || opts.mapToGrid){
    const off=document.createElement('canvas'); off.width=canvas.width; off.height=canvas.height;
    renderTextToContext(off, spec, 1.0);
    sampleCanvasToGrid(off, false);
  } else if (currentMode==='free'){
    renderTextToContext(freeCanvas, spec, 1.0);
  } else {
    textObjects.push(spec);
  }
  redraw();
});

let renderer, scene, camera, controls, meshGroup=null;
let useInstancing=true; let globalMaterial=null; let previewModelScale={x:1,y:1,z:1};

async function ensureImportMap(threeModuleURL){
  if (document.querySelector('script[type="importmap"][data-pixel3d]')) return;
  const map={ imports:{ "three": threeModuleURL } };
  const s=document.createElement('script'); s.type='importmap'; s.dataset.pixel3d='1'; s.textContent=JSON.stringify(map); document.head.appendChild(s);
}
async function ensureThreeAndExporters(){
  const threeModuleURL='https://cdn.jsdelivr.net/npm/three@0.156.1/build/three.module.js';
  const OrbitModuleURL='https://cdn.jsdelivr.net/npm/three@0.156.1/examples/jsm/controls/OrbitControls.js';
  const GLTFExporterURL='https://cdn.jsdelivr.net/npm/three@0.156.1/examples/jsm/exporters/GLTFExporter.js';
  const STLExporterURL='https://cdn.jsdelivr.net/npm/three@0.156.1/examples/jsm/exporters/STLExporter.js';
  try{
    await ensureImportMap(threeModuleURL);
    const threeMod=await importModule(threeModuleURL); const THREEobj=threeMod && (threeMod.default||threeMod); if(!THREEobj) throw new Error('three module empty');
    window.THREE=THREEobj;
    try{ const orbitMod=await importModule(OrbitModuleURL); const OrbitCtor=orbitMod.OrbitControls||orbitMod.default?.OrbitControls||orbitMod.default||orbitMod; window.OrbitControls=OrbitCtor; if (window.OrbitControls&&THREEobj) THREEobj.OrbitControls=window.OrbitControls; }catch(e){}
    try{ const gltfMod=await importModule(GLTFExporterURL); const GLTFCtor=gltfMod.GLTFExporter||gltfMod.default?.GLTFExporter||gltfMod.default||gltfMod; window.GLTFExporter=GLTFCtor; if (window.GLTFExporter&&THREEobj) THREEobj.GLTFExporter=window.GLTFExporter; }catch(e){}
    try{ const stlMod=await importModule(STLExporterURL); const STLctor=stlMod.STLExporter||stlMod.default?.STLExporter||stlMod.default||stlMod; window.STLExporter=STLctor; if (window.STLExporter&&THREEobj) THREEobj.STLExporter=window.STLExporter; }catch(e){}
    if (window.THREE) return;
    throw new Error('ES modules loaded but THREE missing');
  }catch(err){
    if (typeof THREE==='undefined'){ await loadScript('https://cdn.jsdelivr.net/npm/three@0.156.1/build/three.min.js'); }
    if (!THREE.OrbitControls && typeof OrbitControls==='undefined'){ await loadScript('https://cdn.jsdelivr.net/npm/three@0.156.1/examples/js/controls/OrbitControls.js'); if (typeof OrbitControls!=='undefined'){ THREE.OrbitControls=OrbitControls; window.OrbitControls=OrbitControls; } }
    if (!THREE.GLTFExporter && typeof GLTFExporter==='undefined'){ await loadScript('https://cdn.jsdelivr.net/npm/three@0.156.1/examples/js/exporters/GLTFExporter.js'); if (typeof GLTFExporter!=='undefined'){ THREE.GLTFExporter=GLTFExporter; window.GLTFExporter=GLTFExporter; } else if (THREE && THREE.GLTFExporter){ window.GLTFExporter=THREE.GLTFExporter; } }
    if (!THREE.STLExporter && typeof STLExporter==='undefined'){ await loadScript('https://cdn.jsdelivr.net/npm/three@0.156.1/examples/js/exporters/STLExporter.js'); if (typeof STLExporter!=='undefined'){ THREE.STLExporter=STLExporter; window.STLExporter=STLExporter; } else if (THREE && THREE.STLExporter){ window.STLExporter=THREE.STLExporter; } }
  }
}
function ensureThree(){
  if (renderer) return;
  const w=Math.max(320, Math.min(900, threeDiv.clientWidth||480)); const h=Math.max(240, Math.floor(w*0.75));
  const THREElib=window.THREE||THREE;
  renderer=new THREElib.WebGLRenderer({antialias:true}); renderer.setPixelRatio(Math.min(2, window.devicePixelRatio||1)); renderer.setSize(w,h);
  if ('outputColorSpace' in renderer){ if (THREElib.SRGBColorSpace!==undefined) renderer.outputColorSpace=THREElib.SRGBColorSpace; else if (THREElib.sRGBEncoding!==undefined) renderer.outputEncoding=THREElib.sRGBEncoding; }
  else if ('outputEncoding' in renderer){ renderer.outputEncoding=THREElib.sRGBEncoding ?? renderer.outputEncoding; }
  threeDiv.innerHTML=''; threeDiv.appendChild(renderer.domElement);
  scene=new THREElib.Scene(); scene.background=new THREElib.Color(0x0b1016);
  camera=new THREElib.PerspectiveCamera(45, w/h, 0.1, 2000); camera.position.set(GRID*0.8, GRID*1.1, GRID*1.6);
  const ControlsCtor=(THREElib.OrbitControls && THREElib.OrbitControls) || window.OrbitControls; controls=new ControlsCtor(camera, renderer.domElement);
  controls.target.set((GRID-1)/2,0,(GRID-1)/2); controls.update();
  const hemi=new THREElib.HemisphereLight(0xffffff,0x333f50,0.8); hemi.position.set(0,GRID*2,0); scene.add(hemi);
  const dir=new THREElib.DirectionalLight(0xffffff,0.8); dir.position.set(-GRID, GRID*2, GRID); scene.add(dir);
  animate();
}
function animate(){ requestAnimationFrame(animate); if (controls) controls.update(); if (renderer&&scene&&camera) renderer.render(scene,camera); }
function clear3D(){
  if (!meshGroup) return;
  meshGroup.traverse(o=>{ if (o.isMesh){ try{o.geometry.dispose();}catch(_){} try{ if(o.material&&o.material.dispose) o.material.dispose(); }catch(_){} } });
  try{ scene.remove(meshGroup); }catch(_){} meshGroup=null; try{ if(globalMaterial && typeof globalMaterial.dispose==='function') globalMaterial.dispose(); }catch(_){} globalMaterial=null;
  try{ if (exportBtn) exportBtn.disabled=true; }catch(_){} try{ if(!exportSTLBtn) exportSTLBtn=document.getElementById('exportSTLBtn'); }catch(_){} try{ if(exportSTLBtn) exportSTLBtn.disabled=true; }catch(_){}
}

let _fontLoader = null, _textGeometryMod = null, _loadedFont = null;
async function ensureTextDeps(){
  try{
    const FL='https://cdn.jsdelivr.net/npm/three@0.156.1/examples/jsm/loaders/FontLoader.js';
    const TG='https://cdn.jsdelivr.net/npm/three@0.156.1/examples/jsm/geometries/TextGeometry.js';
    const flMod = await importModule(FL);
    const tgMod = await importModule(TG);
    _fontLoader = flMod.FontLoader || flMod.default?.FontLoader || flMod.default || flMod;
    _textGeometryMod = tgMod.TextGeometry || tgMod.default?.TextGeometry || tgMod.default || tgMod;
  }catch(e){
    await loadScript('https://cdn.jsdelivr.net/npm/three@0.156.1/examples/js/loaders/FontLoader.js');
    await loadScript('https://cdn.jsdelivr.net/npm/three@0.156.1/examples/js/geometries/TextGeometry.js');
    _fontLoader = (THREE && THREE.FontLoader) || window.FontLoader;
    _textGeometryMod = (THREE && THREE.TextGeometry) || window.TextGeometry;
  }
  if (!_loadedFont){
    const url='https://cdn.jsdelivr.net/npm/three@0.156.1/examples/fonts/helvetiker_regular.typeface.json';
    await new Promise((res,rej)=>{
      try{
        const fl = new _fontLoader();
        fl.load(url, f=>{ _loadedFont=f; res(); }, undefined, rej);
      }catch(err){ rej(err); }
    });
  }
}

let rendererReadyOnce=false;
function composePlainWithOverlays(){
  if (!lastPlainImage || !lastPlainImage.canvas) return null;
  const src=lastPlainImage.canvas; const out=document.createElement('canvas'); out.width=src.width; out.height=src.height;
  const octx=out.getContext('2d'); octx.imageSmoothingEnabled=true; octx.clearRect(0,0,out.width,out.height);
  octx.drawImage(src,0,0,src.width,src.height);
  for(let x=0;x<GRID;x++){ for(let y=0;y<GRID;y++){
    const c=pixels[x][y]; if(!c) continue; const r=gridCellToPlainRect(x,y); if(!r) continue; octx.fillStyle=c; octx.fillRect(r.x,r.y,r.w,r.h);
  }}
  const strokesToDraw=(freeStrokes && freeStrokes.length>0)? freeStrokes.slice():[];
  if (currentStroke) strokesToDraw.push(currentStroke);
  if (strokesToDraw.length>0){
    octx.save(); octx.lineJoin='round'; octx.lineCap='round';
    for (const stroke of strokesToDraw){
      octx.beginPath(); octx.strokeStyle=stroke.color||'#000';
      const scaleX=out.width/canvas.width, scaleY=out.height/canvas.height; const lw=Math.max(1, stroke.width*4*((scaleX+scaleY)/2)); octx.lineWidth=lw;
      let moved=false; for(let i=0;i<stroke.points.length;i++){ const p=stroke.points[i]; const tx=Math.round(p.x*scaleX), ty=Math.round(p.y*scaleY);
        if (i===0) octx.moveTo(tx,ty); else octx.lineTo(tx,ty); moved=true;
      } if (moved) octx.stroke();
    }
    octx.restore();
  }
  for (const t of textObjects){
    const ts=JSON.parse(JSON.stringify(t));
    ts.x = Math.round((t.x/canvas.width)*out.width);
    ts.y = Math.round((t.y/canvas.height)*out.height);
    renderTextToContext(out, ts, 1.0);
  }
  if (currentMode==='text' && textPreview && textPreview.text){
    const tp=JSON.parse(JSON.stringify(textPreview));
    tp.x = Math.round((tp.x/canvas.width)*out.width);
    tp.y = Math.round((tp.y/canvas.height)*out.height);
    renderTextToContext(out, tp, 1.0);
  }
  return out;
}

function buildShape3D(s, previewScaleSlider, THREElib) {
  const scaleFactor = previewScaleSlider * (s.size / canvas.width) * GRID * 0.8;
  const depth = Math.max(0.1, s.depth * previewScaleSlider * 0.3);
  const color = new THREE.Color(s.color);
  const mat = new THREElib.MeshStandardMaterial({
    color: color,
    metalness: 0.15,
    roughness: 0.5,
    side: THREElib.DoubleSide
  });

  let geo = null;
  const type3D = s.type3D || 'extrude';
  if (type3D === 'sphere') {
    geo = new THREElib.SphereGeometry(scaleFactor / 2, 32, 24);
  } else if (type3D === 'box') {
    geo = new THREElib.BoxGeometry(scaleFactor, depth, scaleFactor);
  } else if (type3D === 'cylinder') {
    geo = new THREElib.CylinderGeometry(scaleFactor/2, scaleFactor/2, depth, 32);
  } else if (type3D === 'cone') {
    geo = new THREElib.ConeGeometry(scaleFactor/2, depth, 32);
  } else {
    const shape3D = createThreeShape(s.shape, scaleFactor);
    const opts = { depth: depth, bevelEnabled: !!s.bevel };
    if (s.bevel) {
      opts.bevelThickness = Math.max(0.02, depth * 0.15);
      opts.bevelSize = Math.max(0.02, scaleFactor * 0.05);
      opts.bevelSegments = 2;
    }
    geo = new THREElib.ExtrudeGeometry(shape3D, opts);
  }

  if (!geo) return null;

  const mesh = new THREElib.Mesh(geo, mat);

  const nx = (s.x / canvas.width) * (GRID - 1) * previewScaleSlider;
  const nz = (s.y / canvas.height) * (GRID - 1) * previewScaleSlider;
  const center = (GRID - 1) * previewScaleSlider / 2;

  mesh.rotation.y = -(s.rotation || 0);

  if (type3D === 'extrude') {
    mesh.rotation.x = -Math.PI / 2;
    mesh.position.set(nx - center, depth / 2, nz - center);
  } else if (type3D === 'sphere') {
    mesh.position.set(nx - center, scaleFactor / 2, nz - center);
  } else {
    mesh.position.set(nx - center, depth / 2, nz - center);
  }

  return mesh;
}

// Convert symmetry strokes to 3D tubes
function buildSymmetry3D(previewScaleSlider, THREElib, group) {
  if (symmetryStrokes.length === 0) return;
  
  const opts = getSymmetryOptions();
  const centerX = canvas.width / 2;
  const centerY = canvas.height / 2;
  const center3D = (GRID - 1) * previewScaleSlider / 2;
  
  for (const stroke of symmetryStrokes) {
    if (!stroke.points || stroke.points.length < 2) continue;
    
    // Get symmetric points for each point in the stroke
    for (let colorIndex = 0; colorIndex < (opts.colorRotation ? opts.axes : 1); colorIndex++) {
      const points3D = [];
      
      for (const p of stroke.points) {
        const symmetricPoints = applySymmetryToPoint(p.x, p.y, centerX, centerY, opts, 0);
        const sp = symmetricPoints[colorIndex] || symmetricPoints[0];
        
        const nx = (sp.x / canvas.width) * (GRID - 1);
        const nz = (sp.y / canvas.height) * (GRID - 1);
        const vx = nx * previewScaleSlider - center3D;
        const vz = nz * previewScaleSlider - center3D;
        
        points3D.push(new THREElib.Vector3(vx, 0, vz));
      }
      
      if (points3D.length < 2) continue;
      
      const curve = new THREElib.CatmullRomCurve3(points3D, false, 'catmullrom', 0.5);
      const approxLen = curve.getLength();
      const tubularSegments = Math.max(8, Math.min(256, Math.round(approxLen * 2)));
      const tubeRadius = Math.max(0.05, stroke.width * 0.08) * previewScaleSlider;
      const radialSegments = 8;
      
      const geo = new THREElib.TubeGeometry(curve, tubularSegments, tubeRadius, radialSegments, false);
      
      const color = opts.colorRotation ? 
        getRainbowColor(colorIndex, opts.axes) : 
        stroke.color;
      
      const mat = new THREElib.MeshStandardMaterial({
        color: new THREElib.Color(color),
        metalness: 0.1,
        roughness: 0.6
      });
      
      const mesh = new THREElib.Mesh(geo, mat);
      group.add(mesh);
    }
  }
}

async function build3D(){
  try{ buildBtn.disabled=true; exportBtn.disabled=true; if(!exportSTLBtn) exportSTLBtn=document.getElementById('exportSTLBtn'); if (exportSTLBtn) exportSTLBtn.disabled=true; await ensureThreeAndExporters(); ensureThree(); }
  catch(err){ buildBtn.disabled=false; return; }
  clear3D(); showProgress(true); setProgress(0,''); spinner?.classList.remove('hidden');
  const previewScaleSlider=Math.max(0.5, parseFloat(scaleSlider?.value||1)); const group=new THREE.Group(); const opts=readImageConversionOptions();

  const hmOpts = getHeightMapOptions();
  function getHeightMultiplier(color) {
    if (!hmOpts.enabled) return 1;
    let brightness = getBrightness(color);
    if (hmOpts.invert) brightness = 1 - brightness;
    return 1 + brightness * hmOpts.scale;
  }
  function getMaterialColor(color) {
    if (hmOpts.enabled && hmOpts.onlyHeight) return '#ffffff';
    return color;
  }

  const scOpts = getSpaceSculptOptions();
  const THREElib = window.THREE || THREE;

  if (lastPlainImage && lastPlainImage.canvas){
    try{
      const composed=composePlainWithOverlays() || lastPlainImage.canvas;
      if (opts.mapToGrid){ sampleCanvasToGrid(composed,false); lastPlainImage.mappedToGrid=true; }
      const tex=new THREElib.CanvasTexture(composed); tex.flipY=false; tex.needsUpdate=true;
      const aspect=composed.width/composed.height; const planeHeight=previewScaleSlider*GRID; const planeWidth=planeHeight*aspect;
      const geo=new THREElib.PlaneGeometry(planeWidth, planeHeight);
      const matOpts={ side:THREElib.DoubleSide, transparent:true };
      if (opts.embedTexture){ matOpts.map=tex; } else { matOpts.color=0xffffff; }
      const mat=new THREElib.MeshStandardMaterial(matOpts);
      const plane=new THREElib.Mesh(geo,mat); plane.rotation.x=-Math.PI/2; plane.position.set((GRID-1)/2 - (planeWidth/2), 0.01, (GRID-1)/2 - (planeHeight/2));
      group.add(plane);
    }catch(e){}
  }

  if (freeStrokes.length>0){
    const center=(GRID-1)*previewScaleSlider/2;
    let strokeIndex=0;
    const totalStrokes = freeStrokes.length;
    for(const stroke of freeStrokes){
      strokeIndex++;
      let tubeColor = stroke.color || '#000';
      if (scOpts.enabled && scOpts.rainbow) {
        const hue = ((strokeIndex - 1) / Math.max(1, totalStrokes)) * 360;
        tubeColor = hsvToHex(hue, 0.9, 1.0);
      }
      const zIncrement = scOpts.enabled ? (strokeIndex - 1) * scOpts.autoZ : 0;
      const baseZ = scOpts.enabled ? scOpts.zOffset : 0;
      const totalZ = baseZ + zIncrement;
      const pts3=stroke.points.map(p=>{
        const nx=(p.x/canvas.width)*(GRID-1);
        const ny=(p.y/canvas.height)*(GRID-1);
        const vx=nx*previewScaleSlider-center;
        const vz=ny*previewScaleSlider-center;
        const vy = scOpts.enabled ? totalZ : 0;
        return new THREElib.Vector3(vx, vy, vz);
      });
      const tubeRadius = scOpts.enabled
        ? scOpts.radius * previewScaleSlider * 0.5
        : Math.max(0.03, stroke.width * 0.06) * previewScaleSlider;
      const matOpts3d = {
        color: new THREElib.Color(tubeColor),
        metalness: scOpts.enabled && scOpts.glow ? 0.4 : 0.05,
        roughness: scOpts.enabled && scOpts.glow ? 0.3 : 0.6,
      };
      if (scOpts.enabled && scOpts.glow) {
        matOpts3d.emissive = new THREElib.Color(tubeColor);
        matOpts3d.emissiveIntensity = 0.6;
      }
      const mat = new THREElib.MeshStandardMaterial(matOpts3d);
      if (pts3.length<=2){
        const p=pts3[0]||pts3[pts3.length-1];
        const sph=new THREElib.Mesh(new THREElib.SphereGeometry(tubeRadius * 1.5, 16, 12), mat);
        sph.position.copy(p||new THREElib.Vector3(0, totalZ, 0));
        group.add(sph);
      } else {
        const curve=new THREElib.CatmullRomCurve3(pts3, false, 'catmullrom', 0.5);
        const approxLen=curve.getLength();
        const tubularSegments=Math.max(8, Math.min(512, Math.round(approxLen*3)));
        const radialSegments=scOpts.enabled ? 12 : 8;
        const geo=new THREElib.TubeGeometry(curve, tubularSegments, tubeRadius, radialSegments, false);
        const mesh=new THREElib.Mesh(geo,mat);
        group.add(mesh);
      }
      if (strokeIndex%2===0 || strokeIndex===totalStrokes){
        setProgress(Math.round((strokeIndex/totalStrokes)*100),'');
        await nextFrame();
      }
    }
  }

  // Build symmetry strokes in 3D
  buildSymmetry3D(previewScaleSlider, THREElib, group);

  const buckets=new Map(); let total=0;
  for(let y=0;y<GRID;y++) for(let x=0;x<GRID;x++){ const col=pixels[x][y]; if(col){ total++; if(!buckets.has(col)) buckets.set(col,[]); buckets.get(col).push({x,y}); } }
  if (total>0){
    useInstancing=total>200;
    let built=0; const center=(GRID-1)*previewScaleSlider/2; const PER_COLOR=(document.getElementById('perColorMaterial')?.checked ?? true);
    if (!PER_COLOR){ if(!globalMaterial){ globalMaterial=new THREElib.MeshStandardMaterial({ color:0xffffff, metalness:0.02, roughness:0.7 }); globalMaterial.vertexColors=false; globalMaterial.needsUpdate=true; } }
    if (useInstancing){
      for (const [color,arr] of buckets.entries()){
        const heightMultiplier = getHeightMultiplier(color);
        const matColor = getMaterialColor(color);
        let mat; if (PER_COLOR) mat=new THREElib.MeshStandardMaterial({ color:new THREElib.Color(matColor), metalness:0.02, roughness:0.7 }); else mat=globalMaterial;
        const geo=new THREElib.BoxGeometry(previewScaleSlider, previewScaleSlider, previewScaleSlider);
        const inst=new THREElib.InstancedMesh(geo, mat, arr.length); inst.instanceMatrix.setUsage(THREElib.DynamicDrawUsage);
        const dummy=new THREElib.Object3D();
        for(let i=0;i<arr.length;i++){ const p=arr[i];
          const boxHeight = previewScaleSlider * heightMultiplier;
          dummy.position.set(p.x*previewScaleSlider - center, boxHeight / 2, p.y*previewScaleSlider - center);
          if (hmOpts.enabled) {
            dummy.scale.set(1, heightMultiplier, 1);
          } else {
            dummy.scale.set(1, 1, 1);
          }
          dummy.updateMatrix(); inst.setMatrixAt(i, dummy.matrix);
          built++; if (built%200===0){ setProgress(Math.round((built/total)*100),''); await nextFrame(); }
        }
        inst.instanceMatrix.needsUpdate=true; group.add(inst); await nextFrame();
      }
    } else {
      for (const [color,arr] of buckets.entries()){
        const heightMultiplier = getHeightMultiplier(color);
        const matColor = getMaterialColor(color);
        let mat; if (PER_COLOR) mat=new THREElib.MeshStandardMaterial({ color:new THREElib.Color(matColor), metalness:0.02, roughness:0.7 }); else mat=globalMaterial;
        const boxHeight = previewScaleSlider * heightMultiplier;
        const geo=new THREElib.BoxGeometry(previewScaleSlider, boxHeight, previewScaleSlider);
        for(let i=0;i<arr.length;i++){ const p=arr[i]; const m=new THREElib.Mesh(geo.clone(), mat);
          m.position.set(p.x*previewScaleSlider - center, boxHeight / 2, p.y*previewScaleSlider - center); group.add(m);
          built++; if (built%200===0){ setProgress(Math.round((built/total)*100),''); await nextFrame(); }
        } await nextFrame();
      }
    }
  }

  if (shapeObjects.length > 0) {
    const totalShapes = shapeObjects.length;
    let builtShapes = 0;
    for (const s of shapeObjects) {
      try {
        const mesh = buildShape3D(s, previewScaleSlider, THREElib);
        if (mesh) group.add(mesh);
      } catch(e) { console.warn('Shape 3D failed', e, s); }
      builtShapes++;
      if (builtShapes % 2 === 0 || builtShapes === totalShapes) {
        setProgress(Math.round((builtShapes / totalShapes) * 100), '');
        await nextFrame();
      }
    }
  }

  const texts3d = textObjects.filter(t=>t.as3D);
  if (currentMode==='text' && textPreview && textPreview.text && textPreview.as3D) texts3d.push(JSON.parse(JSON.stringify(textPreview)));
  if (texts3d.length>0){
    try{
      await ensureTextDeps();
      const center=(GRID-1)*previewScaleSlider/2;
      for (const t of texts3d){
        const nx=(t.x/canvas.width)*(GRID-1)*previewScaleSlider - center;
        const nz=(t.y/canvas.height)*(GRID-1)*previewScaleSlider - center;
        const size3d = Math.max(0.5, (t.size/canvas.height)*(GRID)*previewScaleSlider*0.5);
        const depth = Math.max(0.1, size3d*0.2);
        const geo = new _textGeometryMod(t.text || '', {
          font: _loadedFont,
          size: size3d,
          height: depth,
          curveSegments: 6,
          bevelEnabled: true,
          bevelThickness: Math.max(0.02, depth*0.25),
          bevelSize: Math.max(0.02, size3d*0.08),
          bevelSegments: 2
        });
        geo.computeBoundingBox && geo.computeBoundingBox();
        let shiftX=0;
        if (t.align==='center' && geo.boundingBox){ shiftX = -0.5*(geo.boundingBox.max.x-geo.boundingBox.min.x); }
        else if (t.align==='right' && geo.boundingBox){ shiftX = -1*(geo.boundingBox.max.x-geo.boundingBox.min.x); }
        const mat = new THREElib.MeshStandardMaterial({ color: new THREElib.Color(t.fill||'#ffffff'), metalness:0.15, roughness:0.45 });
        const mesh = new THREElib.Mesh(geo, mat);
        mesh.position.set(nx + shiftX, depth/2, nz);
        if ((t.strokeW|0)>0){
          const mat2 = new THREElib.MeshStandardMaterial({ color:new THREElib.Color(t.stroke||'#000000'), metalness:0.05, roughness:0.8 });
          const mesh2 = new THREElib.Mesh(geo.clone(), mat2);
          mesh2.scale.set(1.02,1.02,1.02);
          mesh2.position.set(nx + shiftX, depth/2, nz);
          group.add(mesh2);
        }
        group.add(mesh);
      }
    }catch(e){ console.warn('Text 3D failed', e); }
  }

  meshGroup=group; scene.add(meshGroup);
  meshGroup.scale.set(previewModelScale.x, previewModelScale.y, previewModelScale.z);
  if (controls){ controls.target.set(0,0,0); controls.update(); }
  spinner?.classList.add('hidden'); showProgress(false); exportBtn.disabled=false; if(!exportSTLBtn) exportSTLBtn=document.getElementById('exportSTLBtn'); if (exportSTLBtn) exportSTLBtn.disabled=(document.getElementById('exportSTL')?.checked===false);
  buildBtn.disabled=false;
}

function makeCanvasFromGrid(){
  const off=document.createElement('canvas'); off.width=canvas.width; off.height=canvas.height; const octx=off.getContext('2d');
  octx.imageSmoothingEnabled=false; octx.clearRect(0,0,off.width,off.height);
  const scale=off.width/GRID;
  for(let x=0;x<GRID;x++) for(let y=0;y<GRID;y++){ const c=pixels[x][y]; if(!c) continue; octx.fillStyle=c; octx.fillRect(x*scale,y*scale,Math.ceil(scale),Math.ceil(scale)); }
  return off;
}
function applyCanvasBackToGrid(srcCanvas){
  sampleCanvasToGrid(srcCanvas, false); pixelsBackup=clonePixels(pixels); redraw();
}
function setPlainCanvasFromCanvas(cnv){
  if (!lastPlainImage) lastPlainImage={};
  lastPlainImage.canvas=cnv; lastPlainImage.width=cnv.width; lastPlainImage.height=cnv.height; lastPlainImage.mappedToGrid=false; redraw();
}
function getExportScaleInMeters(){
  const sfEl=document.getElementById('exportScaleFactor'); const unitEl=document.getElementById('exportScaleUnit');
  let val=null, unit=null; if (sfEl){ val=parseFloat(sfEl.value); unit=(unitEl?.value||'mm'); } else { const legacy=document.getElementById('stlScale'); val=legacy?parseFloat(legacy.value):1.0; unit='mm'; }
  if(!isFinite(val)||val<=0) val=1.0; const unitToMeters={mm:0.001, cm:0.01, m:1.0}; const um=unitToMeters[unit]??0.001; return val*um;
}
function expandInstancedMeshesToGroup(srcGroup){
  const out=new THREE.Group(); srcGroup.updateWorldMatrix(true,true);
  srcGroup.traverse((child)=>{
    if (child.isInstancedMesh){
      const count=child.count; const srcGeo=child.geometry; const srcMat=child.material; const dummyMatrix=new THREE.Matrix4();
      for(let i=0;i<count;i++){ child.getMatrixAt(i,dummyMatrix); const worldMat=new THREE.Matrix4(); worldMat.multiplyMatrices(child.matrixWorld, dummyMatrix);
        const g=srcGeo.clone(); g.applyMatrix4(worldMat);
        const matClone=Array.isArray(srcMat)?srcMat.map(x=>x.clone()):(srcMat?srcMat.clone():new THREE.MeshStandardMaterial());
        const m=new THREE.Mesh(g, matClone); m.matrixAutoUpdate=false; m.matrix.identity(); out.add(m);
      }
    } else if (child.isMesh){
      const g=child.geometry.clone(); const wm=child.matrixWorld.clone(); g.applyMatrix4(wm);
      const mat=Array.isArray(child.material)?child.material.map(x=>x.clone()):(child.material?child.material.clone():new THREE.MeshStandardMaterial());
      const m=new THREE.Mesh(g, mat); m.matrixAutoUpdate=false; m.matrix.identity(); out.add(m);
    }
  });
  return out;
}
function prepareMeshGroupForExport(scaleMeters=1.0, flipYZ=false){
  const tmp=meshGroup.clone(true); tmp.updateWorldMatrix(true,true); tmp.scale.set(scaleMeters,scaleMeters,scaleMeters); tmp.updateWorldMatrix(true,true);
  const prepared=expandInstancedMeshesToGroup(tmp);
  if (flipYZ){
    const swap=new THREE.Matrix4().set(1,0,0,0, 0,0,1,0, 0,1,0,0, 0,0,0,1);
    prepared.traverse((m)=>{ if (m.isMesh && m.geometry){ try{ m.geometry.applyMatrix4(swap); if (typeof m.geometry.computeVertexNormals==='function') m.geometry.computeVertexNormals(); }catch(e){} } });
  }
  return prepared;
}

function exportGLB(){
  if (!meshGroup){ alert('حوّل إلى 3D أولاً'); return; }
  const binaryPref=(document.getElementById('exportBinary')?.checked ?? true);
  const candidates=[ (typeof THREE!=='undefined' && THREE.GLTFExporter)||null, (window&&window.GLTFExporter)||null, (typeof GLTFExporter!=='undefined'?GLTFExporter:null) ].filter(Boolean);
  const ExportCtorCandidate=candidates.length?candidates[0]:null;
  const flipYZ=(document.getElementById('flipYZ')?.checked ?? false); const scaleMeters=getExportScaleInMeters();
  const attempt=(CtorOrModule)=>{
    let Ctor=null;
    if (typeof CtorOrModule==='function') Ctor=CtorOrModule;
    else if (CtorOrModule && typeof CtorOrModule.GLTFExporter==='function') Ctor=CtorOrModule.GLTFExporter;
    else if (CtorOrModule && typeof CtorOrModule.default==='function') Ctor=CtorOrModule.default;
    else if (CtorOrModule && typeof CtorOrModule.default?.GLTFExporter==='function') Ctor=CtorOrModule.default.GLTFExporter;
    else if (window && typeof window.GLTFExporter==='function') Ctor=window.GLTFExporter;
    if (!Ctor){ alert('تعذّر التصدير'); return; }
    let exporter; try{ exporter=new Ctor(); }catch(e){ if (typeof Ctor.parse==='function') exporter=Ctor; else { alert('تعذّر التصدير'); return; } }
    const prepared=prepareMeshGroupForExport(scaleMeters, flipYZ);
    const options={ binary:Boolean(binaryPref), trs:false, onlyVisible:false, truncateDrawRange:true, embedImages:true };
    new Promise((resolve,reject)=>{ try{
      if (typeof exporter.parse==='function') exporter.parse(prepared, resolve, reject, options);
      else if (typeof Ctor.parse==='function') Ctor.parse(prepared, resolve, reject, options);
      else reject(new Error('No parse'));
    }catch(e){ reject(e); } }).then((result)=>{
      try{
        if (options.binary && result instanceof ArrayBuffer){ const blob=new Blob([result],{type:'model/gltf-binary'}); saveBlob(blob,'pixel3d.glb'); }
        else if (options.binary && result.buffer && result.byteLength){ const ab=result.buffer||result; const blob=new Blob([ab],{type:'model/gltf-binary'}); saveBlob(blob,'pixel3d.glb'); }
        else { const text=(typeof result==='string')?result:JSON.stringify(result,null,2); const blob=new Blob([text],{type:'application/json'}); saveBlob(blob,'pixel3d.gltf'); }
      }catch(ex){ alert('خطأ في التصدير'); }
    }).catch(err=>{ alert('خطأ في التصدير'); });
  };
  if (!ExportCtorCandidate){
    loadScript('https://cdn.jsdelivr.net/npm/three@0.156.1/examples/js/exporters/GLTFExporter.js').then(()=> {
      const C2=(typeof THREE!=='undefined' && THREE.GLTFExporter) || window.GLTFExporter || (typeof GLTFExporter!=='undefined'?GLTFExporter:null);
      if (!C2){ alert('غير متاح'); return; } attempt(C2);
    }).catch(()=> alert('غير متاح'));
  } else attempt(ExportCtorCandidate);
}

async function exportSTL(opts={}){
  if (!meshGroup){ alert('حوّل إلى 3D أولاً'); return; }
  const doSTL=(document.getElementById('exportSTL')?.checked ?? true); if (!doSTL){ alert('فعّل STL'); return; }
  const fmt=opts.format || (document.getElementById('stlFormat')?.value || 'binary');
  let scaleMeters=null; if (typeof opts.scaleMeters==='number') scaleMeters=opts.scaleMeters; else scaleMeters=getExportScaleInMeters();
  const flipYZ=(document.getElementById('flipYZ')?.checked ?? false);
  try{ await ensureThreeAndExporters(); }catch(e){}
  const candidates=[ (typeof THREE!=='undefined' && THREE.STLExporter)||null, (window && window.STLExporter)||null, (typeof STLExporter!=='undefined'?STLExporter:null) ].filter(Boolean);
  let ExportCtorCandidate=candidates.length?candidates[0]:null;
  if (!ExportCtorCandidate){
    try{ const STLExporterURL='https://cdn.jsdelivr.net/npm/three@0.156.1/examples/jsm/exporters/STLExporter.js';
      const stlMod=await importModule(STLExporterURL); const STLctor=stlMod.STLExporter||stlMod.default?.STLExporter||stlMod.default||stlMod; if (STLctor){ window.STLExporter=STLctor; ExportCtorCandidate=STLctor; }
    }catch(e){}
  }
  const attempt=(CtorOrModule)=>{
    let Ctor=null;
    if (typeof CtorOrModule==='function') Ctor=CtorOrModule;
    else if (CtorOrModule && typeof CtorOrModule.STLExporter==='function') Ctor=CtorOrModule.STLExporter;
    else if (CtorOrModule && typeof CtorOrModule.default==='function') Ctor=CtorOrModule.default;
    else if (CtorOrModule && typeof CtorOrModule.default?.STLExporter==='function') Ctor=CtorOrModule.default.STLExporter;
    else if (window && typeof window.STLExporter==='function') Ctor=window.STLExporter;
    if (!Ctor){ alert('تعذّر STL'); return; }
    let exporter; try{ exporter=new Ctor(); }catch(e){ if (typeof Ctor.parse==='function') exporter=Ctor; else { alert('تعذّر STL'); return; } }
    try{
      const prepared=prepareMeshGroupForExport(scaleMeters, flipYZ);
      const options={ binary:(fmt==='binary') };
      let parseResult;
      try{
        if (typeof exporter.parse==='function') parseResult=exporter.parse(prepared, options);
        else if (typeof Ctor.parse==='function') parseResult=Ctor.parse(prepared, options);
        else throw new Error('No parse');
      }catch(syncErr){
        parseResult=new Promise((resolve,reject)=>{ try{
          if (typeof exporter.parse==='function') exporter.parse(prepared, (res)=>resolve(res), (err)=>reject(err), options);
          else if (typeof Ctor.parse==='function') Ctor.parse(prepared, (res)=>resolve(res), (err)=>reject(err), options);
          else reject(new Error('No callback parse'));
        }catch(ex){ reject(ex); }});
      }
      Promise.resolve(parseResult).then((res)=>{
        try{
          if (res instanceof ArrayBuffer || (res && res.buffer && res.byteLength)){ const ab=(res instanceof ArrayBuffer)?res:(res.buffer||res); const blob=new Blob([ab],{type:'application/octet-stream'}); saveBlob(blob,'model.stl'); }
          else { const text=(typeof res==='string')?res:JSON.stringify(res); const blob=new Blob([text],{type:'text/plain'}); saveBlob(blob,'model.stl'); }
        }catch(ex){ alert('خطأ تصدير STL'); }
      }).catch(err=>{ alert('فشل تصدير STL'); });
    }catch(ex){ alert('خطأ STL'); }
  };
  if (!ExportCtorCandidate){
    loadScript('https://cdn.jsdelivr.net/npm/three@0.156.1/examples/js/exporters/STLExporter.js').then(()=>{
      const C2=(typeof THREE!=='undefined' && THREE.STLExporter) || window.STLExporter || (typeof STLExporter!=='undefined'?STLExporter:null);
      if (!C2){ alert('غير متاح'); return; } attempt(C2);
    }).catch(()=> alert('غير متاح'));
  } else attempt(ExportCtorCandidate);
}

function exportPNG(opts={}){
  try{
    const preferName=(opts.filename||'pixel3d.png'); if (!canvas) return;
    const optsUI=readImageConversionOptions();
    if (lastPlainImage && !lastPlainImage.mappedToGrid && optsUI.embedTexture && lastPlainImage.dataURL){
      try{ const blob=dataURLToBlob(lastPlainImage.dataURL); saveBlob(blob,(opts.filename || `pixel3d_original_${lastPlainImage.width}x${lastPlainImage.height}.png`)); return; }catch(ex){}
    }
    if (currentMode==='pixel'){
      const defaultScale=Math.max(1, Math.floor((canvas.width||512)/Math.max(1,GRID)));
      const scale=(typeof opts.scale==='number' && opts.scale>0)? Math.max(1, Math.floor(opts.scale)) : defaultScale;
      const w=GRID*scale, h=GRID*scale; const off=document.createElement('canvas'); off.width=w; off.height=h; const octx=off.getContext('2d');
      octx.imageSmoothingEnabled=false; octx.clearRect(0,0,w,h);
      for(let x=0;x<GRID;x++){ for(let y=0;y<GRID;y++){ const c=pixels[x][y]; if(!c) continue; octx.fillStyle=c; octx.fillRect(x*scale,y*scale,scale,scale); } }
      const done = (blob)=>{ if(!blob) return; saveBlob(blob, preferName); };
      if (off.toBlob){ off.toBlob(done, 'image/png'); }
      else { const data=off.toDataURL('image/png'); const blob=dataURLToBlob(data); done(blob); }
    } else {
      const scale=(typeof opts.scale==='number' && opts.scale>0)? opts.scale : 1;
      const w=Math.max(1, Math.round((canvas.width||512)*scale)); const h=Math.max(1, Math.round((canvas.height||512)*scale));
      const off=document.createElement('canvas'); off.width=w; off.height=h; const octx=off.getContext('2d'); octx.imageSmoothingEnabled=false; octx.clearRect(0,0,w,h); octx.drawImage(canvas,0,0,w,h);
      const done = (blob)=>{ if(!blob) return; saveBlob(blob, preferName); };
      if (off.toBlob){ off.toBlob(done, 'image/png'); }
      else { const data=off.toDataURL('image/png'); const blob=dataURLToBlob(data); done(blob); }
    }
  }catch(e){ alert('خطأ أثناء تصدير PNG'); }
}
function dataURLToBlob(dataURL){
  const parts=dataURL.split(','); const meta=parts[0]; const bin=atob(parts[1]); const mime=meta.match(/:(.*?);/)[1]; const arr=new Uint8Array(bin.length); for(let i=0;i<bin.length;i++) arr[i]=bin.charCodeAt(i); return new Blob([arr],{type:mime});
}

function saveBlob(blob,name){ const a=document.createElement('a'); a.href=URL.createObjectURL(blob); a.download=name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(()=>URL.revokeObjectURL(a.href),5000); }
function nextFrame(){ return new Promise(r=>requestAnimationFrame(r)); }
function showProgress(v){ if (!progress) return; progress.style.display=v?'block':'none'; }
function setProgress(p,label=''){ if(!bar||!progressLabel) return; bar.style.width=Math.min(100,Math.max(0,p))+'%'; progressLabel.textContent=(label||(p+'%')); progress.setAttribute('aria-valuenow', String(p)); if (label) progress.setAttribute('data-label', label); }

const exportPNGBtn=document.getElementById('exportPNG');
buildBtn?.addEventListener('click', () => build3D().catch(()=>{}));
exportBtn?.addEventListener('click', exportGLB);
if (!exportSTLBtn) exportSTLBtn=document.getElementById('exportSTLBtn');
exportSTLBtn?.addEventListener('click', () => { exportSTL(); });
exportPNGBtn?.addEventListener('click', () => exportPNG({}));

document.addEventListener('exportSTLRequested', (ev) => {
  const d=ev.detail||{};
  if (d && (d.format || d.scaleFactor || d.unit || ('flipYZ' in d))) {
    let scaleMeters=null;
    if (typeof d.scaleFactor==='number' && d.scaleFactor>0){ const unitToMeters={mm:0.001, cm:0.01, m:1.0}; const um=unitToMeters[(d.unit||'mm')]??0.001; scaleMeters=d.scaleFactor*um; }
    exportSTL({ format:d.format||undefined, scaleMeters });
  } else exportSTL();
});

document.addEventListener('exportPNGClicked', () => {
  exportPNG({});
});

document.addEventListener('applyScaleRequested', (ev) => {
  const d = ev.detail || {};
  previewModelScale = {
    x: (typeof d.modelScaleX === 'number' && d.modelScaleX > 0) ? d.modelScaleX : 1,
    y: (typeof d.modelScaleY === 'number' && d.modelScaleY > 0) ? d.modelScaleY : 1,
    z: (typeof d.modelScaleZ === 'number' && d.modelScaleZ > 0) ? d.modelScaleZ : 1,
  };
  if (meshGroup) {
    meshGroup.scale.set(previewModelScale.x, previewModelScale.y, previewModelScale.z);
  }
});

let _autoRot=false;
autoRotateBtn?.addEventListener('click', ()=>{
  _autoRot = !_autoRot;
  if (controls){ controls.autoRotate = _autoRot; controls.autoRotateSpeed = 1.2; }
});
resetCamBtn?.addEventListener('click', ()=>{
  if (!camera || !controls) return;
  camera.position.set(GRID*0.8, GRID*1.1, GRID*1.6);
  controls.target.set(0,0,0);
  controls.update();
});
themeToggle?.addEventListener('click', ()=> document.body.classList.toggle('light'));

redraw();
"""

@app.route("/")
def index():
    html = render_template_string(INDEX_HTML)
    resp = Response(html, mimetype="text/html; charset=utf-8")
    resp.headers["Content-Language"] = "ar"
    return resp

@app.route("/static/css/style.css")
def style():
    resp = Response(STYLE_CSS, mimetype="text/css; charset=utf-8")
    resp.headers["Content-Language"] = "ar"
    return resp

@app.route("/static/js/app.js")
def app_js():
    resp = Response(APP_JS, mimetype="application/javascript; charset=utf-8")
    resp.headers["Content-Language"] = "ar"
    return resp

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=True)

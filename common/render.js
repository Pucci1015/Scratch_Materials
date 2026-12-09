// pre.blocks に書いたブロックを、Scratch 3 の見た目（日本語）で描画する
(function () {
  var s = parseFloat(document.body.dataset.scale || '0.8');
  var opt = function (k) { return { style: 'scratch3', languages: ['en', 'ja'], scale: k }; };
  scratchblocks.renderMatching('pre.blocks:not(.hintb)', opt(s));
  scratchblocks.renderMatching('pre.hintb', opt(s * 0.85));
  // 枠からはみ出さないように、横幅を枠に合わせて縮める（縦横比はそのまま）
  document.querySelectorAll('.scratchblocks svg').forEach(function (g) {
    var w = parseFloat(g.getAttribute('width')), h = parseFloat(g.getAttribute('height'));
    if (!w || !h) return;
    if (!g.getAttribute('viewBox')) g.setAttribute('viewBox', '0 0 ' + w + ' ' + h);
    g.style.width = w + 'px'; g.style.maxWidth = '100%'; g.style.height = 'auto';
    // 印刷のとき、1ページ（1段）に入らない長いスクリプトは縮める
    var maxH = 800;
    g.style.setProperty('--pw', (h > maxH ? w * maxH / h : w) + 'px');
  });
  // 画像の横に収まらない広いブロックは、画像の下（横いっぱい）へ移す
  document.querySelectorAll('.sg').forEach(function (sg) {
    var sl = sg.querySelector('.sl'); if (!sl) return;
    var room = sl.clientWidth, after = sg;
    sl.querySelectorAll(':scope > .blk, :scope > .hint').forEach(function (b) {
      var wide = false;
      b.querySelectorAll('.scratchblocks svg').forEach(function (g) { if (parseFloat(g.style.width) > room - 30) wide = true; });
      if (wide) { after.parentNode.insertBefore(b, after.nextSibling); after = b; }
    });
  });
})();

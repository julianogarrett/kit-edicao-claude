// colocar_plano.jsx: coloca no Premiere um plano de cobertura gerado por plano.py
//
// Uso (execute_extendscript do MCP Bridge, UMA chamada por vez):
//   $.evalFile('~/.claude/skills/premiere-base/scripts/lib.jsx');
//   $.evalFile('<pasta>/plano_config.jsx');           // CFG, PLANOS, MARCAS
//   $.evalFile('~/.claude/skills/montagem-cobertura/scripts/colocar_plano.jsx');
//   return importar();      // 1a chamada: importa o que falta no bin CFG.bin
//   return colocar();       // 2a chamada (depois do import terminar): coloca
//   return conferir();      // lista a faixa e acusa vao, lasca e escala
//
// Regras que este script segue (aprendidas na marra):
// - item achado pelo CAMINHO da midia (getMediaPath), nunca pelo nome: nomes de
//   camera se repetem entre dias (C6231 do dia 1 e do dia 2).
// - cada clipe entra inteiro com in/out (place da lib), nunca subclipe; foto
//   tambem leva in/out, senao entra com a duracao padrao e apaga a faixa.
// - coloca direto na posicao final, em ordem; nao monta no fim e move.
// - faixas de audio em CFG.travar ficam trancadas (setLocked(1)) durante a
//   colocacao e sao destrancadas no fim; a musica nunca e tocada.
// - com CFG.semAudio o audio dos takes sai, mas SO dentro da janela de tempo do
//   plano e SO dos arquivos do plano.
// - nao salva o projeto.

function _seq() {
  var s = null;
  if (CFG.sequencia) s = getSeqByName(CFG.sequencia);
  if (!s) s = app.project.activeSequence;
  return s;
}

function _norm(p) { return String(p).replace(/\\/g, '/').toLowerCase(); }

function _mapaMidia(bin) {
  var m = {};
  function rec(par) {
    for (var i = 0; i < par.children.numItems; i++) {
      var c = par.children[i];
      if (c.type == 2) { rec(c); continue; }
      try { var mp = c.getMediaPath(); if (mp) m[_norm(mp)] = c; } catch (e) {}
    }
  }
  rec(bin || app.project.rootItem);
  return m;
}

function _projetoOk() {
  if (CFG.projeto && app.project.name != CFG.projeto) return 'PROJETO ERRADO: ativo=' + app.project.name + ' esperado=' + CFG.projeto;
  return '';
}

function importar() {
  var e = _projetoOk(); if (e) return e;
  var bin = ensureBin(app.project.rootItem, CFG.bin);
  var tem = _mapaMidia(app.project.rootItem);
  var falta = [], vistos = {};
  for (var i = 0; i < PLANOS.length; i++) {
    var k = _norm(PLANOS[i].arq);
    if (!tem[k] && !vistos[k]) { falta.push(PLANOS[i].arq); vistos[k] = 1; }
  }
  if (falta.length) app.project.importFiles(falta, true, bin, false);
  return 'importar: ' + falta.length + ' arquivo(s) novos no bin "' + CFG.bin + '". Espere o import terminar antes de colocar().';
}

function colocar() {
  var e = _projetoOk(); if (e) return e;
  var seq = _seq(); if (!seq) return 'sequencia nao achada: ' + CFG.sequencia;
  var vt = seq.videoTracks[CFG.faixa - 1]; if (!vt) return 'faixa V' + CFG.faixa + ' nao existe';
  var mapa = _mapaMidia(app.project.rootItem);
  var log = [], ok = 0, falhas = 0, usados = {};
  var t0 = 1e9, t1 = -1;
  // tranca as faixas de audio pedidas
  for (var a = 0; a < CFG.travar.length; a++) { var at = seq.audioTracks[CFG.travar[a] - 1]; if (at) at.setLocked(1); }
  // retrato das faixas travadas (para provar que nao mudaram)
  function retrato() {
    var s = '';
    for (var a = 0; a < CFG.travar.length; a++) {
      var at = seq.audioTracks[CFG.travar[a] - 1]; if (!at) continue;
      for (var c = 0; c < at.clips.numItems; c++) s += at.clips[c].start.ticks + ':' + at.clips[c].end.ticks + ':' + at.clips[c].inPoint.ticks + ';';
    }
    return s;
  }
  var antes = retrato();
  for (var i = 0; i < PLANOS.length; i++) {
    var p = PLANOS[i];
    var it = mapa[_norm(p.arq)];
    if (!it) { log.push('#' + (i + 1) + ' SEM ITEM ' + p.arq); falhas++; continue; }
    var c = place(vt, it, p.ini, p.fim, p.inp);
    if (!c) { log.push('#' + (i + 1) + ' FALHOU ' + p.arq); falhas++; continue; }
    var esc = (p.esc != null) ? p.esc : CFG.escala;
    var mo = comp(c, 'Motion') || comp(c, 'AE.ADBE Motion');
    if (mo) {
      if (esc != null) { var sc = prop(mo, 'Scale'); if (sc) sc.setValue(esc, true); }
      if (p.pos) { var po = prop(mo, 'Position'); if (po) po.setValue(p.pos, true); }
    }
    if (CFG.label != null) { try { it.setColorLabel(CFG.label); } catch (e2) {} }
    usados[_norm(p.arq)] = 1; ok++;
    if (p.ini < t0) t0 = p.ini; if (p.fim > t1) t1 = p.fim;
  }
  // audio dos takes: so na janela e so dos arquivos do plano, em faixas destravadas
  var tirados = 0;
  if (CFG.semAudio && ok) {
    for (var a2 = 0; a2 < seq.audioTracks.numTracks; a2++) {
      var tr = seq.audioTracks[a2];
      if (tr.isLocked()) continue;
      for (var k = tr.clips.numItems - 1; k >= 0; k--) {
        var cl = tr.clips[k];
        if (cl.start.seconds < t0 - 0.02 || cl.end.seconds > t1 + 0.02) continue;
        var mp = ''; try { mp = _norm(cl.projectItem.getMediaPath()); } catch (e3) {}
        if (usados[mp]) { cl.remove(false, false); tirados++; }
      }
    }
  }
  for (var a3 = 0; a3 < CFG.travar.length; a3++) { var at3 = seq.audioTracks[CFG.travar[a3] - 1]; if (at3) at3.setLocked(0); }
  var depois = retrato();
  // marcadores de bloco
  var nm = 0;
  for (var m = 0; m < MARCAS.length; m++) {
    var mk = seq.markers.createMarker(MARCAS[m].t);
    mk.name = MARCAS[m].nome;
    if (MARCAS[m].dur > 0) mk.end = MARCAS[m].t + MARCAS[m].dur;
    try { mk.setColorByIndex(MARCAS[m].cor); } catch (e4) {}
    nm++;
  }
  return 'colocar: ' + ok + ' ok, ' + falhas + ' falha(s), ' + tirados + ' audio(s) de take removidos na janela ' +
    t0.toFixed(2) + '-' + t1.toFixed(2) + 's, ' + nm + ' marcador(es). Faixas travadas intactas: ' + (antes == depois ? 'SIM' : 'NAO, CONFIRA') +
    (log.length ? '\n' + log.join('\n') : '');
}

function conferir() {
  var seq = _seq(); if (!seq) return 'sequencia nao achada';
  var vt = seq.videoTracks[CFG.faixa - 1];
  var fr = Number(seq.timebase), out = [], prob = 0;
  for (var i = 0; i < vt.clips.numItems; i++) {
    var c = vt.clips[i];
    var d = (c.end.ticks - c.start.ticks) / fr;
    var sc = '', mo = comp(c, 'Motion') || comp(c, 'AE.ADBE Motion');
    if (mo) { var p = prop(mo, 'Scale'); if (p) sc = p.getValue(); }
    var nota = '';
    if (d < 2) { nota = ' LASCA'; prob++; }
    if (i) { var gap = (c.start.ticks - vt.clips[i - 1].end.ticks) / fr; if (Math.abs(gap) >= 1) { nota += ' VAO ' + gap + 'q'; prob++; } }
    out.push((i + 1) + '\t' + c.start.seconds.toFixed(3) + '\t' + c.end.seconds.toFixed(3) + '\t' + c.inPoint.seconds.toFixed(3) + '\t' + sc + '\t' + c.name + nota);
  }
  return 'V' + CFG.faixa + ': ' + vt.clips.numItems + ' clipes, ' + prob + ' problema(s)\n' + out.join('\n');
}

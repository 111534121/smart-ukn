// Run with: node tests/test_map_teacher_focus_ui.js
// 12/17 老師意見：智慧搜尋用人名找老師 → 地圖只顯示那位老師 (不列整層)；按「看這層全部」或查某棟某樓才列出全部老師
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

let last = '';
const ctx = vm.createContext({
    console, setTimeout, clearTimeout, JSON,
    window: { addEventListener() {}, scrollTo() {} },
    escapeHtml: s => String(s ?? ''), esc: s => String(s ?? ''),
    toast() {}, tabLoaders: {}, switchTab() {}, closeModal() {}, currentUser: null,
    document: { getElementById: () => ({ value: '', innerHTML: '', scrollIntoView() {} }), querySelector: () => null, querySelectorAll: () => [], addEventListener() {} },
    api: async url => {
        if (url.startsWith('/api/campus/map/find')) return { data: [{ type: '老師', name: '謝樹明 老師', where: '第一教學大樓 資管科教師研究室', building: 'C' }] };
        throw new Error('unexpected ' + url);
    },
});
vm.runInContext(fs.readFileSync(path.join(__dirname, '../static/js/campus-life.js'), 'utf8'), ctx);
vm.runInContext(`
    renderMap = html => { globalThis.__last = html || ''; };
    mapData = {
        buildings: [{ code: 'C', name: '第一教學大樓', floors: 5, basements: 1, desc: '' }],
        rooms: [{ room_id: 'C5040', building: 'C', floor: 5, name: 'C5040 一般教室', capacity: 60 }],
        offices: [],
        teachers: [
            { name: '謝樹明', building: 'C', floor: 5, office: '資管科教師研究室', ext: '281' },
            { name: '彭賞鈺', building: 'C', floor: 5, office: '資管科教師研究室', ext: '282' },
            { name: '嚴竹華', building: 'C', floor: 5, office: '資管科教師研究室', ext: '283' },
        ],
    };`, ctx);
const html = () => vm.runInContext('globalThis.__last', ctx);
const teacherRows = () => (html().match(/ 老師<\/span>/g) || []).length;

(async () => {
    // 1. 智慧搜尋打「謝」找到謝樹明 → 只顯示他一位，打開 5 樓，有「看這層全部」
    await ctx.findOnMap('謝樹明', { term: '謝', target: '謝樹明', auto: true });
    assert.equal(vm.runInContext('mapOnlyTeacher', ctx), '謝樹明');
    assert.equal(vm.runInContext('mapFloor', ctx), 5);
    assert.equal(teacherRows(), 1, html());
    assert.match(html(), /謝樹明/);
    assert.doesNotMatch(html(), /彭賞鈺|嚴竹華|C5040/);
    assert.match(html(), /只顯示你搜尋的老師/);
    assert.match(html(), /看這層全部/);

    // 2. 按「看這層全部」→ 列出這層 3 位老師與教室，謝樹明仍標黃
    vm.runInContext(`mapShowWholeFloor('C', 5)`, ctx);
    assert.equal(vm.runInContext('mapOnlyTeacher', ctx), null);
    assert.equal(vm.runInContext('mapFloor', ctx), 5);
    assert.equal(teacherRows(), 3);
    assert.match(html(), /C5040/);
    assert.match(html(), /map-target[^"]*"[^]*謝樹明/);

    // 3. 自己點某一層 (查某棟某樓) → 一律列出全部
    vm.runInContext(`mapOnlyTeacher = '謝樹明'; mapFloor = null; selectBuilding('C', 5)`, ctx);
    assert.equal(vm.runInContext('mapOnlyTeacher', ctx), null);
    assert.equal(teacherRows(), 3);

    // 4. 「五樓」「5 樓」都認得
    assert.equal(ctx.floorFromText('第一教學大樓五樓'), 5);
    assert.equal(ctx.floorFromText('第一教學大樓 5 樓'), 5);
    assert.equal(ctx.floorFromText('第一教學大樓'), null);
    console.log('map teacher focus ok');
})().catch(e => { console.error(e); process.exit(1); });

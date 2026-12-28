// Đo tải kênh chat dự án bằng các kết nối STOMP thật.
// Dùng: node do_tai.mjs <ws://127.0.0.1:cổng> <tệp token.json> <số người> <số tin> <nhịp ms | tuan-tu>
//   nhịp ms : cứ mỗi nhịp gửi một tin, người gửi xoay vòng
//   tuan-tu : đợi mọi người nhận xong tin này rồi mới gửi tin kế tiếp
import fs from "node:fs";
const [goc, tep, soNguoi, soTin, nhip] = process.argv.slice(2);
const N = +soNguoi, M = +soTin, tuanTu = nhip === "tuan-tu";
const { projectId, token } = JSON.parse(fs.readFileSync(tep)); if (token.length < N) throw new Error("không đủ tài khoản");
const kenh = `/topic/projects/${projectId}/chat`, dich = `/app/projects/${projectId}/chat.sendMessage`;
const khung = (lenh, dau, than = "") => `${lenh}\n${Object.entries(dau).map(([k, v]) => `${k}:${v}`).join("\n")}\n\n${than}\0`;
const gui = new Map(), tre = [], theoTin = new Map(); let loi = 0, dong = 0, trung = 0; const daNhan = new Set();
const ngu = ms => new Promise(r => setTimeout(r, ms)), pv = (a, p) => a.length ? a[Math.min(a.length - 1, Math.ceil(a.length * p) - 1)] : NaN;

function noi(i) {
  return new Promise((xong, hong) => {
    const t0 = performance.now(), ws = new WebSocket(goc + "/ws/chat"), hen = setTimeout(() => hong(new Error("quá 60 giây")), 60000);
    ws.onopen = () => ws.send(khung("CONNECT", { "accept-version": "1.2", host: "x", Authorization: "Bearer " + token[i], "heart-beat": "0,0" }));
    ws.onerror = () => { loi++; }; ws.onclose = () => { dong++; };
    ws.onmessage = e => {
      const d = String(e.data);
      if (d.startsWith("CONNECTED")) { ws.send(khung("SUBSCRIBE", { id: "s" + i, destination: kenh })); clearTimeout(hen); xong({ ws, ms: performance.now() - t0 }); }
      else if (d.startsWith("ERROR")) { loi++; clearTimeout(hen); hong(new Error(d.slice(0, 200))); }
      else if (d.startsWith("MESSAGE")) {
        const ma = d.match(/tin-(\d+)-/)?.[1]; if (ma === undefined || !gui.has(ma)) return;
        if (daNhan.has(ma + "/" + i)) { trung++; return; } daNhan.add(ma + "/" + i);
        const ms = performance.now() - gui.get(ma); tre.push(ms); (theoTin.get(ma) ?? theoTin.set(ma, []).get(ma)).push(ms);
      }
    };
  });
}
const t0 = performance.now(), k = await Promise.all(Array.from({ length: N }, (_, i) => noi(i))), tNoi = performance.now() - t0;
await ngu(tuanTu ? 6000 : 2000); // chờ máy chủ xử lý xong các lệnh SUBSCRIBE
const batDau = performance.now();
for (let m = 0; m < M; m++) {
  const ma = String(m); gui.set(ma, performance.now());
  k[m % N].ws.send(khung("SEND", { destination: dich, "content-type": "application/json" }, JSON.stringify({ content: `tin-${ma}-${"x".repeat(80)}` })));
  if (tuanTu) { const han = performance.now() + 150000; while ((theoTin.get(ma)?.length ?? 0) < N && performance.now() < han) await ngu(20); } else await ngu(+nhip);
}
if (!tuanTu) { const han = performance.now() + 30000; while (tre.length < N * M && performance.now() < han) await ngu(50); }
tre.sort((a, b) => a - b); const cuoi = [...theoTin.values()].map(v => Math.max(...v)), dau = [...theoTin.values()].map(v => Math.min(...v));
const tb = a => Math.round(a.reduce((x, y) => x + y, 0) / a.length);
console.log(JSON.stringify({ nguoi: N, tin: M, nhip, noi_xong_ms: Math.round(tNoi), can_nhan: N * M, da_nhan: tre.length, trung, loi, bi_dong: dong,
  tre_ms: { trung_vi: Math.round(pv(tre, .5)), p95: Math.round(pv(tre, .95)), lon_nhat: Math.round(pv(tre, 1)) }, nguoi_nhan_dau_tien_tb_ms: tb(dau), nguoi_nhan_cuoi_cung_tb_ms: tb(cuoi), tong_giay: Math.round((performance.now() - batDau) / 100) / 10 }));
for (const x of k) x.ws.close(); setTimeout(() => process.exit(0), 300);

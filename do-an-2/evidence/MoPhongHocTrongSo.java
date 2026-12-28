import com.taskpilot.ai.adaptive.scoring.AdaptiveScope;
import com.taskpilot.ai.adaptive.scoring.ProjectCandidateScorer;
import com.taskpilot.ai.adaptive.training.AdaptiveEvaluationService;
import com.taskpilot.ai.adaptive.training.AdaptiveGridSearch;
import com.taskpilot.ai.adaptive.training.AdaptiveTrainingDataset;
import com.taskpilot.ai.adaptive.training.AdaptiveTrainingSample;
import com.taskpilot.ai.adaptive.training.PartitionMetrics;
import com.taskpilot.ai.dto.CandidateFeatureDto;
import com.taskpilot.ai.dto.RecommendationDecisionType;
import com.taskpilot.ai.heuristic.HeuristicConfig;
import com.taskpilot.ai.heuristic.HeuristicNormalization;
import com.taskpilot.ai.heuristic.HeuristicNormalizationConfig;
import com.taskpilot.ai.heuristic.HeuristicWeights;
import com.taskpilot.ai.heuristic.NormalizedScores;

import java.time.Instant;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Random;
import java.util.concurrent.ForkJoinPool;
import java.util.function.Function;
import java.util.stream.IntStream;

/**
 * Mô phỏng dùng cho mục đánh giá thuật toán học trọng số (Chương 5 của báo cáo).
 *
 * Phần chấm điểm, tìm kiếm lưới, kiểm định và tính Top-1 đều gọi thẳng các lớp thật của TaskPilot
 * (taskpilot-ai). Chỉ có "người quản lý giả lập" và hai phiên bản OGD là viết riêng cho mô phỏng này.
 * Không đọc, không ghi cơ sở dữ liệu. Hạt giống ngẫu nhiên cố định nên chạy lại cho cùng kết quả.
 */
public class MoPhongHocTrongSo {
    static final HeuristicNormalizationConfig NORM = new HeuristicNormalizationConfig(
            HeuristicNormalization.BENCHMARK_BENEFIT, HeuristicNormalization.BENCHMARK_BENEFIT,
            HeuristicNormalization.BENCHMARK_BENEFIT);
    static final HeuristicWeights GOC = new HeuristicWeights(0.23, 0.65, 0.12);
    static final HeuristicConfig CAU_HINH_GOC = new HeuristicConfig(GOC, NORM);
    static final double CON_LAI = 1.0 - 0.12, ALPHA_GOC = 0.23 / CON_LAI;
    static final double NHIEU = 0.20;                       // 20% quyết định là chọn bừa một trong năm người
    static final int VIEC_KIEM_TRA = 400;                   // số công việc mới dùng để đo sau khi học
    static final double[] TOC_DO = {0.003, 0.01, 0.03, 0.1, 0.3, 1.0};
    static final ProjectCandidateScorer CHAM = new ProjectCandidateScorer();
    static final AdaptiveGridSearch LUOI = new AdaptiveGridSearch();
    static final AdaptiveEvaluationService KIEM_DINH = new AdaptiveEvaluationService();
    static final Instant T0 = Instant.parse("2026-12-01T00:00:00Z");

    // ------------------------------------------------------------------ dữ liệu giả lập
    static CandidateFeatureDto ungVien(long id, double fit, long viec, double perf) {
        return new CandidateFeatureDto(id, fit, viec, perf, "MEASURED", false, false);
    }

    static AdaptiveTrainingSample mau(int i, long chon, List<CandidateFeatureDto> ds) {
        return new AdaptiveTrainingSample("r" + i, "s" + i, "d" + i, i, i, 1, 1L, 1L, "BALANCED",
                T0.plusSeconds(i), T0.plusSeconds(i + 1), chon, null, RecommendationDecisionType.ACCEPTED,
                "baseline-v1", "fp", "normalize-v2", "BENCHMARK_BENEFIT", "allowlisted-view-v3", ds, false, 4, true);
    }

    static AdaptiveTrainingDataset tapHoc(List<AdaptiveTrainingSample> hoc) {
        return new AdaptiveTrainingDataset("adaptive-training-v1", AdaptiveScope.balanced(1, 1), T0, null, "fp",
                ProjectCandidateScorer.SCORER_VERSION, ProjectCandidateScorer.NORMALIZATION_VERSION,
                hoc, List.of(), 0, 0, 0, Map.of(), "x", null, "y", false,
                AdaptiveTrainingDataset.EligibilityStatus.WAITING_VALIDATION);
    }

    /** Năm ứng viên ngẫu nhiên cho một công việc cần ba kỹ năng. */
    static List<CandidateFeatureDto> namUngVien(Random r) {
        List<CandidateFeatureDto> ds = new ArrayList<>(5);
        for (int id = 1; id <= 5; id++) {
            double fit = 0.0;
            if (r.nextDouble() >= 0.25) {                                   // 25% thành viên không có kỹ năng nào phù hợp
                double tiLe = (1 + r.nextInt(3)) / 3.0;                     // có 1, 2 hoặc cả 3 kỹ năng
                fit = 0.6 * tiLe + 0.4 * (1 + r.nextInt(5)) / 5.0;
            }
            int daNghiemThu = r.nextInt(11);                                // 0 đến 10 công việc đã nghiệm thu
            double chatLuong = 0.4 + 0.6 * r.nextDouble();
            double perf = (daNghiemThu * chatLuong + 5 * 0.5) / (daNghiemThu + 5);
            ds.add(ungVien(id, Math.min(1.0, fit), r.nextInt(9), perf));    // đang có 0 đến 8 công việc
        }
        return ds;
    }

    static List<AdaptiveTrainingSample> quyetDinh(Random r, int n, HeuristicWeights soThich, double nhieu) {
        List<AdaptiveTrainingSample> ds = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            List<CandidateFeatureDto> uv = namUngVien(r);
            long chon = r.nextDouble() < nhieu ? 1 + r.nextInt(5) : CHAM.rank(uv, soThich).get(0);
            ds.add(mau(i, chon, uv));
        }
        return ds;
    }

    static HeuristicWeights theoAlpha(double a) {
        return new HeuristicWeights(CON_LAI * a, CON_LAI * (1 - a), 0.12);
    }

    /** Ba nhóm người quản lý. Sở thích thật lấy ngẫu nhiên trong khoảng nên hầu như không trùng điểm lưới nào. */
    enum Nhom {
        GIONG("Giong trong so goc"), HOI_KHAC("Hoi khac (alpha 0,35-0,50)"), RAT_KHAC("Rat khac (alpha 0,55-0,80)"),
        CHAT_LUONG("Coi trong ket qua truoc day");
        final String ten;
        Nhom(String ten) { this.ten = ten; }
        HeuristicWeights soThich(Random r) {
            return switch (this) {
                case GIONG -> GOC;
                case HOI_KHAC -> theoAlpha(0.35 + 0.15 * r.nextDouble());
                case RAT_KHAC -> theoAlpha(0.55 + 0.25 * r.nextDouble());
                case CHAT_LUONG -> new HeuristicWeights(0.30, 0.20, 0.50);
            };
        }
    }

    // ------------------------------------------------------------------ hai phiên bản OGD
    static double[] thanhPhan(CandidateFeatureDto c) {
        NormalizedScores s = NormalizedScores.forProjectTasks(c.fit(), c.load(), c.performanceInput());
        return new double[]{s.fit(), -s.load(), s.performance()};
    }

    /** OGD đúng như công thức ở Chương 2: học cả ba trọng số, mỗi lần đoán sai dịch một bước rồi chiếu về miền hợp lệ. */
    static HeuristicWeights ogdBaTrongSo(List<AdaptiveTrainingSample> hoc, double eta) {
        double[] w = {0.23, 0.65, 0.12};
        int t = 0;
        for (AdaptiveTrainingSample s : hoc) {
            t++;
            long dau = CHAM.rank(s.candidates(), new HeuristicWeights(w[0], w[1], w[2])).get(0);
            if (dau == s.selectedCandidateId()) continue;
            double[] cong = null, tru = null;
            for (CandidateFeatureDto c : s.candidates()) {
                if (c.candidateId() == s.selectedCandidateId()) cong = thanhPhan(c);
                if (c.candidateId() == dau) tru = thanhPhan(c);
            }
            for (int k = 0; k < 3; k++) w[k] += eta / Math.sqrt(t) * (cong[k] - tru[k]);
            w = chieu(w);
        }
        return new HeuristicWeights(w[0], w[1], w[2]);
    }

    /** Chiếu Euclid lên tập các trọng số không âm có tổng bằng 1. */
    static double[] chieu(double[] v) {
        double[] u = v.clone();
        Arrays.sort(u);
        double tong = 0, theta = 0;
        for (int i = u.length - 1, k = 1; i >= 0; i--, k++) {
            tong += u[i];
            if (u[i] - (tong - 1) / k > 0) theta = (tong - 1) / k;
        }
        double[] w = new double[v.length];
        double s = 0;
        for (int i = 0; i < v.length; i++) s += w[i] = Math.max(0, v[i] - theta);
        for (int i = 0; i < v.length; i++) w[i] /= s;
        return w;
    }

    /** OGD chỉ học alpha như tìm kiếm lưới, dùng hàm mất mát softmax trên cả năm ứng viên. */
    static double ogdAlpha(List<AdaptiveTrainingSample> hoc, double eta) {
        final double tau = 0.1;
        double a = ALPHA_GOC;
        int t = 0;
        for (AdaptiveTrainingSample s : hoc) {
            t++;
            HeuristicWeights w = theoAlpha(a);
            int k = s.candidates().size();
            double[] d = new double[k], x = new double[k];
            double max = Double.NEGATIVE_INFINITY, z = 0, tb = 0, chon = 0;
            for (int i = 0; i < k; i++) {
                CandidateFeatureDto c = s.candidates().get(i);
                double[] p = thanhPhan(c);
                d[i] = CHAM.score(c, w) / tau;
                x[i] = CON_LAI * (p[0] - p[1]);                             // đạo hàm của điểm theo alpha
                max = Math.max(max, d[i]);
                if (c.candidateId() == s.selectedCandidateId()) chon = x[i];
            }
            for (int i = 0; i < k; i++) z += Math.exp(d[i] - max);
            for (int i = 0; i < k; i++) tb += Math.exp(d[i] - max) / z * x[i];
            a = Math.min(1, Math.max(0, a + eta / Math.sqrt(t) * (chon - tb) / tau));
        }
        return a;
    }

    /**
     * Hướng mở rộng, chưa có trong sản phẩm: lưới hai chiều thử mọi bộ ba trọng số không âm, tổng bằng 1, bước 0,05
     * (231 bộ) cộng trọng số gốc. Thứ tự ưu tiên giống lưới một chiều: Top-1, MRR, rồi gần trọng số gốc nhất.
     */
    static HeuristicWeights luoiHaiChieu(List<AdaptiveTrainingSample> hoc) {
        List<double[]> bo = new ArrayList<>(List.of(new double[]{0.23, 0.65, 0.12}));
        for (int i = 0; i <= 20; i++) for (int j = 0; i + j <= 20; j++) bo.add(new double[]{i / 20.0, j / 20.0, (20 - i - j) / 20.0});
        double[][][] x = new double[hoc.size()][][];
        int[] chon = new int[hoc.size()];
        for (int m = 0; m < x.length; m++) {
            List<CandidateFeatureDto> uv = hoc.get(m).candidates();
            x[m] = uv.stream().map(MoPhongHocTrongSo::thanhPhan).toArray(double[][]::new);
            for (int i = 0; i < x[m].length; i++) if (uv.get(i).candidateId() == hoc.get(m).selectedCandidateId()) chon[m] = i;
        }
        double[] tot = null;
        double totTop = -1, totMrr = -1, totXa = 9;
        for (double[] w : bo) {
            double top = 0, mrr = 0;
            for (int m = 0; m < x.length; m++) {
                int hang = 1;
                double cua = w[0] * x[m][chon[m]][0] + w[1] * x[m][chon[m]][1] + w[2] * x[m][chon[m]][2];
                for (int i = 0; i < x[m].length; i++) {
                    double d = w[0] * x[m][i][0] + w[1] * x[m][i][1] + w[2] * x[m][i][2];
                    if (d > cua || (d == cua && i < chon[m])) hang++;
                }
                if (hang == 1) top++;
                mrr += 1.0 / hang;
            }
            double xa = Math.abs(w[0] - 0.23) + Math.abs(w[1] - 0.65) + Math.abs(w[2] - 0.12);
            if (top > totTop || (top == totTop && (mrr > totMrr + 1e-12 || (Math.abs(mrr - totMrr) <= 1e-12 && xa < totXa - 1e-12)))) {
                tot = w; totTop = top; totMrr = mrr; totXa = xa;
            }
        }
        return new HeuristicWeights(tot[0], tot[1], tot[2]);
    }

    // ------------------------------------------------------------------ các thí nghiệm
    static double top1(List<AdaptiveTrainingSample> viec, HeuristicWeights w) {
        return PartitionMetrics.compute(viec, GOC, w, CHAM).candidateTop1Accuracy();
    }

    /** Trung bình và nửa khoảng tin cậy 95%, đều tính theo phần trăm. */
    static String tb(double[][] kq, int cot) {
        double m = 0, v = 0;
        for (double[] k : kq) m += k[cot] / kq.length;
        for (double[] k : kq) v += (k[cot] - m) * (k[cot] - m) / (kq.length - 1);
        return String.format(Locale.ROOT, "%5.1f (+-%.1f)", 100 * m, 100 * 1.96 * Math.sqrt(v / kq.length));
    }

    static double[][] chay(int lan, Function<Integer, double[]> f) {
        return IntStream.range(0, lan).parallel().mapToObj(f::apply).toArray(double[][]::new);
    }

    static void kichBanDemo() {
        System.out.println("=== 1. KICH BAN MINH HOA (cung du lieu voi tools/uat/adaptive/seed.py) ===");
        List<CandidateFeatureDto> uv = List.of(ungVien(1, 1.00, 3, 0.5), ungVien(2, 0.76, 0, 0.5),
                ungVien(3, 0, 0, 0.5), ungVien(4, 0, 0, 0.5), ungVien(5, 0, 0, 0.5));
        List<AdaptiveTrainingSample> hoc = new ArrayList<>(), kd = new ArrayList<>();
        for (int i = 0; i < 20; i++) hoc.add(mau(i, 1, uv));
        for (int i = 20; i < 25; i++) kd.add(mau(i, 1, uv));
        var r = LUOI.fit(tapHoc(hoc), CAU_HINH_GOC);
        var e = KIEM_DINH.evaluate(new AdaptiveEvaluationService.FrozenProposalSpec("p", GOC, r.candidateWeights()), kd);
        System.out.printf(Locale.ROOT, "diem goc: nguoi 1 = %.3f, nguoi 2 = %.3f%n", CHAM.score(uv.get(0), GOC), CHAM.score(uv.get(1), GOC));
        System.out.printf(Locale.ROOT, "so gia tri da thu %d, alpha %.3f -> %.3f, trong so %.3f / %.3f / %.3f%n", r.evaluatedCandidateCount(),
                r.baselineAlpha(), r.selectedAlpha(), r.candidateWeights().fitWeight(), r.candidateWeights().loadWeight(), r.candidateWeights().performanceWeight());
        System.out.printf(Locale.ROOT, "diem moi: nguoi 1 = %.3f, nguoi 2 = %.3f%n", CHAM.score(uv.get(0), r.candidateWeights()), CHAM.score(uv.get(1), r.candidateWeights()));
        for (var m : List.of(r.trainMetrics(), e.validationMetrics()))
            System.out.printf(Locale.ROOT, "Top-1 %d/%d -> %d/%d, MRR %.3f -> %.3f%n", m.baselineTop1Count(), m.sampleCount(),
                    m.candidateTop1Count(), m.sampleCount(), m.baselineMrr(), m.candidateMrr());
        System.out.println("kiem dinh: " + e.outcome());
    }

    static void soSanh(Nhom nhom, int n, int lan) {
        int k = TOC_DO.length;
        double[][] kq = chay(lan, l -> {
            Random r = new Random(7_000_003L * l + 31L * n + nhom.ordinal());
            HeuristicWeights that = nhom.soThich(r);
            List<AdaptiveTrainingSample> hoc = quyetDinh(r, n, that, NHIEU), moi = quyetDinh(r, VIEC_KIEM_TRA, that, 0);
            double[] o = new double[3 + 2 * k];
            o[0] = top1(moi, GOC);
            o[1] = top1(moi, LUOI.fit(tapHoc(hoc), CAU_HINH_GOC).candidateWeights());
            for (int i = 0; i < k; i++) {
                o[2 + i] = top1(moi, ogdBaTrongSo(hoc, TOC_DO[i]));
                o[2 + k + i] = top1(moi, theoAlpha(ogdAlpha(hoc, TOC_DO[i])));
            }
            o[2 + 2 * k] = top1(moi, luoiHaiChieu(hoc));
            return o;
        });
        StringBuilder s = new StringBuilder(String.format("%-30s n=%3d | goc %s | luoi %s | luoi hai chieu %s", nhom.ten, n, tb(kq, 0), tb(kq, 1), tb(kq, 2 + 2 * k)));
        for (int v = 0; v < 2; v++) {
            s.append(v == 0 ? "\n      OGD 3 trong so:" : "\n      OGD chi alpha :");
            for (int i = 0; i < k; i++) s.append("  eta ").append(TOC_DO[i]).append(": ").append(tb(kq, 2 + v * k + i));
        }
        System.out.println(s);
    }

    static void kiemDinh(Nhom nhom, int nHoc, int nKd, int lan) {
        double[][] kq = chay(lan, l -> {
            Random r = new Random(1_000_003L * l + 31L * nHoc + nKd + 7L * nhom.ordinal());
            HeuristicWeights that = nhom.soThich(r);
            var g = LUOI.fit(tapHoc(quyetDinh(r, nHoc, that, NHIEU)), CAU_HINH_GOC);
            if (!g.candidateDiffersFromBaseline()) return new double[]{0, 0, 0, 0};
            var e = KIEM_DINH.evaluate(new AdaptiveEvaluationService.FrozenProposalSpec("p", GOC, g.candidateWeights()),
                    quyetDinh(r, nKd, that, NHIEU));
            if (e.outcome() != AdaptiveEvaluationService.EvaluationOutcome.REVIEWABLE) return new double[]{1, 0, 0, 0};
            List<AdaptiveTrainingSample> moi = quyetDinh(r, VIEC_KIEM_TRA, that, 0);
            double d = top1(moi, g.candidateWeights()) - top1(moi, GOC);
            return new double[]{1, 1, d, d < 0 ? 1 : 0};
        });
        double dat = 0, doi = 0, te = 0;
        for (double[] k : kq) { dat += k[1]; doi += k[2]; te += k[3]; }
        System.out.printf(Locale.ROOT, "%-30s hoc %3d kiem dinh %2d | co de xuat %s | dat kiem dinh %s | trong so dat: %.0f, trong do te hon goc %.0f, Top-1 that doi trung binh %+.1f diem%n",
                nhom.ten, nHoc, nKd, tb(kq, 0), tb(kq, 1), dat, te, dat == 0 ? 0 : 100 * doi / dat);
    }

    /** Cùng 20 quyết định nhưng đổi thứ tự: kết quả học lệch nhau bao nhiêu? */
    static void thuTu(int lan) {
        double[][] kq = chay(lan, l -> {
            Random r = new Random(5_000_011L * l);
            HeuristicWeights that = Nhom.RAT_KHAC.soThich(r);
            List<AdaptiveTrainingSample> hoc = new ArrayList<>(quyetDinh(r, 20, that, NHIEU));
            double[] nho = {9, 9}, lon = {-9, -9};
            for (int x = 0; x < 30; x++) {
                Collections.shuffle(hoc, r);
                double[] a = {LUOI.fit(tapHoc(hoc), CAU_HINH_GOC).selectedAlpha(), ogdAlpha(hoc, 0.03)};
                for (int i = 0; i < 2; i++) { nho[i] = Math.min(nho[i], a[i]); lon[i] = Math.max(lon[i], a[i]); }
            }
            return new double[]{lon[0] - nho[0], lon[1] - nho[1]};
        });
        System.out.println("chenh lech alpha lon nhat - nho nhat qua 30 thu tu (x100): luoi " + tb(kq, 0) + ", OGD chi alpha eta 0.03 " + tb(kq, 1));
    }

    public static void main(String[] args) throws Exception {
        kichBanDemo();
        new ForkJoinPool(Math.max(2, Runtime.getRuntime().availableProcessors() / 2)).submit(() -> {
            long t = System.currentTimeMillis();
            System.out.println("\n=== 2. TI LE DAT KIEM DINH (2000 nguoi quan ly gia lap moi dong, %) ===");
            for (int[] n : new int[][]{{20, 5}, {20, 20}, {40, 5}, {40, 20}, {100, 20}})
                for (Nhom g : List.of(Nhom.GIONG, Nhom.HOI_KHAC, Nhom.RAT_KHAC)) kiemDinh(g, n[0], n[1], 2000);
            System.out.println("\n=== 3. TOP-1 TREN 400 CONG VIEC MOI (1000 nguoi quan ly gia lap moi dong, %) ===");
            for (int n : new int[]{20, 40, 100}) for (Nhom g : Nhom.values()) soSanh(g, n, 1000);
            System.out.println("\n=== 4. ANH HUONG CUA THU TU MAU (1000 nguoi quan ly, 20 quyet dinh) ===");
            thuTu(1000);
            System.out.printf(Locale.ROOT, "%nthoi gian chay: %.1f giay%n", (System.currentTimeMillis() - t) / 1000.0);
        }).get();
    }
}

# Day 16 · Đề E · Chuyển nhãn từ nguồn ngoài

Chuyển nhãn sang quy tắc của bộ dữ liệu đích và kiểm tra cả hình học khung bao lẫn ý nghĩa nhãn. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề E. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Chọn ít nhất **2 lớp đích**. Trong `evidence/mapping.csv`, ghi lớp nguồn, lớp đích, quy tắc và phiên bản. `action` là `converted` (đã chuyển), `blocked` (bị chặn) hoặc `review` (cần xem xét). Các cột của tệp mẫu giữ nguyên; nội dung được thay bằng quy tắc và dữ liệu thật của nhóm.
- Trong `evidence/annotations.csv`, mỗi `annotation_id` có một dòng `method=baseline` (chỉ đổi tên lớp) và một dòng `method=proposed` (cách của nhóm). Với ca biên, thêm dòng `method=expected` cùng ID và điền `case_tag`. Giữ nguyên `sample_id`, lớp nguồn, chiều rộng và chiều cao giữa các dòng của cùng một nhãn. Cột `status` dùng ba giá trị như `action`.
- Nhập `x1,y1,x2,y2` theo pixel (trái, trên, phải, dưới) cho mọi box có tọa độ. Nếu `status=converted` và `ignore=false`, điền đủ cả bốn tọa độ. Với vùng bỏ qua, đặt `ignore=true` và giữ tọa độ khi có. Khi không có box áp dụng, để trống cả bốn ô và ghi lý do. Giữ trạng thái cần xem xét cho nhãn chưa rõ.
- Ghi dung sai pixel nếu dùng. Báo các trạng thái chuyển nhãn, lỗi box, tỷ lệ ca biên khớp kết quả kỳ vọng và ví dụ sai. Kèm ảnh chồng box được phép chia sẻ.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập chỉ để giải thích cách điền cột. Khi nộp, thay bằng dữ liệu của nhóm (đã thực hiện ở các phần trên).

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "E",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "annotation",
    "baseline": {
      "name": "Chỉ đổi tên lớp",
      "seed": null
    },
    "proposed": {
      "name": "Ánh xạ và xử lý vùng bỏ qua",
      "seed": null
    },
    "split_rule": "Cả hai cách dùng cùng các nhãn đầu vào.",
    "verification_rule": "Chốt kết quả kỳ vọng của các ca biên trước, sau đó đối chiếu và vẽ box.",
    "tolerance_px": 0,
    "target_guideline": "Quy tắc nhãn đích bản v1, nêu trong báo cáo.",
    "box_coordinates": "xyxy_pixel"
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
img-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

`evidence/mapping.csv`

```csv
source_class,target_class,action,rule,version
pedestrian,person,converted,Giữ khung người,v1
vehicle,car,converted,Giữ khung xe,v1
DontCare,,review,Giữ vùng bỏ qua,v1
```

`evidence/annotations.csv`

```csv
annotation_id,sample_id,method,source_class,status,target_class,ignore,width,height,x1,y1,x2,y2,reason,case_tag
ann-01,img-01,baseline,pedestrian,converted,person,false,100,50,80,10,100,30,Đổi tên lớp,sat-mep
ann-01,img-01,proposed,pedestrian,converted,person,false,100,50,80,10,100,30,Box chạm biên ảnh,sat-mep
ann-01,img-01,expected,pedestrian,converted,person,false,100,50,80,10,100,30,Box hợp lệ tại biên,sat-mep
ann-02,img-01,baseline,DontCare,converted,DontCare,false,100,50,0,0,10,10,Giữ tên lớp gốc,vung-bo-qua
ann-02,img-01,proposed,DontCare,review,,true,100,50,0,0,10,10,Giữ vùng bỏ qua,vung-bo-qua
ann-02,img-01,expected,DontCare,review,,true,100,50,0,0,10,10,Giữ vùng bỏ qua,vung-bo-qua
```

Ở ví dụ này, cách chỉ đổi tên lớp qua **1/2 ca**, còn cách đề xuất qua **2/2 ca**. Cách đề xuất có một nhãn đã chuyển và một nhãn cần xem xét.

## Khung báo cáo nộp bài

Điền nội dung thật dưới từng mục sau.

**Phạm vi.** Đề E yêu cầu chuyển nhãn từ nguồn ngoài sang quy tắc của bộ dữ liệu đích và kiểm tra cả ngữ nghĩa lẫn hình học khung bao. Bài này sử dụng 50 ảnh và 50 tệp nhãn KITTI object detection 2D trong `data/`, chọn 18 ảnh tiêu biểu (123 nhãn) để đối chứng giữa `baseline` và `proposed`. Quy tắc đích v1 chuyển các lớp phương tiện/người theo bảng ánh xạ (`vehicle`, `person`, giữ riêng `cyclist`), đưa `DontCare` sang `review` với `ignore=true`, đưa box có chiều rộng hoặc chiều cao nhỏ hơn 15 px sang `ignore=true`, và chặn (`blocked`) các lớp ngoài phạm vi (`Misc`, `Tram`).

**Giả thuyết.** Phương pháp `baseline` chỉ đổi tên lớp và giữ `ignore=false` sẽ sai ở vùng `DontCare`, các nhãn ngoài phạm vi và các box có kích thước nhỏ (dưới 15 px). Quy tắc `proposed` có kiểm tra hình học, kiểm soát cờ `ignore` và giữ nguyên tọa độ hợp lệ sẽ đạt tỷ lệ khớp `expected` cao hơn trên cả tập nhãn và các ca biên.

**Tài liệu kỹ thuật đã đọc.** KITTI Object Development Kit (`resources/devkit_object/readme.txt`, bản lưu tại <https://github.com/bostondiditeam/kitti/blob/master/resources/devkit_object/readme.txt>) mô tả rõ 15 trường của mỗi dòng nhãn: loại đối tượng, `truncated`, `occluded`, `alpha`, bbox 4 số `left top right bottom` theo pixel 0-based, 3 kích thước 3D, 3 tọa độ và `rotation_y`. Tài liệu nêu `DontCare` là vùng không được gán nhãn và hệ đánh giá bỏ qua detection trong vùng này; đây là căn cứ để gán `ignore=true` thay vì tạo đối tượng giả. Trang benchmark chính thức <https://www.cvlibs.net/datasets/kitti/eval_object.php?obj_benchmark=2d> và registry dữ liệu AWS <https://registry.opendata.aws/kitti/> được dùng để xác định nguồn và giấy phép.

**Lý do chọn phương pháp.** Nhãn KITTI đã có sẵn tọa độ pixel theo chuẩn `xyxy` nên không cần quy chiếu từ không gian 3D. Bảng `evidence/mapping.csv` và các ca kỳ vọng được chốt trước khi chạy `scripts/run_pipeline.py` để tránh điều chỉnh `expected` theo kết quả chạy, đồng thời giữ `baseline` tối giản để đo đúng phần sai lệch do thiếu xử lý ngữ nghĩa và điều kiện `ignore`.

### Dữ liệu và quyền sử dụng

**Nguồn dữ liệu.** `KITTI Vision Benchmark Suite`, tập object detection 2D, URL <https://www.cvlibs.net/datasets/kitti/eval_object.php?obj_benchmark=2d>. Thư mục `data/` có `data/images/` (50 PNG) và `data/labels/` (50 TXT cùng stem `kitti_000000` … `kitti_000049`). Mỗi ảnh có một tệp nhãn; tổng cộng 281 nhãn trong toàn bộ 50 tệp, trong đó `Car` 133, `DontCare` 75, `Pedestrian` 47, `Van` 9, `Truck` 6, `Cyclist` 6, `Misc` 4, `Tram` 1. Kích thước ảnh không đồng nhất: 1242×375 (34 ảnh), 1224×370 (10), 1238×374 (5), 1241×376 (1), nên mã đọc chiều rộng/cao theo từng ảnh chứ không dùng hằng số.

**Chia tập và lấy mẫu.** 18 ảnh được chọn theo thứ tự tất định (không random, `seed=null`) để phủ ca thường và ca biên: `box_sat_mep` (box chạm mép, ví dụ `kitti_000000`, `kitti_000037`), `box_nho` (có cạnh dưới 15 px, ví dụ `kitti_000027`, `kitti_000043`), `vung_bo_qua` (nhiều `DontCare`, ví dụ `kitti_000001`, `kitti_000033`) và ảnh bình thường (`kitti_000003`, `kitti_000012`). Vai trò trong manifest: `pool` 8 ảnh, `dev` 6, `test` 3, `excluded` 1 (ảnh `kitti_000043` có quyền chia sẻ chưa chắc chắn). Cùng 18 ảnh và cùng 123 annotation ID được dùng cho cả hai cách, nên phân chia này chỉ là nhãn quản lý mẫu, không tạo ra khác biệt đầu vào giữa baseline và proposed. `group_id` trong manifest là mã cảnh (`scene-kitti-000xxx`), còn `group_id` trong submission là mã nhóm học viên `L5-L2B-ABCXYZ`.

**Giới hạn.** Chỉ trích 18/50 ảnh nên kết quả là minh chứng quy tắc, không phải đánh giá tổng thể dataset. Nhãn là ground-truth do KITTI gán, có 99/281 dòng (35%) bị cắt/truncated; bài không khôi phục phần vật thể bị cắt mà giữ nguyên tọa độ. Không dùng mô hình nào nên không phát sinh quyền của mô hình.

**Quyền sử dụng.** KITTI được công bố dưới giấy phép **CC BY-NC-SA 3.0** (xác nhận tại AWS Open Data Registry <https://registry.opendata.aws/kitti/> và thông tin bản quyền của Scale Nucleus <https://scale.com/legal/nucleus-os>), tức chỉ dùng cho mục đích phi thương mại, phải ghi công và chia sẻ derivative cùng giấy phép. Đồng thời trang cvlibs có Điều khoản sử dụng <https://www.cvlibs.net/datasets/kitti/terms_of_service.php> hạn chế đăng lại tài liệu từ website khi chưa có giấy phép riêng. Vì vậy: mọi mẫu ghi `rights_status=allowed` nhưng `approved_use=lab/nghien cuu hoc tap, khong thuong mai`; 17 ảnh có `share_allowed=yes` để đính kèm ảnh chồng box trong phạm vi bài nộp của lab kèm ghi công, 1 ảnh (`img-18`, `kitti_000043`) có `share_allowed=no`, `rights_status=review`, `role=excluded` và **không** được dựng ảnh minh họa. Người kiểm quyền là `Nguyễn Xuân Lam` (xem bảng phân công), ngày kiểm 2026-11-30; nếu đem xuất bản công khai ngoài lab cần xác nhận lại với chủ sở hữu bản quyền.

### Cài đặt và chạy lại

- Môi trường: Python 3.13.7, Pillow 12.3.0, numpy 2.4.6 (numpy chỉ có sẵn, script không dùng). Không cần cài thêm; chạy từ thư mục gốc repo.
- Lệnh: `python scripts/run_pipeline.py`. Script tự tạo `data_manifest.csv` (ở thư mục gốc), `evidence/annotations.csv`, `evidence/stats.json` và 18 tệp trong `outputs/visualizations/` (17 ảnh ghép + 1 ảnh summary). Chạy lại nhiều lần cho cùng kết quả: không dùng số ngẫu nhiên, tọa độ làm tròn 2 chữ số.
- Cấu hình nằm ở `submission.json` (`tolerance_px=0`, `box_coordinates=xyxy_pixel`, `seed=null`) và `evidence/mapping.csv` (quy tắc v1). Đổi ngưỡng kích thước thì sửa `SMALL_PX` trong script và cập nhật `target_guideline` cùng `EXPECTED_OVERRIDE` tương ứng.
- Bước demo có thể chạy lại: xoá `data_manifest.csv`, `evidence/annotations.csv` và `evidence/stats.json` rồi chạy lệnh trên (nhớ `git checkout data_manifest.csv evidence/mapping.csv` nếu muốn khôi phục bản gốc); mở `evidence/annotations.csv` lọc `annotation_id=img-12-01` hoặc `img-18-03` để thấy box <15 px được gán `ignore=true`, và `img-01-01` để thấy box chạm mép vẫn là `converted`.

### Đối chứng và kết quả

**Thiết kế.** Đơn vị đếm là một annotation (mỗi dòng nhãn gốc). Với mỗi trong 123 nhãn của 18 ảnh, script tạo 3 dòng cùng `annotation_id`: `baseline`, `proposed`, `expected`. Hai cách dùng chung ảnh, kích thước ảnh và tọa độ đầu vào. Dung sai `tolerance_px=0`: so sánh `status`, `target_class`, `ignore` và bốn tọa độ sau khi chuẩn hóa kiểu boolean/số. Dòng `expected` được chốt từ quy tắc v1 và `EXPECTED_OVERRIDE` trong script trước khi đối chiếu.

| Cách | Khớp expected | Tỷ lệ | Ca biên khớp | Trạng thái converted/review/blocked | ignore=true |
| --- | ---: | ---: | ---: | --- | ---: |
| Baseline (chỉ đổi tên) | 91/123 | 73.98% | 90/122 (73.77%) | 121/0/2 | 0/123 |
| Proposed (quy tắc v1) | 123/123 | 100% | 122/122 (100%) | 93/28/2 | 32/123 |

Các con số trên được tạo tự động trong `evidence/stats.json`. Baseline đúng 91 ca là các nhãn bình thường được đổi tên sang `vehicle`/`person`/`cyclist`; 32 ca sai gồm 28 vùng `DontCare` (sai cả `status`, `target_class` và `ignore` vì bị biến thành đối tượng `DontCare` với `ignore=false`), 2 nhãn lớp ngoài phạm vi (`Tram`, `Misc`; sai cờ `ignore` vì baseline để `ignore=false` trong khi expected là `ignore=true`) và 2 box dưới 15 px (`Car` ở `img-12-01`, `Pedestrian` ở `img-18-03`; chỉ sai cờ `ignore`). Proposed chuyển đúng 93 nhãn, giữ 28 nhãn `review` (đều là `DontCare`) và chặn 2 nhãn `Misc`/`Tram`; 30/123 nhãn có `ignore=true` do `DontCare` hoặc box nhỏ, cộng 2 nhãn blocked cũng mang `ignore=true` nên tổng cột `ignore` là 32/123. Cả 28 nhãn `review` đều là vùng `DontCare`, không có nhãn `DontCare` nào bị chuyển thành converted. 122/123 nhãn có `case_tag` (chỉ 1 nhãn hoàn toàn bình thường là `img-03-01`); các tag là `box_sat_mep`, `box_nho`, `vung_bo_qua` (có thể xuất hiện đồng thời trên cùng nhãn). Trong tập chọn có 0 box vi phạm `x1>=x2` hay `y1>=y2` và 0 box phải clip vì tràn khung hình; các box chạm mép (`x1=0`, `y2=H`) vẫn hợp lệ nên giữ `ignore=false`. Riêng 75 vùng `DontCare` trong toàn bộ 50 ảnh và 4 box dưới 15 px trong 18 ảnh là nguồn gốc của các ca cần review.

**Bằng chứng.** `evidence/mapping.csv` (quy tắc), `evidence/annotations.csv` (369 dòng = 123×3), `evidence/stats.json` (bảng số), `outputs/visualizations/img-*.png` (17 ảnh ghép baseline/proposed), `outputs/visualizations/summary.png` (tóm tắt). Màu đỏ là baseline, xanh lá là proposed, vàng mờ là vùng `ignore`; chú thích ghi rõ `sample_id` và `source_item_id`.

### Phân tích lỗi và bước tiếp theo

**Ca sai tiêu biểu (baseline).** `img-12-01` (`kitti_000027`, dòng 1, `Car`) có bbox `592.75,174,616.37,187.88` trên ảnh 1242×375: chiều cao chỉ 13.88 px. Baseline đổi tên thành `vehicle` nhưng vẫn `ignore=false`, nên khớp kỳ vọng ở thuộc tính lớp nhưng sai ở cờ bỏ qua. Proposed giữ nguyên tọa độ và gán `ignore=true`, khớp `expected`. Ca thứ hai là `img-02-06` (`kitti_000001`, dòng 6, `DontCare`): baseline xuất ra `status=converted`, `target_class=DontCare`, `ignore=false`, tức tạo một "đối tượng DontCare" vô nghĩa; proposed/expect đều là `status=review`, `target_class` rỗng, `ignore=true`.

**Giới hạn.** (1) Ngưỡng 15 px là quy ước của bài, không phải ngưỡng đánh giá chính thức của KITTI (devkit dùng 25 px chiều cao); nếu đổi ngưỡng phải cập nhật expected. (2) 18 ảnh là tập trích nhỏ, không có box nào thực sự tràn viền hay bị đảo `x1>=x2`; nhánh clip/invalid trong mã chưa có ca dữ liệu thật để kiểm chứng. (3) Expected được định nghĩa theo đúng quy tắc proposed nên đây là phép kiểm tuân thủ quy tắc, không phải so sánh hiệu năng mô hình; baseline vẫn đúng 91 ca bình thường nên không phải đối chứng giả. (4) `Misc`/`Tram` bị chặn hoàn toàn; nếu sản phẩm đích cần nhận diện xe điện/xe buýt thì phải mở rộng lớp `vehicle` ở phiên bản v2.

**Bước tiếp theo.** Mở rộng lên 50 ảnh để có ước tính tỷ lệ ca biên đáng tin hơn; thêm ca inject nhân tạo (box đảo chiều, box vượt khung) vào một tập kiểm thử đơn vị để xác nhận nhánh clip/invalid; đối chiếu ngưỡng 15 px với ngưỡng 25 px của KITTI và ghi quyết định vào mapping v2; xin xác nhận bằng văn bản trước khi công bố ảnh gốc ngoài lab.

### Demo và đóng góp

**Bảng phân công.**

| Thành viên | Phần việc | Nội dung cụ thể |
| --- | --- | --- |
| Nguyễn Xuân Lam | Quản lý dữ liệu & Bản quyền | Tải bộ KITTI 2D, xác minh giấy phép CC BY-NC-SA 3.0, đối chiếu checksum `data_manifest.csv`. |
| Nguyễn Bình Anh | Thiết kế quy tắc & Pipeline | Xây dựng `evidence/mapping.csv`, viết và chạy `scripts/run_pipeline.py` xử lý ca biên và xuất `annotations.csv`. |
| Nguyễn Tuấn Minh | Kiểm thử & Trực quan hóa | Kiểm tra chéo 123 mẫu đối chứng, rà soát 17 ảnh trong `outputs/visualizations/` và xác nhận đạt 100% ca biên. |
| Lê Quang Vinh | Tổng hợp báo cáo & Nghiệm thu | Rà soát chuẩn UTF-8/JSON, hoàn thiện báo cáo 6 mục trong `README.md` và nghiệm thu repo. |

**Đóng góp.** Nhóm `L5-L2B-ABCXYZ` thực hiện thống nhất theo bảng phân công trên, tất cả dùng chung kho 18 ảnh và cùng bộ quy tắc v1 trong `evidence/mapping.csv`.

**Bước đã demo.** Chạy `python scripts/run_pipeline.py` từ thư mục gốc, mở `evidence/annotations.csv` lọc theo `annotation_id=img-12-01`: ba dòng có cùng `sample_id=img-12`, cùng `width=1242`, `height=375`, cùng tọa độ; chỉ dòng proposed/expected có `ignore=true` và `case_tag=box_nho`. Mở tiếp `outputs/visualizations/img-12_compare.png` để thấy vùng vàng mờ đánh dấu box bị bỏ qua.

**Giải thích một ca sai.** `img-18-03` (`kitti_000043`, dòng 3, `Pedestrian`, bbox `589.96,173.11,596.33,193.3`) có chiều rộng 6.37 px. Baseline vẫn coi là `person` hợp lệ, proposed gán `review` với `ignore=true` nhưng giữ tọa độ để auditor kiểm tra. Ảnh này thuộc `role=excluded`, `share_allowed=no` nên **không có file visualize** — đây là lựa chọn có chủ đích để tuân thủ quyền sử dụng; bằng chứng vẫn nằm trong CSV.

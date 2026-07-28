# Manual visual test — MapLibre

Không đánh dấu PASS nếu chưa quan sát Chrome thật. Chuẩn bị:

```powershell
.\scripts\dev.ps1
```

Mở `http://localhost:5173`, mở Chrome DevTools Console và Network.

## Desktop — 1366 × 768

- [ ] Header/logo và tiêu đề không bị cắt.
- [ ] Danh sách trả 12 quán.
- [ ] Map không trắng; OSM tile trả 200.
- [ ] Marker nằm quanh TP.HCM/Thủ Đức.
- [ ] Click marker mở popup có tên, giá, link detail.
- [ ] Click card làm map focus đúng marker và card được highlight.
- [ ] Link popup mở `/cafes/:slug`.
- [ ] Console không có lỗi nghiêm trọng.

## Tablet — 768 × 1024

- [ ] Filter không tràn chiều ngang.
- [ ] Map/list có kích thước sử dụng được.
- [ ] Popup và controls không che nhau.

## Mobile — 375 × 812

- [ ] Header, search, vibe buttons và price range dễ thao tác.
- [ ] Danh sách một cột, không scroll ngang.
- [ ] Map cao tối thiểu 420 px và không layout shift lớn khi lazy-load.
- [ ] Detail page, nút quay lại và link ngoài không bị cắt.

## Filter

- [ ] Search tên `UIT`.
- [ ] Search địa chỉ `Linh Trung`.
- [ ] Chọn một vibe.
- [ ] Chọn `Học bài` + `Chụp hình`: quán khớp ít nhất một vibe vẫn hiện.
- [ ] Thay đổi giá tối đa.
- [ ] Bật “Rating cao trước”.
- [ ] Xóa bộ lọc.
- [ ] Nhập chuỗi không tồn tại và thấy empty state.

## Geolocation

- [ ] Allow: map focus tọa độ trình duyệt.
- [ ] Deny: thông báo thân thiện, app vẫn dùng được.
- [ ] Mô phỏng không hỗ trợ geolocation: thông báo đúng.

## Detail và direct route

- [ ] Reload trực tiếp `/cafes/goc-nho-uit` không 404.
- [ ] Ảnh/fallback, mô tả, rating, vibes, amenities và opening hours hiển thị.
- [ ] Google Maps/social links mở tab mới.
- [ ] Nút quay lại hoạt động.

## Kết quả

| Hạng mục | PASS/FAIL | Ghi chú |
|---|---|---|
| Desktop | Chưa chạy | |
| Tablet | Chưa chạy | |
| Mobile | Chưa chạy | |
| Marker/popup/card focus | Chưa chạy | |
| Geolocation allow/deny | Chưa chạy | |
| Console | Chưa chạy | |

## Admin Phase 2

- [ ] `/admin/login` hiển thị đúng và không lưu password.
- [ ] Login sai hiển thị lỗi; login đúng chuyển `/admin/cafes`.
- [ ] Reload route protected vẫn hoạt động trong cùng tab.
- [ ] List search/status/empty/loading/error rõ ràng.
- [ ] Create/edit giữ dữ liệu khi API lỗi và chặn submit lặp.
- [ ] Hide có confirm và đổi status `hidden`.
- [ ] Detail quản lý ảnh/social/hours/amenities/vibe score.
- [ ] 401 xóa token và chuyển về login.
- [ ] Desktop admin không tràn ngang ngoài table có scroll chủ đích.

---
name: fact-check
description: Kiểm chứng khẳng định, con số, trích dẫn và ngày tháng dựa trên nguồn gốc (primary source), trả về phán quyết cho từng khẳng định kèm trích dẫn nguồn. Dùng bất cứ khi nào người dùng nói "fact-check cái này", "kiểm chứng giúp", "cái này có đúng không", "check thông tin này", hỏi một con số/số liệu/thống kê/trích dẫn/ngày tháng có chính xác không, hoặc muốn rà soát nội dung trước khi công bố — kể cả khi họ không gọi tên "fact-check".
---

# Fact check

Biến một khẳng định thành các phát biểu nguyên tử (atomic), có thể kiểm chứng, rồi chốt từng cái dựa vào nguồn sở hữu sự thật đó. Không bao giờ trả lời từ trí nhớ.

## Vòng lặp

1. **Tách khẳng định.** Chia đầu vào thành từng phát biểu đơn lẻ, có thể chứng minh sai (mỗi con số, mỗi ngày, mỗi lần gán nguồn là một phát biểu riêng). Bỏ qua ý kiến, dự đoán, và định nghĩa mà bạn có thể phát biểu chính xác. Liệt kê hết trước khi tìm kiếm — đây là danh sách việc cần làm.
2. **Tìm kiếm để tìm ra chủ sở hữu của sự thật**, không phải để tìm câu trả lời. Nhắm vào nguồn gốc: hồ sơ chính thức, spec, dataset, tài liệu first-party, bản phỏng vấn gốc. Dùng `web_search` trước; `source_check` khi cần bằng chứng có biên cho một khẳng định.
3. **Đọc nguồn.** `fetch_content` trang đó và trích nguyên văn đoạn quyết định. Đoạn snippet trong kết quả tìm kiếm chỉ là con trỏ, không phải bằng chứng.
4. **Phán xét từng khẳng định** — một trong bốn kết luận, không được gộp:
   - `Verified` — nguồn gốc (hoặc nguồn rõ ràng đáng tin) nêu đúng điều đó, và con số/cách diễn đạt khớp.
   - `Contradicted` — nguồn nói ngược lại hoặc nêu con số khác.
   - `Unsupported` — có nguồn tồn tại nhưng không nguồn nào nêu điều này; không ai khẳng định nó.
   - `Unverifiable` — bạn không tiếp cận được nguồn (paywall, link chết, chưa công bố).
5. **Báo cáo** theo bảng bên dưới, rồi một dòng nêu rõ những gì bạn không kiểm được.

## Quy tắc

- **Tìm kiếm trước khi khẳng định.** Không viết một sự thật, con số, trích dẫn hay ngày tháng nào từ trí nhớ, kể cả khi bạn rất chắc.
- **Tra cứu thất bại không phải là kết quả phủ định.** Nếu một tool lỗi, timeout hoặc bị chặn, hãy nói "không kiểm được" — tuyệt đối không hạ nó xuống `Unsupported` và không để nó đọc thành "không có bằng chứng nào tồn tại". Thử lại một lần, rồi đánh `Unverifiable` và nêu tên lỗi.
- **Khớp đúng khẳng định.** Cùng con số *và* cùng đơn vị, giai đoạn, tập dân số và cách diễn đạt. "Doanh thu tăng 12% trong Q2" và "doanh thu tăng 12% trong 2024" là hai khẳng định khác nhau.
- **Dữ liệu cứng cần nguồn gốc:** tiền, luật, y học, thống kê, kết quả bầu cử, an toàn, trích dẫn gán cho một người, ngày trong sổ sách. Một blog tóm tắt hồ sơ là nguồn thứ cấp — hãy trích dẫn hồ sơ gốc.
- **Nói rõ loại nguồn bạn dùng.** Đánh dấu từng dòng là `primary` hay `secondary`. Nếu chỉ có nguồn thứ cấp đồng thuận, hãy nói vậy và nêu tên chúng.
- **Trích nguyên văn, không diễn giải, đoạn quyết định phán quyết.** Diễn giải là chỗ một cuộc fact-check lặng lẽ biến thành một khẳng định mới.
- **Độ mới quan trọng.** Với thứ hay thay đổi (giá, chức danh, phiên bản, hồ sơ), ghi ngày truy xuất và ưu tiên nguồn có thẩm quyền mới nhất; cảnh báo khi nguồn cũ hơn khẳng định.
- **Hai nguồn copy nhau là một nguồn.** Truy ngược sự đồng thuận về nguồn gốc trước khi gọi nó là "được xác nhận chéo".
- **Đừng sửa văn bản.** Skill này báo cáo; nó không viết lại tài liệu của người dùng trừ khi được yêu cầu.
- **Ghi rõ mức độ tin cậy** (`high` / `medium` / `low`) — phán quyết từ một nguồn nằm ở chỗ mờ tối không phải là `high`.

## Đầu ra

| # | Khẳng định | Phán quyết | Bằng chứng (trích nguyên văn) | Nguồn (loại, ngày) | Tin cậy |
|---|-----------|-----------|------------------------------|--------------------|---------|
| 1 | "…" | Verified / Contradicted / Unsupported / Unverifiable | "…" | [Tên nguồn](url) — primary, 2026-01-01 | high |

Rồi:
- **Chưa kiểm:** các khẳng định còn `Unverifiable` và lý do (mỗi cái một dòng).
- **Rủi ro dù đúng:** cách diễn đạt được hỗ trợ về mặt kỹ thuật nhưng gây hiểu lệch (khoảng thời gian bị cắt tỉa, mẫu số bị đổi, trích dẫn ra khỏi ngữ cảnh).
- Giữ khẳng định theo đúng lời người dùng để họ đối chiếu từng dòng về văn bản gốc.

## Phạm vi

- Một khẳng định, một đoạn, một cột trong spreadsheet, hay cả một tài liệu — vòng lặp vẫn vậy; chỉ là danh sách khẳng định dài hơn. Với đầu vào dài, xác nhận danh sách với người dùng trước khi đốt công tìm kiếm.
- Nếu đầu vào là nguồn bạn không tiếp cận được (một PDF người dùng chưa đưa, một tài liệu riêng tư), hãy xin nó thay vì thay bằng một nguồn công khai nói về chủ đề tương tự.

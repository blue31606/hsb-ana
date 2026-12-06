# `axis_arb`：封包仲裁

位置：[`HOLOLINK_top`](../README.md) › [`rx_ls_parser`](../rx_ls_parser/README.md) › [`axis_arb`](axis_arb.md) › **封包仲裁**

細節頁：方塊圖上這個模組的一段機制。回到模組頁：[`axis_arb`](axis_arb.md)。

## 概要

每一路可選一級輸入暫存，`pkt_active` 讓仲裁器只在封包之間換人，選中的那一路經輸出 skid 暫存送出，並帶出來源 index。

## 重點

- **以封包為單位仲裁**：`pkt_active` 從第一拍到 `tlast` 都為 1，期間不換輸入，輸出端封包不會交錯。
- **下游知道封包來自哪一路**：`o_axis_idx` 跟著資料送出。
- **仲裁方式可選**：`ARB_TYPE` 選 round-robin 或固定優先。

## 圖

[![封包仲裁](axis_arb-arb.svg)](axis_arb-arb.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

## 運作

### 資料路徑

1. 每一路輸入可選一級 `axis_reg`（`REG[i]`），切斷時序。
2. 仲裁器（`ARB_TYPE` 選 rrarb 或 priority_arb）的 `req` = 各路 `tvalid`，`idle` = `!pkt_active`：`pkt_active` 在授權的那一路送第一拍時設起，看到它的 `tlast` 清掉，所以封包中途不換人。
3. 授權的那一路經多工器接到輸出 `axis_reg`，同時把它的 index 放在 `o_axis_idx`，下游可據此知道封包來源（例如 `rx_ls_parser` 依此選 host IP）。
4. 只有被授權那一路的 `tready` 會拉起，其他路被反壓。

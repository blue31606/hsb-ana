# `axis_checker`

位置：[`HOLOLINK_top`](../README.md) › **`axis_checker`**（`assert_sif_input_axis`）

## 功能綜觀

AXIS 協定檢查（只用於驗證）：以 assertion 檢查 valid 穩定性、封包中間 tkeep、封包最小 / 最大長度等。

## 方塊圖

[![axis_checker block view](axis_checker.svg)](axis_checker.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

沒有子 instance：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

標示 `if …` / `ifdef …` 的框，每個條件值產生的邏輯見「條件分支」。

## 運作機制

逐封包計算 byte 數：每個成交的 beat（`tvalid && tready`）把 `tkeep` 裡 1 的個數加進 `byte_count`，遇到 `tlast` 時清為 0 重新開始。`byte_count_nxt` 是加上本拍之後的值，供檢查邏輯在 `tlast` 那拍比對封包長度。只用在模擬 / 除錯檢查。

## 條件分支

RTL 中的 generate if 與 `ifdef，依決定分支的參數或巨集分組：每個值產生什麼邏輯，以及各處的設定值。

### `STBL_CHECK`

為 1 時檢查 tvalid 為 1 而 tready 為 0 時，下一拍 tvalid / tlast / tdata / tkeep / tuser 不變。

只改變本模組自己邏輯的條件：`STBL_CHECK`。

設定值：

- `STBL_CHECK` 預設 `1`
- `dp_pkt_top` 的 `assert_dp_pkt_input_axis` 傳入 `1`
- `dp_pkt_top` 的 `assert_dp_pkt_output_axis` 傳入 `1`
- `eth_pkt` 的 `assert_input_axis` 傳入 `1`
- `eth_pkt` 的 `assert_output_axis` 傳入 `1`
- `ptp_egress` 的 `assert_output_axis` 傳入 `1`
- `ptp_ingress` 的 `assert_input_axis` 傳入 `1`
- `HOLOLINK_top` 的 `assert_sif_input_axis` 傳入 `1`
- `HOLOLINK_top` 的 `assert_sif_output_axis` 傳入 `1`
- `HOLOLINK_top` 的 `assert_hif_input_axis` 傳入 `1`
- `HOLOLINK_top` 的 `assert_hif_output_axis` 傳入 `1`

### `NLST_BT_B2B`

為 1 時檢查封包中間（非 tlast）tvalid 連續、tkeep 全 1，tlast 拍的 tkeep 非 0 且為連續低位元。

只改變本模組自己邏輯的條件：`NLST_BT_B2B`。

設定值：

- `NLST_BT_B2B` 預設 `1`
- `dp_pkt_top` 的 `assert_dp_pkt_input_axis` 傳入 `0`
- `dp_pkt_top` 的 `assert_dp_pkt_output_axis` 傳入 `1`
- `eth_pkt` 的 `assert_input_axis` 傳入 `1`
- `eth_pkt` 的 `assert_output_axis` 傳入 `1`
- `ptp_egress` 的 `assert_output_axis` 傳入 `1`
- `ptp_ingress` 的 `assert_input_axis` 傳入 `1`
- `HOLOLINK_top` 的 `assert_sif_input_axis` 傳入 `0`
- `HOLOLINK_top` 的 `assert_sif_output_axis` 傳入 `1`
- `HOLOLINK_top` 的 `assert_hif_input_axis` 傳入 `0`
- `HOLOLINK_top` 的 `assert_hif_output_axis` 傳入 `1`

### `FV_ASSERT_ON`

定義時加入形式驗證用的 assumption / assertion。

只改變本模組自己邏輯的條件：定義了 `FV_ASSERT_ON`。

設定值：

- `FV_ASSERT_ON`：各板級都未定義

### `AXI_TKEEP` / `MIN_PKTL_CHK` / `PKT_MIN_LENGTH`

`MIN_PKTL_CHK` 為 1 且一拍寬度小於 `PKT_MIN_LENGTH` 時，檢查封包長度不小於 `PKT_MIN_LENGTH` byte。

只改變本模組自己邏輯的條件：`MIN_PKTL_CHK && (AXI_TKEEP < PKT_MIN_LENGTH)`。

設定值：

- `MIN_PKTL_CHK` 預設 `1`
- `dp_pkt_top` 的 `assert_dp_pkt_input_axis` 傳入 `0`
- `dp_pkt_top` 的 `assert_dp_pkt_output_axis` 傳入 `1`
- `eth_pkt` 的 `assert_input_axis` 傳入 `0`
- `eth_pkt` 的 `assert_output_axis` 傳入 `0`
- `ptp_egress` 的 `assert_output_axis` 傳入 `1`
- `ptp_ingress` 的 `assert_input_axis` 傳入 `0`
- `HOLOLINK_top` 的 `assert_sif_input_axis` 傳入 `0`
- `HOLOLINK_top` 的 `assert_sif_output_axis` 傳入 `0`
- `HOLOLINK_top` 的 `assert_hif_input_axis` 傳入 `0`
- `HOLOLINK_top` 的 `assert_hif_output_axis` 傳入 `0`
- `PKT_MIN_LENGTH` 預設 `64`

### `AXI_TKEEP` / `MAX_PKTL_CHK` / `PKT_MAX_LENGTH`

`MAX_PKTL_CHK` 為 1 且一拍寬度小於 `PKT_MAX_LENGTH` 時，檢查封包長度不大於 `PKT_MAX_LENGTH` byte。

只改變本模組自己邏輯的條件：`MAX_PKTL_CHK && (AXI_TKEEP < PKT_MAX_LENGTH)`。

設定值：

- `MAX_PKTL_CHK` 預設 `0`
- `dp_pkt_top` 的 `assert_dp_pkt_input_axis` 傳入 `0`
- `dp_pkt_top` 的 `assert_dp_pkt_output_axis` 傳入 `1`
- `eth_pkt` 的 `assert_input_axis` 傳入 `0`
- `eth_pkt` 的 `assert_output_axis` 傳入 `0`
- `ptp_egress` 的 `assert_output_axis` 傳入 `1`
- `ptp_ingress` 的 `assert_input_axis` 傳入 `0`
- `HOLOLINK_top` 的 `assert_sif_input_axis` 傳入 `0`
- `HOLOLINK_top` 的 `assert_sif_output_axis` 傳入 `0`
- `HOLOLINK_top` 的 `assert_hif_input_axis` 傳入 `0`
- `HOLOLINK_top` 的 `assert_hif_output_axis` 傳入 `1`
- `PKT_MAX_LENGTH` 預設 `4096`
- `dp_pkt_top` 的 `assert_dp_pkt_input_axis` 傳入 `MTU`
- `dp_pkt_top` 的 `assert_dp_pkt_output_axis` 傳入 `MTU`
- `eth_pkt` 的 `assert_input_axis` 傳入 ``HOST_MTU`
- `eth_pkt` 的 `assert_output_axis` 傳入 ``HOST_MTU`
- `ptp_egress` 的 `assert_output_axis` 傳入 `68`
- `ptp_ingress` 的 `assert_input_axis` 傳入 ``HOST_MTU`
- `HOLOLINK_top` 的 `assert_sif_input_axis` 傳入 ``HOST_MTU`
- `HOLOLINK_top` 的 `assert_sif_output_axis` 傳入 ``HOST_MTU`
- `HOLOLINK_top` 的 `assert_hif_input_axis` 傳入 ``HOST_MTU`
- `HOLOLINK_top` 的 `assert_hif_output_axis` 傳入 ``HOST_MTU`

### `SIMULATION`

模擬工具定義此巨集時使用的程式（例如顯示訊息、改用模擬用的預設值）；合成時未定義。

只改變本模組自己邏輯的條件：`SIMULATION`。

設定值：

- `SIMULATION` 預設 `0`

## 相關

被誰使用：[`dp_pkt_top`](../dp_pkt_top/README.md)（`assert_dp_pkt_input_axis`、`assert_dp_pkt_output_axis`）；[`eth_pkt`](../eth_pkt/README.md)（`assert_input_axis`、`assert_output_axis`）；[`ptp_egress`](../ptp_top/ptp_egress.md)（`assert_output_axis`）；[`ptp_ingress`](../ptp_top/ptp_ingress.md)（`assert_input_axis`）；[`HOLOLINK_top`](../README.md)（`assert_sif_input_axis`、`assert_sif_output_axis`、`assert_hif_input_axis`、`assert_hif_output_axis`）

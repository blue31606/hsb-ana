# `ptp_parser`

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › **`ptp_parser`**（`u_ptp_parser`）

## 功能綜觀

**解析 PTP 訊息，位於 `ptp_top` 內。** 依 messageType 分出 Sync、Follow_Up、Delay_Resp、Pdelay 類訊息，取出時間戳、correctionField、sequenceId 與 source port，檢查 domain 與 profile 後送給 `ptp_sync` / `ptp_dly`。

## 方塊圖

[![ptp_parser block view](ptp_parser.svg)](ptp_parser.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

## 運作機制

**解析一個 PTP 訊息（`axis_to_ptp` 收成的 byte 陣列，已去掉 Ethernet header）。** 固定位置取出共用 header 欄位：byte 0 訊息型別（[3:0]）與 majorSdoId（[7:4]）、byte 1 版本、byte 4 domain、byte 6–7 flags、byte 8–13 correctionField 的奈秒部分、byte 20–27 來源 clock ID、byte 28–29 來源 port、byte 30–31 序號，以及之後的時間戳與 requestingPortIdentity。

只有同時符合下列條件的訊息才算數：PTP 版本 2、profile 對（gPTP 時 majorSdoId = 1，否則 0）、domain 等於設定值、**封包沒有 VLAN**（`tuser[16]` = 0）。接著依訊息型別拉對應的 `o_*_msg_vld`：Sync（0）、Follow_Up（8）、Delay_Resp（9）、Pdelay_Req（2）、Pdelay_Resp（3）、Pdelay_Resp_Follow_Up（A）。

## 相關

被誰使用：[`ptp_top`](README.md)（`u_ptp_parser`）

# `reg_cdc`

位置：[`HOLOLINK_top`](../README.md) › [`axis_buffer`](axis_buffer.md) › **`reg_cdc`**（`u_latency_cdc`）

## 功能綜觀

**多位元值的跨時脈：四相握手，來源端鎖存值並送出請求，目的端收到請求後取值並回確認，一次傳一個完整的值。**

## 方塊圖

[![reg_cdc block view](reg_cdc.svg)](reg_cdc.svg)

點圖開原尺寸 SVG，可在瀏覽器內縮放與捲動。

**沒有子 instance**：圖上是本模組的埠，左邊輸入、右邊輸出（時脈與 reset 只列在「參考」的埠表）。

## 運作機制

**多 bit 暫存器值的握手式跨時脈。** A 端：`i_a_val` 時把值鎖進 `a_reg_q`；`a_val_qq` 在偵測到新請求（`a_val_q` 上升）時拉起並保持，直到 B 端回來的 ack（`b2a_ack` 經兩級同步）才放開，同時把值固定在 `a_reg_qq`。B 端把 `a_val_qq` 同步三級，看到它時取 `a_reg_qq`（此時已穩定）輸出到 `o_b_reg`，並以 `o_b_val` 通知。值在握手期間不變；握手進行中的新值要等下一次 `i_a_val` 才送出。

| 步驟 | 時脈域 | 動作 |
|---|---|---|
| 1 | A | `i_a_val` 時把資料存進 `a_reg_q`；下一拍若沒有握手在進行（`!a_val_qq`），把 `a_reg_q` 複製到 `a_reg_qq` 並拉高請求 `a_val_qq` |
| 2 | B | 請求經 3 級同步，上升緣時鎖住 `a_reg_qq`（此時它已穩定），`o_b_val` 拉高一段時間；回 `b2a_ack` |
| 3 | A | ack 經 2 級同步後放下請求 |
| 4 | B | 看到請求放下，放下 ack |

**`i_a_val` 在握手期間的行為**：

- 握手進行中（`a_val_qq = 1`）又來一次 `i_a_val`：`a_reg_q` 被更新，不另外發起握手；B 端維持舊值，直到下一次 `i_a_val`。
- 請求已放下、ack 尚未同步回來（`b2a_ack_sync[1] = 1`）時來一次 `i_a_val`：`a_reg_qq` 被更新，請求在 ack 放下前不會拉高。

在 `s_apb_reg` 中，每個控制暫存器各有一個 `reg_cdc`，`i_a_val` 都接同一個 `reg_wdval`，區塊內任何一個暫存器被寫入時，所有暫存器同時發起握手。

### 時序

![reg_cdc 四相握手時序](../timing/reg_cdc_handshake.svg)

**單次寫入的逐拍時序（A 時脈 10 ns、B 時脈 17 ns，寫入 `0xA5`）。** 圖上的編號：

1. `i_a_val` 拉高一拍，`i_a_reg` 帶新值。
2. **`a_val_q && !a_val_qq`**：`a_reg_q` 複製到 `a_reg_qq`，請求 `a_val_qq` 拉高。
3. **請求經 `a2b_val_sync[0..1]` 同步後**，B 端在 `[1] && ![2]` 那一拍把 `a_reg_qq` 鎖進 `o_b_reg`；`o_b_val`（`a2b_val_sync[2]`）與 `b2a_ack` 同拍拉高（兩者都由 `a2b_val_sync[1]` 打一拍）。
4. **ack 經 `b2a_ack_sync` 兩級回到 A 端**，`b2a_ack_sync[1]` 拉高後 `a_val_qq` 清除。
5. 請求放下同步到 B 端，`b2a_ack` 放下。
6. ack 放下同步回 A 端，握手結束。

## 相關

被誰使用：[`bootp`](../rx_ls_parser/bootp.md)（`u_ctrl_cdc_apb`）；[`s_apb_reg`](s_apb_reg.md)（`u_ctrl_cdc`、`u_ctrl_cdc`）；[`axis_buffer`](axis_buffer.md)（`u_latency_cdc`）；[`ptp_dly`](../ptp_top/ptp_dly.md)（`u_ptp_egress_data_cdc`）
